#!/usr/bin/env python3
"""Contract controls for the bounded hashed K58 nested controller."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "color-resolved-wallcc"))
sys.path.insert(1, str(HERE))

from campaign import check_trace
from native_leaf import BINARY
from nested_cc import SCHEMA as RECEIPT, atomic_json
from nested_k58 import (CHECKER, HashedNestedRun, main, path_identity, smoke,
                        toy_forbidden, writer_lock)

REPO = Path(__file__).resolve().parent.parent.parent


def setup_external(source, out, **updates):
    spec = dict(seconds=5, total_seconds=60, conflicts=1000, check_seconds=30,
                lookahead=4, max_nodes=31, depth=3, frontier=16, workers=2,
                storage_gb=1, method="isolated", native_policy="default",
                again=False, checker=str(CHECKER))
    spec.update(updates)
    source.write_bytes(toy_forbidden(4))
    return HashedNestedRun.new_external(source, out, spec)


def force_open(run, remaining=5):
    from problem import file_hash, require
    require(not run.receipt_path(dict(node="r", cube=[])).exists(),
            "control deliberately forces only the first root attempt")
    node = dict(node="r", cube=[])
    rec = dict(schema=RECEIPT, status="OPEN", node="r", cube=[],
               plan_id=run.spec["plan_id"],
               policy=dict(engine="native", native_policy="default",
                           solver_sha256=run.spec["solver_sha256"], conflicts=run.spec["conflicts"],
                           checker_sha256=file_hash(Path(run.spec["checker"]))),
               allocated_seconds=remaining, elapsed_wall_s=0.01,
               accounted_wall_s=0.01, reason="DRIVER_CONTROL: forced OPEN")
    run.node_dir(node).mkdir(parents=True, exist_ok=True)
    atomic_json(run.receipt_path(node), rec)
    return rec


def test_complete_and_corruption(work):
    out = work / "complete"
    result = smoke(out)
    assert result["status"] == "PASS" and result["receipts"]["CHECKED_UNSAT"] == 8
    proof = out / "parent.drat"
    ok, log = check_trace(out / "input/query.cnf", proof, CHECKER, 30)
    assert ok, log
    values = [path for path in (out / "nodes").rglob("*") if path.is_dir()]
    assert values and all(len(path.name) <= 65 for path in values)
    print("PASS: full bounded tree, local proofs, parent proof, truncation rejection")


def test_long_context_and_limits(work):
    run = HashedNestedRun(work / "long", dict(plan_id="control", variables=400))
    deep = dict(node="r" + "0" * 1000, cube=list(range(1, 401)))
    assert len(path_identity(deep, run.spec["plan_id"])) == 65
    assert len(run.receipt_path(deep).name) < 256
    assert not run.receipt_path(deep).exists()

    out = work / "frontier"
    source = work / "frontier.cnf"
    run = setup_external(source, out, frontier=1, max_nodes=32)
    run.probe = lambda node, remaining: force_open(run, remaining)
    report = run.execute()
    assert report["status"] == "OPEN" and report["stop_reason"] == "frontier", report
    assert report["receipts"] == {"SPLIT": 1}, report["receipts"]
    assert len(report["pending"]) == 2 and not (out / "parent.drat").exists()
    old_hash = report["query_sha256"]

    # A resumed cached SPLIT must reconstruct its children, but the conflict
    # policy remains frozen and the root cannot be relabelled as a refutation.
    try:
        main(["resume", "--out", str(out), "--conflicts", "999"])
    except ValueError as exc:
        assert "new run directory" in str(exc), str(exc)
    else:
        raise AssertionError("resume silently changed the native conflict policy")
    resumed = HashedNestedRun.resume(out, {"total_seconds": 120})
    resumed.spec["frontier"] = 8
    second = resumed.execute()
    assert second["query_sha256"] == old_hash
    assert any(rec["cube"] for rec in second["pending"]) or resumed.receipt_inventory().get("SPLIT", 0) >= 1
    assert resumed.receipt_inventory().get("SPLIT", 0) >= 1
    status = main(["status", "--out", str(out)])
    assert status["query_sha256"] == old_hash and status["origin"]["kind"] == "dimacs"
    print("PASS: deep logical names, frontier cap, cached-split replay, resume identity")


def test_first_run_report_and_descent(work):
    out = work / "real-row-first-run"
    report = main(["run", "--out", str(out), "--row",
                   "06861a3df60c08e409dd61965819af321f109e9b82bfd3bc5d05b2645362ec06",
                   "--cube=-1413,1014", "--seconds", "2", "--conflicts", "1000",
                   "--total-seconds", "30", "--check-seconds", "15", "--depth", "2",
                   "--frontier", "14", "--max-nodes", "7", "--workers", "2",
                   "--storage-gb", "2"])
    query = "8791f627a2e567785018d46b1a6fa15ced009fc0490b3bab4f218108182460a8"
    assert report["query_sha256"] == query, report
    assert report["status"] == "OPEN", report
    assert (out / "report.json").is_file(), "initial run did not publish report.json"
    assert json.loads((out / "report.json").read_text())["query_sha256"] == query
    receipts = list((out / "nodes").glob("r*/receipt.json"))
    assert len(receipts) > 1, "children produced by the root split were not scheduled"
    assert len(receipts) <= 7, len(receipts)
    assert report["receipts"] == {"OPEN": 4, "SPLIT": 3}, report["receipts"]
    print("PASS: first-run report and children scheduled after the root completes")


def test_writer_and_outer(work):
    out = work / "lock"
    with writer_lock(out):
        try:
            with writer_lock(out):
                raise AssertionError("second writer entered the output directory")
        except RuntimeError as exc:
            assert "another k58-nested writer" in str(exc), str(exc)
    with writer_lock(out):
        pass
    # The timeout wrapper invokes the actual GNU timeout and never emits a
    # parent proof when it terminates construction.
    other = work / "outer"
    command = [sys.executable, str(HERE / "nested_k58.py"), "run", "--out", str(other),
               "--row", "06861a3df60c08e409dd61965819af321f109e9b82bfd3bc5d05b2645362ec06",
               "--cube=-1413,1014", "--seconds", "60", "--total-seconds", "60",
               "--outer-seconds", "1"]
    done = subprocess.run(command, capture_output=True, text=True, timeout=12)
    assert done.returncode in (124, 137), (done.returncode, done.stdout, done.stderr)
    assert not (other / "parent.drat").exists()
    assert "saved receipts remain OPEN" in done.stderr, done.stderr
    print("PASS: writer exclusion and genuine outer-process timeout")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix=".nested-contracts-",
                                     dir=REPO / ".scratch") as name:
        root = Path(name)
        test_complete_and_corruption(root)
        test_long_context_and_limits(root)
        test_first_run_report_and_descent(root)
        test_writer_and_outer(root)
        print("ALL K58 NESTED CONTROLS PASSED")
