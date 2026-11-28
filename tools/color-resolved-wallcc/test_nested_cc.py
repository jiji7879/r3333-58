#!/usr/bin/env python3
"""Small full-tree controls for the opt-in nested C&C runner."""
from __future__ import annotations

import json
from pathlib import Path
import shutil

import nested_cc
from cubing import cover, make_tree, propagator
from nested_cc import NestedRun, atomic_json, inner_coverage, read_json
from problem import digest, file_hash, json_bytes

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parent.parent / ".scratch" / "nested-cc-controls"


def setup(name, clauses, nv, total=600):
    out = (WORK / name).resolve()
    out.mkdir(parents=True, exist_ok=True)
    spec = dict(schema="nested-cc-1", seconds=60, total_seconds=total, conflicts=10000,
                check_seconds=300, lookahead=12, native_policy="default", again=False,
                variables=nv, clauses=len(clauses), tier="first", row=None,
                origin={"kind": "dimacs", "source": name})
    run = NestedRun(out, spec)
    run.base.parent.mkdir(parents=True, exist_ok=True)
    body = ("p cnf %d %d\n" % (nv, len(clauses)) +
            "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)).encode()
    run.base.write_bytes(body)
    spec["query_sha256"] = file_hash(run.base)
    from native_leaf import BINARY
    spec["solver_sha256"] = file_hash(BINARY)
    spec["checker"] = str(ROOT / "tools" / "drat-trim")
    spec["plan_id"] = digest(json_bytes({k: spec[k] for k in sorted(spec)
                                       if k not in ("plan_id", "deadline")}))
    run.spec = spec
    atomic_json(out / "plan.json", spec)
    return run


class OneForcedOpen(NestedRun):
    force_nodes = {"r"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.real_calls = 0

    def probe(self, node, remaining):
        path = self.receipt_path(node)
        if node["node"] in self.force_nodes and not path.exists():
            policy = dict(engine="native", native_policy=self.spec["native_policy"],
                          solver_sha256=self.spec["solver_sha256"],
                          conflicts=self.spec["conflicts"],
                          checker_sha256=file_hash(Path(self.spec["checker"])))
            rec = dict(schema="nested-cc-1", status="OPEN", node="r", cube=[],
                       plan_id=self.spec["plan_id"], policy=policy,
                       allocated_seconds=remaining, elapsed_wall_s=0.02)
            path.parent.mkdir(parents=True, exist_ok=True)
            atomic_json(path, rec)
            return rec
        if path.exists():
            return super().probe(node, remaining)
        self.real_calls += 1
        return super().probe(node, remaining)


class DeepForcedOpen(OneForcedOpen):
    force_nodes = {"r", "r1"}

    def split(self, node):
        """Prescribe valid splits to isolate traversal from heuristic choice."""
        import time
        from native_leaf import BINARY
        from problem import file_hash
        prefix_lits = node["cube"]
        if len(prefix_lits) >= self.spec["variables"]:
            return []
        variable = len(prefix_lits) + 1
        assert variable not in prefix_lits and -variable not in prefix_lits
        node["split"] = variable
        children = []
        for yes in (True, False):
            children.append({"node": node["node"] + ("1" if yes else "0"),
                             "cube": prefix_lits + [variable if yes else -variable]})
        start = time.monotonic()
        directory = self.node_dir(node)
        directory.mkdir(parents=True, exist_ok=True)
        result = inner_coverage([c["cube"] for c in children], self.base,
                                directory / "cover", parent_cube=prefix_lits,
                                conflicts=10000, seconds=5)
        assert result["exhaustive"]
        rec = dict(schema="nested-cc-1", status="SPLIT", node=node["node"],
                   cube=prefix_lits, split=variable, children=[c["node"] for c in children],
                   cover=result, plan_id=self.spec["plan_id"],
                   split_wall_s=time.monotonic() - start,
                   policy=dict(engine="native", native_policy=self.spec["native_policy"],
                               solver_sha256=file_hash(BINARY),
                               conflicts=self.spec["conflicts"],
                               checker_sha256=file_hash(Path(self.spec["checker"]))))
        self.store_split_receipt(node, rec)
        return children


def test_root_cube():
    clauses = [[1, 2], [1, -2], [-1, 2], [1, 3], [2, 3]]
    for root in ([], [1], [1, 2]):
        solver, fixed, ok = propagator(clauses)
        assert ok
        depth = len(root) + 1
        splits = make_tree(clauses, 3, [], [], depth, 8, solver, fixed, True,
                           root_cube=root)
        assert len(splits) == 1 and splits["r"] not in root
        assert -splits["r"] not in root
        leaves = cover(splits, 3, depth, root_cube=root)
        variable = splits["r"]
        assert leaves == [("r0", tuple(root) + (-variable,)),
                          ("r1", tuple(root) + (variable,))], leaves
    for function, args in ((make_tree, (clauses, 3, [], [], 3, 8)),
                           (cover, ({}, 3, 3))):
        arguments = list(args)
        if function is make_tree:
            solver, fixed, ok = propagator(clauses)
            assert ok
            arguments += [solver, fixed, True]
        try:
            function(*arguments, root_cube=[1, 2, 3])
        except ValueError as exc:
            assert "absolute depth" in str(exc), str(exc)
        else:
            raise AssertionError("a truncated root_cube depth was accepted")
    # Passing a stale ancestor choice to the helper is explicitly rejected.
    try:
        cover({"r": 1}, 3, 2, root_cube=[1])
    except ValueError as exc:
        assert "invalid split" in str(exc), str(exc)
    else:
        raise AssertionError("cover reselected an ancestor literal")
    print("PASS: real root_cube lookahead helpers prevent ancestor re-selection")


def test_origin_rebinding():
    """Synthetic wall origin, without requiring any retained wall checkpoint."""
    out = (WORK / "origin-control").resolve()
    out.mkdir(parents=True, exist_ok=True)
    row = {"id": "synthetic-control"}
    body = b"p cnf 3 3\n1 2 0\n-1 3 0\n-2 -3 0\n"
    real_row_formula, real_lookup = nested_cc.row_formula, nested_cc.lookup
    nested_cc.row_formula = lambda unused_row, unused_tier: body
    nested_cc.lookup = lambda unused_id: row
    try:
        spec = dict(seconds=60, total_seconds=600, conflicts=10000,
                    check_seconds=300, lookahead=12, native_policy="default",
                    method="isolated", again=False, row=row, tier="first",
                    checker=str(ROOT / "tools" / "drat-trim"))
        run = NestedRun.new(row, [1], out, spec)
        assert NestedRun.resume(out).spec["plan_id"] == run.spec["plan_id"]
        increased = NestedRun.resume(out, {"total_seconds": 700})
        assert increased.spec["total_seconds"] == 700
        assert (out / "budget.json").exists()
        # A subsequent plain resume cannot silently refund or revoke the grant.
        assert NestedRun.resume(out).spec["total_seconds"] == 700
        assert NestedRun.resume(out).spec["plan_id"] == run.spec["plan_id"]
        report = run.report(None, [])
        assert report["assumed_cube"] == [1] and report["nested_root_cube"] == []
        assert report["query_sha256"] == run.spec["query_sha256"]
        path = out / "plan.json"
        saved = path.read_bytes()
        # Changing supplied budgets silently must fail plan-identity validation.
        tampered = read_json(path)
        tampered["total_seconds"] += 1
        atomic_json(path, tampered)
        try:
            NestedRun.resume(out)
        except ValueError as exc:
            assert "identity" in str(exc), str(exc)
        else:
            raise AssertionError("a plan with changed identity was accepted")
        # Remove the now-tested budget so its valid plan guard does not mask
        # the separate origin/query consistency check below.
        (out / "budget.json").unlink()
        tampered["origin"]["initial_cube"] = [2]
        tampered["plan_id"] = nested_cc.plan_identity(tampered)
        atomic_json(path, tampered)
        try:
            NestedRun.resume(out)
        except ValueError as exc:
            assert "initial cube" in str(exc), str(exc)
        else:
            raise AssertionError("an origin inconsistent with the query was accepted")
        path.write_bytes(saved)
    finally:
        nested_cc.row_formula, nested_cc.lookup = real_row_formula, real_lookup
    print("PASS: plan identity and wall-origin cube are rebound on resume")


def main():
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    test_root_cube()
    test_origin_rebinding()
    forbidden = [(1, 2, 3), (1, 2, -3), (1, -2, 3), (1, -2, -3),
                 (-1, 2, 3), (-1, 2, -3), (-1, -2, 3), (-1, -2, -3)]
    # Construct the tiny plan directly, keeping the real engine and checker.
    first = setup("unsat", forbidden, 3)
    first = OneForcedOpen(first.out, first.spec)
    outcome = first.execute()
    assert outcome["status"] == "VERIFIED_UNSAT", outcome
    all_receipts = [read_json(p) for p in first._root.glob("r*/receipt.json")]
    assert len([receipt for receipt in all_receipts if receipt["status"] == "CHECKED_UNSAT"]) == 2, all_receipts
    leaves = [receipt for receipt in all_receipts if receipt["status"] == "CHECKED_UNSAT"]
    assert all(receipt["proof_sha256"] for receipt in leaves)
    assert all(leaf["status"] == "CHECKED_UNSAT" for leaf in leaves)
    # Model checking is independent of the executing driver and replays actual proof bytes.
    replay = first.rerun_verification()
    assert replay["status"] == "VERIFIED_UNSAT", replay
    assert first.real_calls == 2, first.real_calls
    root_account = first.receipt(dict(node="r", cube=[]))
    assert abs(root_account["accounted_wall_s"]
               - root_account["split_wall_s"] - 0.02) < 1e-12, root_account
    paid_before_restart = first.spent_records()

    # A duplicate start must not overwrite the working query before refusing.
    query_hash = file_hash(first.base)
    try:
        NestedRun.new({"id": "not-used-before-the-plan-guard"}, [], first.out,
                      {"tier": "first"})
    except ValueError as exc:
        assert "use resume" in str(exc), str(exc)
    else:
        raise AssertionError("duplicate new run was accepted")
    assert file_hash(first.base) == query_hash

    # Replay rebuilds the expected path input, even if the stored query and
    # its receipt hash have been changed together.
    chosen = next(rec for rec in leaves if rec["node"] == "r1")
    saved = first.node_dir(chosen)
    receipt_file = first.receipt_path(chosen)
    receipt_bytes = receipt_file.read_bytes()
    receipt = read_json(receipt_file)
    good_query = saved.joinpath("query.cnf").read_bytes()
    wrong_query = first.node_dir(next(rec for rec in leaves if rec["node"] == "r0")) / "query.cnf"
    saved.joinpath("query.cnf").write_bytes(wrong_query.read_bytes())
    receipt["query_sha256"] = file_hash(wrong_query)
    atomic_json(receipt_file, receipt)
    try:
        first.receipt(chosen)
    except (ValueError, AssertionError) as exc:
        assert "ordered cube" in str(exc), str(exc)
    else:
        raise AssertionError("a query inconsistent with its ordered cube was accepted")
    saved.joinpath("query.cnf").write_bytes(good_query)
    receipt_file.write_bytes(receipt_bytes)

    # A cached SPLIT must recheck its cover before entering either child.
    root_receipt_path = first.receipt_path(dict(node="r", cube=[]))
    root_receipt_bytes = root_receipt_path.read_bytes()
    broken = read_json(root_receipt_path)
    broken["cover"]["exhaustive"] = False
    atomic_json(root_receipt_path, broken)
    try:
        first.probe(dict(node="r", cube=[]), 60)
    except ValueError as exc:
        assert "cover" in str(exc), str(exc)
    else:
        raise AssertionError("an invalid cached SPLIT was descended without a cover check")
    root_receipt_path.write_bytes(root_receipt_bytes)

    restarted = OneForcedOpen.resume(first.out)
    resumed_calls = restarted.execute()
    assert resumed_calls["status"] == "VERIFIED_UNSAT", resumed_calls
    assert restarted.real_calls == 0, restarted.real_calls
    assert restarted.spent_records() == paid_before_restart

    # A truncated stored proof must not become a valid cached terminal result.
    leaf = next(p for rec in leaves for p in [first._root / rec["node"] / "proof.drat"])
    raw = leaf.read_bytes()
    leaf.write_bytes(raw[: max(1, len(raw) // 2)])
    try:
        first.receipt(dict(node=leaves[0]["node"], cube=leaves[0]["cube"]))
    except (ValueError, AssertionError) as exc:
        assert "proof" in str(exc).lower() or "replay" in str(exc).lower(), str(exc)
    else:
        raise AssertionError("truncated proof was accepted")

    exhausted = setup("exhausted", forbidden, 3, total=0)
    result = exhausted.execute()
    assert result["status"] == "OPEN", result
    assert not any(exhausted._root.glob("r*/proof.drat"))

    # A satisfiable example gets a model only, never an UNSAT proof.
    satBase = setup("satisfiable", [(1, 2)], 2)
    satisfiable = OneForcedOpen(satBase.out, satBase.spec)
    result = satisfiable.execute()
    assert result["status"] == "VERIFIED_SAT", result
    assert not (satisfiable.out / "parent.drat").exists()

    # The compact exporter is replayed with the same RUP-only restriction as
    # the flat path, rather than silently accepting a general RAT proof.
    compact_base = setup("compact", forbidden, 3)
    compact = OneForcedOpen(compact_base.out, compact_base.spec)
    compact.spec["method"] = "compact"
    real_check_trace = nested_cc.check_trace
    exported_options = []
    def recording_check_trace(*args, **kwargs):
        if len(args) > 1 and Path(args[1]).name in ("candidate.drat", "parent.drat"):
            exported_options.append(args[4:])
        return real_check_trace(*args, **kwargs)
    nested_cc.check_trace = recording_check_trace
    try:
        outcome = compact.execute()
        assert outcome["status"] == "VERIFIED_UNSAT" and outcome["method"] == "compact", outcome
        assert (compact.out / "parent.drat").is_file()
        assert compact.rerun_verification()["status"] == "VERIFIED_UNSAT"
    finally:
        nested_cc.check_trace = real_check_trace
    assert exported_options and all(options == ("-U",) for options in exported_options), exported_options

    print("PASS: timeout -> independent binary coverage -> nested proofs -> verified parent")
    print("PASS: restart reused closed sibling proofs without a fresh solver call")
    print("PASS: truncated leaf proof rejected; budget exhaustion and SAT stay non-refutations")

    # Four pigeons in two holes. Force TWO disjoint first opens, so this covers
    # genuinely nested global paths and more than one independent inner cover.
    pigeons = []
    for p in (1, 3, 5, 7):
        pigeons.append([p, p + 1])
        pigeons.append([-p, -(p + 1)])
    for a, b in ((1, 3), (1, 5), (1, 7), (3, 5), (3, 7), (5, 7)):
        pigeons.append([-a, -b])
    for a, b in ((2, 4), (2, 6), (2, 8), (4, 6), (4, 8), (6, 8)):
        pigeons.append([-a, -b])
    pigeon = setup("pigeon", pigeons, 8)
    deep = DeepForcedOpen(pigeon.out, pigeon.spec)
    outcome = deep.execute()
    assert outcome["status"] == "VERIFIED_UNSAT", outcome
    deep_leaves = [read_json(p) for p in deep._root.glob("r*/receipt.json")
                   if read_json(p)["status"] == "CHECKED_UNSAT"]
    assert len(deep_leaves) >= 3, len(deep_leaves)
    assert max(len(rec["cube"]) for rec in deep_leaves) >= 2, deep_leaves
    deep_receipt = read_json(deep.out / "result.json")
    assert deep_receipt["drat_sha256"], deep_receipt

    # Global child names are checked, rather than inferring a path polarity
    # from an arbitrary suffix. This does not re-run a native leaf search.
    root_receipt_path = deep.receipt_path(dict(node="r", cube=[]))
    root_receipt_bytes = root_receipt_path.read_bytes()
    broken = read_json(root_receipt_path)
    broken["children"] = ["r0"]
    atomic_json(root_receipt_path, broken)
    try:
        deep.verify_subtree(dict(node="r", cube=[]))
    except ValueError as exc:
        assert "children" in str(exc), str(exc)
    else:
        raise AssertionError("a missing or misnamed inner child was accepted")
    root_receipt_path.write_bytes(root_receipt_bytes)

    # The no-fresh-literal exit also retains the preceding paid OPEN attempt.
    no_fresh_base = setup("no-fresh", forbidden, 3)
    no_fresh = OneForcedOpen(no_fresh_base.out, no_fresh_base.spec)
    node = dict(node="r", cube=[])
    assert no_fresh.probe(node, 60)["status"] == "OPEN"
    real_make_tree = nested_cc.make_tree
    nested_cc.make_tree = lambda *args, **kwargs: {}
    try:
        assert no_fresh.split(node) == []
    finally:
        nested_cc.make_tree = real_make_tree
    rec = read_json(no_fresh.receipt_path(node))
    assert rec["status"] == "OPEN"
    assert rec["accounted_wall_s"] >= rec["elapsed_wall_s"] + 0.02 - 1e-12
    assert abs(no_fresh.spent_records() - rec["accounted_wall_s"]) < 1e-12
    print("PASS: nested global paths, both DRAT export modes and missing-child rejection")


if __name__ == "__main__":
    main()
