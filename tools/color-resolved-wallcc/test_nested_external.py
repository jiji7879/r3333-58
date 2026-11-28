#!/usr/bin/env python3
"""Small controls for the generic DIMACS nested-C&C adapter."""
from pathlib import Path
import shutil
import sys
import time

import leafcert
from nested_cc import NestedRun, read_json
from nested_external import main
from problem import digest, file_hash
from test_nested_cc import OneForcedOpen, setup

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent.parent / ".scratch" / "nested-external-controls"
SHAS = {"cadical": "a4a6dc61458f4fbb86cd4084e0249b0e93aae239816d58c3fb707a0a0bc7e48b"}


def write_source(name, clauses, nv):
    path = WORK / name
    path.write_text(f"p cnf {nv} {len(clauses)}\n" +
                    "".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
    return path


def forbidden(nv=3):
    return [[s * (i + 1) for i, s in enumerate(signs)]
            for signs in __import__('itertools').product((1, -1), repeat=nv)]


def main_control():
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    sat = write_source("sat.cnf", [[1, 2]], 2)
    result = main(["run", str(sat), "--out", str(WORK / "sat"),
                   "--seconds", "5", "--total-seconds", "5"])
    assert result["status"] == "VERIFIED_SAT", result
    plan = read_json(WORK / "sat/plan.json")
    assert plan["row"] is None and plan["origin"]["kind"] == "dimacs"
    assert plan["origin"]["initial_cube"] == []
    assert file_hash(WORK / "sat/input/query.cnf") == plan["query_sha256"]
    assert main(["verify", "--out", str(WORK / "sat")])["status"] == "VERIFIED_SAT"
    unsat = write_source("unsat.cnf", forbidden(), 3)
    result = main(["run", str(unsat), "--out", str(WORK / "unsat"),
                   "--seconds", "5", "--total-seconds", "5"])
    assert result["status"] == "VERIFIED_UNSAT", result
    assert (WORK / "unsat/parent.drat").is_file()

    capped_base = setup("external-capped", forbidden(), 3)
    capped = OneForcedOpen(capped_base.out, capped_base.spec)
    capped.spec["max_nodes"] = 1
    result = capped.execute()
    assert result["status"] == "OPEN", result
    assert capped.real_calls == 0, capped.real_calls

    saved = WORK / "unsat/nodes/r/proof.drat"
    raw = saved.read_bytes()
    saved.write_bytes(raw[:len(raw) // 2])
    assert saved.stat().st_size != len(raw), "truncation control did not modify the proof"
    try:
        NestedRun.resume(WORK / "unsat").rerun_verification()
    except (ValueError, AssertionError) as exc:
        assert "proof" in str(exc), str(exc)
    else:
        raise AssertionError("damaged external leaf proof accepted")
    saved.write_bytes(raw)
    before = file_hash(WORK / "unsat/input/query.cnf")
    try:
        main(["run", str(unsat), "--out", str(WORK / "unsat")])
    except ValueError as exc:
        assert "use resume" in str(exc), str(exc)
    else:
        raise AssertionError("duplicate external start accepted")
    assert file_hash(WORK / "unsat/input/query.cnf") == before
    assert main(["verify", "--out", str(WORK / "unsat")])["status"] == "VERIFIED_UNSAT"

    # Cooperative --time flags are not a hard deadline. A deliberately sleeping
    # subprocess must return UNKNOWN at the external deadline, never certify.
    started = time.monotonic()
    rec = leafcert._run_solver(
        [sys.executable, "-c", "import time; time.sleep(20)"], sat,
        WORK / "stalled.drat", parser=leafcert._kissat_stats, seconds=1)
    elapsed = time.monotonic() - started
    assert rec["verdict"] == "UNKNOWN" and rec["rc"] is None, rec
    assert 2.0 <= elapsed < 8.0, elapsed
    assert rec["reason"] == "external wall-time limit", rec
    print("PASS: external SAT/model, UNSAT/DRAT, plan binding, node cap, damaged-proof and duplicate-start controls")
    print("PASS: cooperative solver flag violation is stopped by the external deadline")


if __name__ == "__main__":
    main_control()
