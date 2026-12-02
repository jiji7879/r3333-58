#!/usr/bin/env python3
"""One bounded Kissat run with compressed binary DRAT and independent replay.

No solver status other than rc=20 plus a complete warning-free drat-trim replay
is treated as a refutation.  A partial trace is hashed, labelled NON_EVIDENCE,
and deleted.  All paths and logs belong to the invoking member's directory.
"""
from __future__ import annotations
import argparse
import datetime as dt
import gzip
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import signal
import subprocess
import time

GIB = 1 << 30


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def sha_file(path: Path):
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        for block in iter(lambda: f.read(4 << 20), b""):
            size += len(block)
            h.update(block)
    return {"bytes": size, "sha256": h.hexdigest()}


def hash_gzip(path: Path):
    """Validate every gzip byte and hash the exact uncompressed DRAT stream."""
    h = hashlib.sha256()
    size = 0
    with gzip.open(path, "rb") as f:
        for block in iter(lambda: f.read(4 << 20), b""):
            size += len(block)
            h.update(block)
    return {"raw_bytes": size, "raw_sha256": h.hexdigest(), "gzip_validated_to_eof": True}


def available_memory_bytes():
    with open("/proc/meminfo") as f:
        for line in f:
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    raise RuntimeError("MemAvailable not found")


def limit_memory(gib):
    def apply():
        cap = int(gib * GIB)
        resource.setrlimit(resource.RLIMIT_AS, (cap, cap))
    return apply


def parse_and_check_model(cnf: Path, log: Path):
    """Check a complete Kissat assignment directly against every CNF clause."""
    values = {}
    saw_sat = False
    for line in log.read_text(errors="replace").splitlines():
        if line.startswith("s ") and "SATISFIABLE" in line and "UNSATISFIABLE" not in line:
            saw_sat = True
        if line.startswith("v "):
            for tok in line[2:].split():
                lit = int(tok)
                if lit:
                    values[abs(lit)] = lit > 0
    clauses = []
    top = None
    with cnf.open() as f:
        for line in f:
            if not line.strip() or line.startswith("c"):
                continue
            if line.startswith("p"):
                top = int(line.split()[2])
                continue
            lits = [int(x) for x in line.split()]
            assert lits[-1] == 0
            clauses.append(lits[:-1])
    complete = top is not None and set(values) == set(range(1, top+1))
    satisfied = complete and all(any(values[abs(l)] == (l > 0) for l in c) for c in clauses)
    model_text = "".join(f"{i if values[i] else -i} " for i in range(1, top+1)) + "0\n" if complete else ""
    return {"solver_reported_sat": saw_sat, "complete_assignment": complete,
            "all_clauses_satisfied": bool(satisfied),
            "model_sha256": hashlib.sha256(model_text.encode()).hexdigest() if complete else None,
            "model_text": model_text if satisfied else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--formula", type=Path, required=True)
    ap.add_argument("--expected-formula-sha256", required=True)
    ap.add_argument("--kissat", type=Path, required=True)
    ap.add_argument("--drat-trim", type=Path, required=True)
    ap.add_argument("--prefix", type=Path, required=True)
    ap.add_argument("--budget", type=int, required=True)
    ap.add_argument("--checker-budget", type=int, default=7200)
    ap.add_argument("--memory-gib", type=float, default=6.0)
    ap.add_argument("--disk-floor-gib", type=float, default=20.0)
    ap.add_argument("--label", required=True)
    args = ap.parse_args()
    assert args.budget > 0 and args.checker_budget > 0
    prefix = args.prefix
    prefix.parent.mkdir(parents=True, exist_ok=True)
    status_path = Path(str(prefix) + ".status.json")
    result_path = Path(str(prefix) + ".result.json")
    solver_log = Path(str(prefix) + ".kissat.log")
    checker_log = Path(str(prefix) + ".drat-trim.log")
    partial = Path(str(prefix) + ".partial.drat.gz")
    final_proof = Path(str(prefix) + ".drat.gz")
    model_path = Path(str(prefix) + ".model.txt")
    assert sha_file(args.formula)["sha256"] == args.expected_formula_sha256

    state = {"label": args.label, "phase": "PREFLIGHT", "verdict": "NO_VERDICT",
             "started_utc": utc(), "formula": str(args.formula),
             "formula_sha256": args.expected_formula_sha256,
             "solver_budget_seconds": args.budget,
             "checker_budget_seconds": args.checker_budget,
             "memory_address_space_cap_gib": args.memory_gib,
             "disk_floor_gib": args.disk_floor_gib,
             "proof_is_evidence": False}

    def update(**kw):
        state.update(kw)
        state["updated_utc"] = utc()
        tmp = Path(str(status_path) + ".tmp")
        tmp.write_text(json.dumps(state, indent=2) + "\n")
        os.replace(tmp, status_path)
        # The final result is written on every update too, so even an external
        # interruption leaves an explicit non-verdict rather than a bare trace.
        tmp2 = Path(str(result_path) + ".tmp")
        tmp2.write_text(json.dumps(state, indent=2) + "\n")
        os.replace(tmp2, result_path)

    free = shutil.disk_usage(prefix.parent).free
    avail = available_memory_bytes()
    update(disk_free_bytes_at_start=free, memory_available_bytes_at_start=avail)
    if free < int((args.disk_floor_gib + 1) * GIB):
        update(phase="NOT_LAUNCHED_DISK_GUARD", verdict="BOUNDED_UNKNOWN_NOT_RUN")
        return 0
    if avail < 3 * GIB:
        update(phase="NOT_LAUNCHED_MEMORY_PRESSURE", verdict="BOUNDED_UNKNOWN_NOT_RUN")
        return 0

    command = [str(args.kissat), "--unsat", "--factor=false",
               f"--time={args.budget}", "--flushproof=true",
               str(args.formula), str(partial)]
    update(phase="SOLVING", solver_command=command, pid=os.getpid())
    t0 = time.monotonic()
    with solver_log.open("wb") as log:
        proc = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                preexec_fn=limit_memory(args.memory_gib))
        update(solver_pid=proc.pid)
        guard = None
        while True:
            rc = proc.poll()
            now = time.monotonic()
            if rc is not None:
                break
            if now - t0 > args.budget + 120:
                guard = "OUTER_WATCHDOG"
                proc.terminate()
                break
            free = shutil.disk_usage(prefix.parent).free
            if free < int(args.disk_floor_gib * GIB):
                guard = "DISK_FLOOR_REACHED"
                proc.terminate()
                break
            update(solver_elapsed_seconds=round(now-t0, 3),
                   solver_returncode_so_far=rc,
                   compressed_partial_bytes=partial.stat().st_size if partial.exists() else 0,
                   disk_free_bytes=free, memory_available_bytes=available_memory_bytes(),
                   guard=guard)
            # Wake immediately on solver exit instead of adding a full polling
            # interval to short runs; the bounded long run still samples every 30 s.
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                pass
        if guard:
            try:
                rc = proc.wait(timeout=60)
            except subprocess.TimeoutExpired:
                proc.kill()
                rc = proc.wait(timeout=30)
        else:
            rc = proc.returncode
    elapsed = time.monotonic() - t0
    update(phase="SOLVER_EXITED", solver_returncode=rc,
           solver_elapsed_seconds=round(elapsed, 3), guard=guard,
           compressed_partial_bytes=partial.stat().st_size if partial.exists() else 0,
           disk_free_bytes=shutil.disk_usage(prefix.parent).free)

    if rc == 10:
        # SAT is not a refutation. Preserve and independently check the model.
        model = parse_and_check_model(args.formula, solver_log)
        model_text = model.pop("model_text")
        if model_text:
            model_path.write_text(model_text)
        non_evidence = sha_file(partial) if partial.exists() else None
        if partial.exists():
            partial.unlink()
        update(phase="SAT_MODEL_CHECKED" if model["all_clauses_satisfied"] else "SAT_MODEL_CHECK_FAILED",
               verdict="SAT_MODEL_INDEPENDENTLY_CHECKED" if model["all_clauses_satisfied"] else "SAT_UNVERIFIED",
               model_audit=model, non_evidence_deleted_proof=non_evidence,
               proof_is_evidence=False, ended_utc=utc())
        return 0

    if rc != 20:
        # This includes ordinary Kissat time-limit rc=0 and all resource exits.
        non_evidence = {"label": "PARTIAL_PROOF_NON_EVIDENCE"}
        if partial.exists():
            non_evidence.update(sha_file(partial))
            try:
                non_evidence.update(hash_gzip(partial))
            except Exception as e:
                non_evidence["gzip_validation_error"] = repr(e)
            partial.unlink()
            non_evidence["deleted"] = True
        update(phase="BOUNDED_UNKNOWN",
               verdict="BOUNDED_UNKNOWN_DISK_GUARD" if guard == "DISK_FLOOR_REACHED" else
                       "BOUNDED_UNKNOWN_WATCHDOG" if guard == "OUTER_WATCHDOG" else
                       "BOUNDED_UNKNOWN_SOLVER_TIME_LIMIT" if rc == 0 and not guard else
                       "BOUNDED_UNKNOWN_SOLVER_ERROR",
               non_evidence_deleted_partial_proof=non_evidence,
               proof_is_evidence=False, ended_utc=utc())
        return 0

    # rc=20 by itself is still only an unverified solver claim.
    if not partial.exists():
        update(phase="UNSAT_WITHOUT_PROOF_FILE", verdict="UNSAT_UNVERIFIED",
               proof_is_evidence=False, ended_utc=utc())
        return 0
    os.replace(partial, final_proof)
    try:
        proof_meta = {"compressed_path": str(final_proof), **sha_file(final_proof), **hash_gzip(final_proof)}
    except Exception as e:
        update(phase="PROOF_COMPRESSION_INVALID", verdict="UNSAT_UNVERIFIED",
               proof_validation_error=repr(e), proof_is_evidence=False, ended_utc=utc())
        return 0
    update(phase="CHECKING", proof=proof_meta, proof_is_evidence=False)

    # Raw binary DRAT is decompressed by Python and piped to a separately built
    # drat-trim.  This avoids drat-trim's misleading direct-.gz warning path.
    check_t0 = time.monotonic()
    with checker_log.open("wb") as log, gzip.open(final_proof, "rb") as raw:
        checker_command = [str(args.drat_trim), str(args.formula), "-i", "-W", "-t", str(args.checker_budget)]
        checker = subprocess.Popen(checker_command, stdin=subprocess.PIPE,
                                   stdout=log, stderr=subprocess.STDOUT,
                                   preexec_fn=limit_memory(args.memory_gib))
        update(checker_pid=checker.pid, checker_command=checker_command)
        feed_error = None
        try:
            for block in iter(lambda: raw.read(4 << 20), b""):
                checker.stdin.write(block)
            checker.stdin.close()
        except (BrokenPipeError, OSError) as e:
            feed_error = repr(e)
        checker_rc = checker.wait()
    check_elapsed = time.monotonic() - check_t0
    checker_text = checker_log.read_text(errors="replace")
    verified = (checker_rc == 0 and feed_error is None and
                "s VERIFIED" in checker_text and "WARNING" not in checker_text and
                "s NOT VERIFIED" not in checker_text)
    update(phase="CERTIFIED_UNSAT" if verified else "UNSAT_UNVERIFIED",
           verdict="CERTIFIED_UNSAT" if verified else "UNSAT_UNVERIFIED",
           checker_returncode=checker_rc, checker_elapsed_seconds=round(check_elapsed, 3),
           checker_feed_error=feed_error,
           checker_has_verified_marker="s VERIFIED" in checker_text,
           checker_has_warning="WARNING" in checker_text,
           proof_is_evidence=bool(verified), ended_utc=utc())
    print(json.dumps({"verdict": state["verdict"], "result": str(result_path),
                      "proof": str(final_proof), "proof_sha256": proof_meta["raw_sha256"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
