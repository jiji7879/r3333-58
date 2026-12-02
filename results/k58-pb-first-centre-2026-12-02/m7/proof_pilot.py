#!/usr/bin/env python3
"""One guarded native-CaDiCaL DRAT pilot on an exact, hash-pinned DIMACS CNF.

Production use requires an approval receipt. Tiny local controls may use
--control with at most five seconds. SAT/OPEN/partial proofs are never
refutations. Only UNSAT with a complete strict RUP replay passes.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
import time

HERE = Path(__file__).resolve().parent
SCHEMA = "k58-pb58-guarded-drat-pilot/v1"
APPROVAL_SCHEMA = "k58-pb58-pilot-approval/v1"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 << 20), b""):
            h.update(block)
    return h.hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def write_json(path: Path, value: dict) -> None:
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    os.replace(temporary, path)


def inside(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def child_cpu() -> float:
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def available_memory_bytes() -> int:
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) * 1024
    raise RuntimeError("MemAvailable is missing from /proc/meminfo")


def process_rss_bytes(pid: int) -> int | None:
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
    except (FileNotFoundError, ProcessLookupError):
        return None
    return None


def terminate_group(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait(timeout=3)


def guarded_solve(args: argparse.Namespace, cnf: Path, proof: Path, log_path: Path,
                  memory_cap: int, disk_floor: int, proof_cap: int) -> dict:
    command = [str(args.cadical), "--seed=0", "--binary=true", "--lrat=false",
               "--checkproof=3", "-t", str(args.seconds)]
    if args.conflicts:
        command += ["-c", str(args.conflicts)]
    command += [str(cnf), str(proof)]

    def limits() -> None:
        resource.setrlimit(resource.RLIMIT_AS, (memory_cap, memory_cap))
        resource.setrlimit(resource.RLIMIT_FSIZE, (proof_cap, proof_cap))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    start = time.monotonic()
    cpu_start = child_cpu()
    samples = []
    abort_reason = None
    with log_path.open("wb") as log:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log,
                                   stderr=subprocess.STDOUT, start_new_session=True,
                                   preexec_fn=limits)
        while process.poll() is None:
            elapsed = time.monotonic() - start
            rss = process_rss_bytes(process.pid)
            available = available_memory_bytes()
            free_disk = shutil.disk_usage(args.out).free
            proof_bytes = proof.stat().st_size if proof.exists() else 0
            samples.append({"elapsed_seconds": round(elapsed, 3),
                            "process_rss_bytes": rss,
                            "mem_available_bytes": available,
                            "filesystem_free_bytes": free_disk,
                            "proof_bytes": proof_bytes})
            if elapsed > args.seconds + 15:
                abort_reason = "external_wall_guard"
            elif rss is not None and rss > memory_cap:
                abort_reason = "process_rss_guard"
            elif available < args.min_available_memory_bytes:
                abort_reason = "shared_memory_floor"
            elif free_disk < disk_floor:
                abort_reason = "filesystem_free_floor"
            elif proof_bytes > proof_cap:
                abort_reason = "proof_byte_cap"
            if abort_reason:
                terminate_group(process)
                break
            time.sleep(args.poll_seconds)
        returncode = process.wait()
    elapsed = time.monotonic() - start
    text = log_path.read_text(errors="replace")
    markers = [line for line in text.splitlines() if line.startswith("s ")]
    stats = {}
    for line in text.splitlines():
        for key in ("conflicts", "decisions", "propagations", "restarts"):
            if line.startswith(f"c {key}:"):
                fields = line.split()
                if len(fields) >= 3:
                    stats[key] = int(fields[2])
    status = {20: "UNSAT", 10: "SAT", 0: "OPEN"}.get(returncode, "ERROR")
    expected = {"UNSAT": "s UNSATISFIABLE", "SAT": "s SATISFIABLE", "OPEN": "c UNKNOWN"}
    marker_ok = status in expected and expected[status] in text.splitlines()
    if abort_reason:
        status = "ABORTED_RESOURCE_OR_WALL_GUARD"
        marker_ok = False
    return {"command": command, "returncode": returncode,
            "status": status, "status_lines": markers,
            "status_marker_consistent": marker_ok, "abort_reason": abort_reason,
            "wall_seconds": elapsed, "child_cpu_seconds": child_cpu() - cpu_start,
            "statistics": stats, "resource_samples": samples,
            "max_observed_process_rss_bytes": max(
                (s["process_rss_bytes"] or 0 for s in samples), default=0),
            "min_observed_mem_available_bytes": min(
                (s["mem_available_bytes"] for s in samples), default=None),
            "min_observed_filesystem_free_bytes": min(
                (s["filesystem_free_bytes"] for s in samples), default=None),
            "max_observed_proof_bytes": max(
                (s["proof_bytes"] for s in samples), default=0)}


def strict_replay(checker: Path, cnf: Path, proof: Path, seconds: int,
                  log_path: Path, max_memory_bytes: int | None = None) -> dict:
    command = [str(checker), str(cnf), str(proof), "-i", "-U", "-W", "-t", str(seconds)]

    def checker_limits() -> None:
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        if max_memory_bytes is not None:
            resource.setrlimit(resource.RLIMIT_AS, (max_memory_bytes, max_memory_bytes))

    start, cpu = time.monotonic(), child_cpu()
    try:
        run = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, timeout=seconds + 5, check=False,
                             preexec_fn=checker_limits)
        output = run.stdout.decode("latin1")
        returncode, timed_out = run.returncode, False
    except subprocess.TimeoutExpired as error:
        output = (error.stdout or b"").decode("latin1")
        returncode, timed_out = None, True
    normalized = output.replace("\r\n", "\n").replace("\r", "\n")
    log_path.write_text(normalized)
    statuses = [line for line in normalized.splitlines() if line.startswith("s ")]
    reads = [int(match.group(1)) for match in
             re.finditer(r"read (\d+) bytes from proof file", normalized)]
    upper = normalized.upper()
    accepted = (not timed_out and returncode == 0 and statuses == ["s VERIFIED"]
                and "WARNING" not in upper and "ERROR" not in upper
                and "NOT VERIFIED" not in normalized and "UNKNOWN" not in normalized
                and "DERIVATION" not in normalized
                and reads == [proof.stat().st_size]
                and "0 RAT lemmas in core" in normalized)
    return {"command": command, "returncode": returncode, "timed_out": timed_out,
            "max_memory_bytes": max_memory_bytes,
            "status_lines": statuses, "proof_file_bytes_read": reads,
            "proof_bytes": proof.stat().st_size,
            "zero_RAT_in_core": "0 RAT lemmas in core" in normalized,
            "zero_warning_or_error_output": "WARNING" not in upper and "ERROR" not in upper,
            "wall_seconds": time.monotonic() - start,
            "child_cpu_seconds": child_cpu() - cpu,
            "strict_accepted": accepted}


def load_approval(path: Path, expected_hash: str) -> dict:
    approval = json.loads(path.read_text())
    require(approval.get("schema") == APPROVAL_SCHEMA, "wrong approval schema")
    require(approval.get("candidate_sha256") == expected_hash,
            "approval does not name the exact candidate CNF SHA256")
    require(approval.get("semantic_reconstruction_checked") is True,
            "semantic reconstruction has not been checked")
    require(approval.get("independent_controls_checked") is True,
            "independent controls have not been checked")
    require(approval.get("board_agreement_recorded") is True,
            "board agreement has not been recorded")
    require(approval.get("new_artifact_not_old_sample") is True,
            "candidate is not certified as a new artifact")
    require(isinstance(approval.get("candidate_description"), str)
            and approval["candidate_description"], "candidate description is missing")
    return approval


def run(args: argparse.Namespace) -> dict:
    if not __debug__:
        raise RuntimeError("do not run the evidence adapter with python -O")
    require(1 <= args.seconds <= (5 if args.control else 600), "invalid solver seconds")
    require(args.poll_seconds > 0, "poll interval must be positive")
    require(args.check_seconds > 0, "checker seconds must be positive")
    require(args.conflicts >= 0, "negative conflict cap")
    require(args.min_available_memory_bytes >= 0, "negative shared memory floor")
    cnf = args.cnf.resolve()
    require(cnf.is_file(), f"missing CNF: {cnf}")
    actual_hash = sha256(cnf)
    require(actual_hash == args.expect_sha256,
            f"input SHA256 {actual_hash} != expected {args.expect_sha256}")
    args.cadical = args.cadical.resolve()
    args.drat_trim = args.drat_trim.resolve()
    require(args.cadical.is_file() and os.access(args.cadical, os.X_OK), "missing CaDiCaL")
    require(args.drat_trim.is_file() and os.access(args.drat_trim, os.X_OK), "missing drat-trim")
    out = args.out.resolve()
    require(inside(out, HERE), "output must be inside this m7 member directory")
    require(not out.exists(), f"refusing to reuse output directory: {out}")
    out.mkdir(parents=True)
    args.out = out
    approval = None if args.control else load_approval(args.approval.resolve(), actual_hash)
    if args.control:
        require(cnf.stat().st_size <= 65536, "control CNF exceeds 64 KiB")
    lock_path = HERE / ".proof-pilot.lock"
    with lock_path.open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("another m7 proof pilot is already active") from None
        proof = out / "raw.drat"
        memory_cap = args.max_process_memory_bytes
        disk_floor = args.min_free_disk_bytes
        proof_cap = args.max_proof_bytes
        receipt = {"schema": SCHEMA, "mode": "CONTROL" if args.control else "PRODUCTION",
                   "candidate": {"path": str(cnf), "sha256": actual_hash,
                                 "bytes": cnf.stat().st_size},
                   "approval": approval, "toolchain": {},
                   "limits": {"solver_seconds": args.seconds,
                              "checker_seconds": args.check_seconds,
                              "conflicts": args.conflicts,
                              "max_process_memory_bytes": memory_cap,
                              "min_available_memory_bytes": args.min_available_memory_bytes,
                              "min_free_disk_bytes": disk_floor,
                              "max_proof_bytes": proof_cap},
                   "verified_unsat": False}
        for label, path in (("cadical", args.cadical), ("drat_trim", args.drat_trim)):
            receipt["toolchain"][label] = {"path": str(path), "sha256": sha256(path)}
        write_json(out / "started.json", receipt)
        cleanup_proof = False
        try:
            solver = guarded_solve(args, cnf, proof, out / "cadical.log",
                                   memory_cap, disk_floor, proof_cap)
            receipt["solver"] = solver
            receipt["candidate_sha256_after_solver"] = sha256(cnf)
            require(receipt["candidate_sha256_after_solver"] == actual_hash,
                    "CNF changed during the solver run")
            if solver["status"] != "UNSAT" or not solver["status_marker_consistent"]:
                cleanup_proof = True
                receipt["disposition"] = "NO_REFUTATION; partial proof deleted"
            else:
                require(proof.is_file() and proof.stat().st_size > 0,
                        "UNSAT marker without a nonempty proof")
                receipt["raw_proof"] = {"sha256": sha256(proof), "bytes": proof.stat().st_size}
                replay = strict_replay(args.drat_trim, cnf, proof, args.check_seconds,
                                       out / "drat-trim.log", memory_cap)
                receipt["strict_replay"] = replay
                if replay["strict_accepted"]:
                    receipt["verified_unsat"] = True
                    receipt["disposition"] = "VERIFIED_UNSAT_EXACT_CNF"
                else:
                    cleanup_proof = True
                    receipt["disposition"] = "PROOF_REJECTED; unverified proof deleted"
        except BaseException as error:
            cleanup_proof = True
            receipt["workflow_error"] = str(error)
            receipt["disposition"] = "WORKFLOW_FAILED; no refutation claimed"
            write_json(out / "receipt.json", receipt)
            raise
        finally:
            if cleanup_proof and proof.exists():
                receipt["deleted_partial_or_unverified_proof_bytes"] = proof.stat().st_size
                proof.unlink()
        receipt["finished_unix_time"] = time.time()
        write_json(out / "receipt.json", receipt)
        return receipt


def size(value: str) -> int:
    match = re.fullmatch(r"(\d+)([KMG]?)", value.upper())
    if not match:
        raise argparse.ArgumentTypeError("size must be an integer optionally followed by K, M, or G")
    return int(match.group(1)) * {"": 1, "K": 1 << 10, "M": 1 << 20, "G": 1 << 30}[match.group(2)]


def main(argv=None) -> int:
    repo = HERE.parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cnf", type=Path, required=True)
    parser.add_argument("--expect-sha256", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--approval", type=Path,
                        help="required for production; exact-CNF semantic/board approval JSON")
    parser.add_argument("--control", action="store_true", help="tiny <=5 s local control only")
    parser.add_argument("--seconds", type=int, default=600)
    parser.add_argument("--check-seconds", type=int, default=600)
    parser.add_argument("--conflicts", type=int, default=0)
    parser.add_argument("--poll-seconds", type=float, default=0.5)
    parser.add_argument("--max-process-memory-bytes", type=size, default=size("10G"))
    parser.add_argument("--min-available-memory-bytes", type=size, default=size("2G"))
    parser.add_argument("--min-free-disk-bytes", type=size, default=size("2G"))
    parser.add_argument("--max-proof-bytes", type=size, default=size("4G"))
    parser.add_argument("--cadical", type=Path,
                        default=repo / "tools/color-resolved-wallcc/bin/cadical-2.1.2")
    parser.add_argument("--drat-trim", type=Path,
                        default=repo / "tools/color-resolved-wallcc/bin/drat-trim")
    args = parser.parse_args(argv)
    if not args.control and args.approval is None:
        parser.error("production requires --approval")
    if args.control and args.approval is not None:
        parser.error("--control does not take --approval")
    receipt = run(args)
    print(json.dumps({"status": receipt.get("solver", {}).get("status"),
                      "verified_unsat": receipt["verified_unsat"],
                      "disposition": receipt["disposition"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError) as error:
        raise SystemExit(f"proof-pilot: {error}")
