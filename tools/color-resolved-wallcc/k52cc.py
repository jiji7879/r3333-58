#!/usr/bin/env python3
"""Standalone entry point for recursive four-colour C&C on the supplied cases."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from zipfile import ZipFile

from campaign import check_trace
from native_leaf import BINARY, solve
from nested_cc import atomic_json, read_json
from palette_cc import PaletteRun, fresh_source_groups
from problem import external_formula, file_hash, read_dimacs, require

ROOT = Path(__file__).resolve().parent
CHECKER = ROOT / "tools" / "drat-trim"
EXPECTED_SOLVER = "a4a6dc61458f4fbb86cd4084e0249b0e93aae239816d58c3fb707a0a0bc7e48b"
EXPECTED_KISSAT = "b77de62fb1945d2ffab165b1f05e25c9e8ae7fc43de3a4fb8346fc2c9954097f"
EXPECTED_CHECKER = "48891f3f9dfccbbebfc6a21fa9e6daa6b674900a3f65b16a0b0f7f21d8a03bce"
MAX_MEMBER_BYTES = 256 * 1024 * 1024
MAX_RATIO = 500


@contextmanager
def writer_lock(out):
    out.mkdir(parents=True, exist_ok=True)
    with (out / ".writer.lock").open("a+b") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("another writer holds this output directory; choose a new --out") from exc
        stream.write(f"pid={os.getpid()} time={time.time()}\n".encode())
        stream.flush()
        yield


def checked_member(info):
    name = info.filename
    p = PurePosixPath(name)
    require(name and not p.is_absolute() and "\\" not in name
            and not re.match(r"^[A-Za-z]:", name) and ".." not in p.parts,
            f"unsafe archive member path: {name!r}")
    mode = info.external_attr >> 16
    require(not info.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG),
            f"archive member is not a regular file: {name}")
    require(info.file_size >= 0 and info.file_size <= MAX_MEMBER_BYTES,
            f"archive member too large: {name}")
    ratio = info.file_size / max(1, info.compress_size)
    require(ratio <= MAX_RATIO, f"suspicious compression ratio for {name}: {ratio:g}")


def archive_member(archive, case, out):
    """Resolve narrowly, inspect all names, and extract atomically inside out."""
    archive = archive.resolve()
    target_name = f"general/{case}.cnf.gz"
    with ZipFile(archive) as z:
        infos = z.infolist()
        require(len(infos) <= 10000, "archive has too many members")
        require(len({x.filename for x in infos}) == len(infos),
                "duplicate archive member names")
        for info in infos:
            # Never follow archive-provided links, and reject unchecked metadata.
            checked_member(info)
        if not any(x.filename == "SHA256SUMS" for x in infos):
            raise ValueError("archive has no SHA256SUMS provenance entry")
        member = next((x for x in infos if x.filename == target_name), None)
        if member is None:
            raise ValueError(f"member not found: {target_name}")
        require(member.file_size > 0, "requested CNF member is empty")
        hashes = {}
        with z.open("SHA256SUMS") as stream:
            for raw in stream:
                line = raw.decode('utf-8').rstrip("\r\n")
                if not line:
                    continue
                match = re.fullmatch(r"([0-9A-Fa-f]{64}) ([ *])(.+)", line)
                require(match is not None, "malformed SHA256SUMS entry")
                digest_hex, marker, name = match.groups()
                require(name not in hashes, f"duplicate SHA256SUMS entry: {name}")
                hashes[name] = digest_hex.lower()
        require(hashes.get(target_name), "requested member is absent from SHA256SUMS")
        (out / "input").mkdir(parents=True, exist_ok=True)
        final = out / "input" / f"{case}.cnf.gz"
        fd, name = tempfile.mkstemp(prefix=".incoming-", dir=final.parent)
        try:
            with os.fdopen(fd, "wb") as destination, z.open(member) as stream:
                digest_member = hashlib.sha256()
                while chunk := stream.read(1 << 20):
                    destination.write(chunk)
                    digest_member.update(chunk)
                destination.flush()
                os.fsync(destination.fileno())
            signature = digest_member.hexdigest()
            require(signature == hashes[target_name], "requested archive member fails its hash")
            os.replace(name, final)
        except BaseException:
            Path(name).unlink(missing_ok=True)
            raise
    provenance = {"archive_sha256": file_hash(archive), "member": target_name,
                  "member_sha256": signature, "case": case}
    atomic_json(out / "input" / "source.json", provenance)
    return final


def input_from(args, out):
    if args.archive is not None:
        require(args.case and re.fullmatch(r"52_(star|triangle)_[012]", args.case),
                "--case must be one of the six supplied K52 case names")
        require(args.cnf is None, "--cnf and --archive are mutually exclusive")
        return archive_member(args.archive, args.case, out)
    require(args.cnf is not None, "provide --cnf FILE or --archive ZIP --case CASE")
    require(args.case is None, "--case requires --archive; a direct --cnf has no case selector")
    source = args.cnf.resolve()
    require(source.is_file(), f"input does not exist: {source}")
    return source


def policy_spec(args, source):
    formula, origin = external_formula(source)
    groups = fresh_source_groups(formula)
    priorities = [x for x in (args.root_group, args.next_group) if x is not None]
    require(all(type(x) is int and x in groups for x in priorities),
            "requested root/nested literal must begin an exact-one group in this input")
    require(args.policy != "palette" or groups,
            "palette mode requires an exact-one four-literal group; use --policy lookahead")
    require(len(priorities) == len(set(priorities)),
            "root and nested group priorities must be distinct")
    root = ROOT / "tools/drat-trim"
    require(file_hash(BINARY) == EXPECTED_SOLVER
            and file_hash(ROOT / "bin/kissat") == EXPECTED_KISSAT
            and file_hash(root) == EXPECTED_CHECKER,
            "solver/checker binaries do not match the tested native hashes")
    return dict(seconds=args.seconds, total_seconds=args.total_seconds,
                conflicts=args.conflicts, check_seconds=args.check_seconds,
                lookahead=args.lookahead, max_nodes=args.max_nodes,
                method=args.method, native_policy="default", again=False,
                checker=str(root), policy=args.policy,
                palette_groups=groups, palette_priority=priorities,
                outer_seconds=args.outer_seconds)


def valid_budgets(args):
    for key in ("seconds", "total_seconds", "conflicts", "check_seconds", "lookahead", "max_nodes"):
        require(getattr(args, key) > 0, f"{key} must be positive")
    require(args.total_seconds >= args.seconds,
            "total_seconds must be at least the per-leaf seconds cap")
    if args.outer_seconds is not None:
        require(args.outer_seconds > 0, "outer_seconds must be positive")


def require_model_for_smoke(model, clauses):
    from problem import check_model
    check_model(clauses, [], model, 1)


def outer_deadline(argv):
    """Give GNU timeout the whole command, including solver and proof replay."""
    argv = list(sys.argv[1:] if argv is None else argv)
    seconds = None
    for index, token in enumerate(argv):
        if token == "--outer-seconds":
            require(seconds is None, "outer-seconds may be given only once")
            require(index + 1 < len(argv), "outer-seconds requires an integer")
            seconds = int(argv[index + 1])
        elif token.startswith("--outer-seconds="):
            require(seconds is None, "outer-seconds may be given only once")
            seconds = int(token.split("=", 1)[1])
    if seconds is None or os.environ.get("K52CC_INNER_TIMEOUT") == "1":
        return None
    require(seconds > 0, "outer_seconds must be positive")
    timeout = shutil.which("timeout")
    require(timeout is not None, "GNU timeout is required for --outer-seconds")
    environment = dict(os.environ, K52CC_INNER_TIMEOUT="1")
    command = [timeout, "--kill-after=5s", str(seconds), sys.executable,
               str(Path(__file__).resolve()), *argv]
    completed = subprocess.run(command, env=environment, check=False)
    if completed.returncode in (124, 137):
        print("outer deadline reached; preserved receipts, not case closure", file=sys.stderr)
    return completed.returncode


def main(argv=None):
    outer_rc = outer_deadline(argv)
    if outer_rc is not None:
        return outer_rc
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    for name in ("run", "resume", "verify", "doctor", "smoke"):
        p = commands.add_parser(name)
        p.add_argument("--out", type=Path, required=(name != "doctor"))
    p = commands.choices["run"]
    p.add_argument("--cnf", type=Path)
    p.add_argument("--archive", type=Path)
    p.add_argument("--case")
    for name in ("run", "resume"):
        p = commands.choices[name]
        for option, default in (("seconds", 60), ("total-seconds", 240),
                                ("conflicts", 100000), ("check-seconds", 120),
                                ("lookahead", 12), ("max-nodes", 32)):
            p.add_argument("--" + option, type=int,
                           default=default if name == "run" else None)
        p.add_argument("--method", choices=("isolated", "compact"), default="isolated" if name == "run" else None)
        p.add_argument("--policy", choices=("palette", "lookahead"), default="palette" if name == "run" else None)
        p.add_argument("--root-group", type=int, default=None, help="literal beginning the first exact-one group")
        p.add_argument("--next-group", type=int, default=None, help="priority literal for subsequent open groups")
        p.add_argument("--outer-seconds", type=int, default=None,
                       help="GNU timeout -k 5s; a killed run stays OPEN")
        if name == "run":
            p.add_argument("--cube", default="", help="explicit comma-separated assumptions, empty by default")
    args = parser.parse_args(argv)
    if args.cmd == "doctor":
        return doctor()
    out = args.out.resolve()
    if args.cmd == "smoke":
        result = smoke(out)
        print(json.dumps(result, indent=2, sort_keys=True))
        return result
    if args.cmd == "run":
        valid_budgets(args)
        with writer_lock(out):
            require(not (out / "plan.json").exists(), "run already has a plan; use resume")
            source = input_from(args, out)
            spec = policy_spec(args, source)
            from nested_cc import find_row_cube
            run = PaletteRun.new_external(source, out, spec, find_row_cube(args.cube))
            result = run.execute()
    else:
        overrides = {"total_seconds": getattr(args, "total_seconds", None)}
        with writer_lock(out):
            require((out / "plan.json").is_file(), "no plan to resume or verify")
            saved = read_json(out / "plan.json")
            if getattr(args, "policy", None) is not None:
                require(saved["policy"] == args.policy, "changing plan policy requires a fresh run directory")
            if getattr(args, "method", None) is not None:
                require(saved.get("method", "isolated") == args.method,
                        "changing composition method requires a fresh run directory")
            requested = [x for x in (getattr(args, "root_group", None),
                                     getattr(args, "next_group", None)) if x is not None]
            saved_priority = saved.get("palette_priority", [])
            require(not requested or requested == saved_priority[:len(requested)],
                    "changing group priorities requires a fresh run directory")
            if args.cmd == "verify":
                require(all(getattr(args, key, None) is None for key in
                            ("seconds", "conflicts", "check_seconds", "lookahead",
                             "max_nodes", "total_seconds", "outer_seconds")),
                        "proof budgets belong to run/resume, not read-only verify")
            for option in ("seconds", "conflicts", "check_seconds", "lookahead", "max_nodes"):
                value = getattr(args, option, None)
                if value is not None:
                    require(value > 0, f"{option} must be positive")
                    if option == "max_nodes":
                        require(saved.get("max_nodes") is None or value >= saved["max_nodes"],
                                "cannot reduce the existing node cap")
                    else:
                        require(value == saved.get(option),
                                f"changing {option} requires a fresh run directory")
            if getattr(args, "total_seconds", None) is not None:
                require(args.total_seconds > 0 and args.total_seconds >= saved["seconds"],
                        "total_seconds must be positive and at least the per-leaf cap")
            run = PaletteRun.resume(out, overrides)
            if getattr(args, "max_nodes", None) is not None:
                run.spec["max_nodes"] = args.max_nodes
            if args.cmd == "verify":
                result = run.rerun_verification()
                result.update(query_sha256=file_hash(run.base), origin=run.spec["origin"])
                if result["status"] == "OPEN":
                    result["pending"] = run.frontier()
            else:
                result = run.execute()
    atomic_json(out / "report.json", result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return result


def smoke(out):
    """Actual complete proof, checked model and corrupt-proof controls."""
    from palette_cc import group_cnf
    with writer_lock(out):
        raw = group_cnf()
        groups = fresh_source_groups(raw)
        nv, clauses = read_dimacs(raw)
        source = out / "input" / "demo.cnf"
        source.parent.mkdir(parents=True, exist_ok=True)
        if (out / "plan.json").exists():
            run = PaletteRun.resume(out)
        else:
            spec = dict(seconds=10, total_seconds=120, conflicts=10000, check_seconds=30,
                        lookahead=12, max_nodes=32, method="isolated", native_policy="default",
                        again=False, checker=str(CHECKER), policy="palette",
                        palette_groups=groups, palette_priority=[])
            source.write_bytes(raw)
            run = PaletteRun.new_external(source, out, spec)
        assert run.spec["row"] is None
        # Exercise actual four-child traversal without pretending this is a run
        # whose root returned OPEN. All child solves and proof replays are real.
        normal_probe = run.probe
        from nested_cc import SCHEMA
        def forced_root(node, remaining):
            path = run.receipt_path(node)
            if node["node"] == "r" and not path.exists():
                pol = dict(engine="native", native_policy=run.spec["native_policy"],
                           solver_sha256=file_hash(BINARY), conflicts=run.spec["conflicts"],
                           checker_sha256=file_hash(CHECKER))
                rec = dict(schema=SCHEMA, status="OPEN", node="r", cube=[],
                           plan_id=run.spec["plan_id"], policy=pol,
                           allocated_seconds=remaining, elapsed_wall_s=0.0,
                           accounted_wall_s=0.0,
                           reason="DRIVER_CONTROL: forced root OPEN only")
                path.parent.mkdir(parents=True, exist_ok=True)
                atomic_json(path, rec)
                return rec
            return normal_probe(node, remaining)
        run.probe = forced_root
        result = run.execute()
        assert result["status"] == "VERIFIED_UNSAT", result
        good, log = check_trace(run.base, out / "parent.drat", CHECKER, 30)
        assert good, log
        saved = out / "parent.drat"
        raw_proof = saved.read_bytes()
        saved.write_bytes(raw_proof[:-1])
        assert saved.stat().st_size == len(raw_proof) - 1, "corrupt control did not modify proof"
        bad, bad_log = check_trace(run.base, saved, CHECKER, 30)
        assert not bad, f"truncated proof was accepted: {bad_log}"
        saved.write_bytes(raw_proof)
        assert check_trace(run.base, saved, CHECKER, 30)[0]
        sat = out / "sat.cnf"
        sat.write_text("p cnf 1 1\n1 0\n")
        from types import SimpleNamespace
        answered = solve(sat, out, [], SimpleNamespace(seconds=5, conflicts=100,
                                                      native_policy="default", lrat_trim=None), False)
        require(answered["status"] == "SAT", answered)
        require_model_for_smoke(read_json(out / "model.json"), [[1]])
        return {"status": "PASS", "complete_parent_replayed": True,
                "sat_model_checked": True, "pending_case_status": "not applicable to toy control"}


def doctor():
    kissat = ROOT / "bin/kissat"
    require(file_hash(BINARY) == EXPECTED_SOLVER
            and file_hash(kissat) == EXPECTED_KISSAT
            and file_hash(CHECKER) == EXPECTED_CHECKER,
            "binary identity check failed")
    scratch = ROOT.parent.parent / ".scratch"
    scratch.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".doctor-", dir=scratch) as temp:
        cnf = Path(temp) / "unit.cnf"
        proof = Path(temp) / "empty.drat"
        cnf.write_text("p cnf 1 2\n1 0\n-1 0\n")
        proof.write_bytes(b"")
        passed, log = check_trace(cnf, proof, CHECKER, 30)
        require(passed, log)
    import pysat
    print(json.dumps({"status": "PASS", "python_sat": pysat.__version__,
                      "cadical_sha256": file_hash(BINARY), "kissat_sha256": file_hash(kissat),
                      "drat_trim_sha256": file_hash(CHECKER),
                      "platform": os.uname().machine}, indent=2))
    return {"status": "PASS"}


if __name__ == "__main__":
    outcome = main()
    if isinstance(outcome, int):
        raise SystemExit(outcome)
