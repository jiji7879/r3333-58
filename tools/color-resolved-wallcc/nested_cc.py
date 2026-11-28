#!/usr/bin/env python3
"""Opt-in, resumable recursive cube-and-conquer with ordinary unit clauses.

This is deliberately separate from the flat ``wallcc`` schema and defaults.
Every cube is frozen into the actual solver input. OPEN at a local time cap
causes an independently checked binary child split. No solver-state snapshot,
OPEN-as-UNSAT, or child-only closure is accepted. A closed subtree implies a
DRAT proof of its own parent query, exported by the selected composition method
and replayed before any terminal claim.
"""
from __future__ import annotations

import argparse
from collections import deque
import json
import os
from pathlib import Path
import tempfile
import time
from types import SimpleNamespace

from campaign import check_trace
from cubing import cover, make_tree, propagator
from export_drat import binary_steps, compact_leaf, isolated_leaf, put
from leafcert import check_cube, dimacs_header, run_kissat, verify_drat
from native_leaf import BINARY, solve
from problem import (digest, extend_dimacs, file_hash, json_bytes, lookup,
                     read_dimacs, require, row_formula)

SCHEMA = "nested-cc-1"


def atomic_json(path, value):
    """Publish metadata atomically; never expose a half-written receipt."""
    path = Path(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".",
                                     delete=False) as stream:
        payload = json.dumps(value, sort_keys=True, indent=2) + "\n"
        stream.write(payload.encode())
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(stream.name, path)


def read_json(path):
    return json.loads(Path(path).read_bytes())


def inner_coverage(children, parent, workdir, *, parent_cube=(), conflicts=10000, seconds=60):
    """Refute ``parent AND every negated child cube``.

    ``leafcert.coverage`` intentionally wants an unconditional tautology.  An
    inner cube is a conditional cover instead: models of the parent are the
    only models that matter.  Therefore the exact parent bytes *and the
    current-node units* must be in the checked formula.  Otherwise the check
    can require a stronger, generally false, global disjunction.
    """
    children = [list(c) for c in children]
    require(len(children) >= 2, "a recursive split needs at least two children")
    parent = Path(parent)
    nv, nc, off = dimacs_header(parent)
    if parent_cube:
        check_cube(parent_cube, nv)
    for cube in children:
        check_cube(cube, nv)
    key = {tuple(sorted(c)) for c in children}
    require(len(key) == len(children), "duplicate child cube in inner cover")
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    blocking = workdir / "blocking.cnf"
    with parent.open("rb") as src, blocking.open("wb") as out:
        src.seek(off)
        out.write(f"p cnf {nv} {nc + len(parent_cube) + len(children)}\n".encode())
        while chunk := src.read(1 << 20):
            out.write(chunk)
        # The current node's own units define the actual inner parent P_A.
        for lit in parent_cube:
            out.write(f"{lit} 0\n".encode())
        for cube in children:
            out.write((" ".join(str(-v) for v in cube) + " 0\n").encode())
    result = run_kissat(blocking, workdir / "blocking.drat", conflicts, seconds)
    exhaustive = result["verdict"] == "UNSAT"
    if exhaustive:
        result["drat"] = verify_drat(blocking, workdir / "blocking.drat")
        exhaustive = result["drat"]["verified"]
    return {"cubes": len(children), "blocking_cnf": str(blocking),
            "blocking_sha256": file_hash(blocking),
            "parent_cube": list(parent_cube), "parent_query_sha256": file_hash(parent),
            "exhaustive": exhaustive, "solver": result}


def find_row_cube(text):
    cube = [] if not text.strip() else [int(x) for x in text.split(",")]
    require(all(type(v) is int and v != 0 for v in cube), "invalid cube literal")
    require(len(cube) == len(set(cube)), "duplicate cube literal")
    require(all(-v not in cube for v in cube), "contradictory initial cube")
    return cube


def subcube(node, positive):
    return {"node": node["node"] + ("1" if positive else "0"),
            "cube": node["cube"] + [node["split"] if positive else -node["split"]]}


class NestedRun:
    def __init__(self, out, spec):
        self.out = Path(out).resolve()
        self.out.mkdir(parents=True, exist_ok=True)
        self.spec = spec
        self.base = self.out / "input" / "query.cnf"
        self._root = self.out / "nodes"

    @classmethod
    def new(cls, row, cube, out, spec):
        # Refuse a duplicate before touching an existing immutable checkpoint.
        require(not (Path(out).resolve() / "plan.json").exists(),
                "run already has a plan; use resume")
        base = row_formula(row, "retry" if spec["tier"] == "retry" else "first")
        origin_digest = digest(base)
        run = cls(out, spec)
        run.base.parent.mkdir(parents=True, exist_ok=True)
        raw_parent = run.base.parent / "parent-without-cube.cnf"
        raw_parent.write_bytes(base)
        extend_dimacs(raw_parent, run.base, [(v,) for v in cube])
        raw_parent.unlink()
        spec = dict(spec, origin={"kind": "wall", "id": row["id"], "tier": spec["tier"],
                                 "initial_cube": cube, "parent_sha256": origin_digest},
                    query_sha256=file_hash(run.base), solver_sha256=file_hash(BINARY))
        require(spec.get("method", "isolated") in ("compact", "isolated"),
                "unknown composition method")
        # Physical row identity is preserved even if a different cube is used
        # elsewhere; no original-row closure is inferred from this query.
        if row["id"] == "06861a3df60c08e409dd61965819af321f109e9b82bfd3bc5d05b2645362ec06":
            require(origin_digest == "90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae",
                    "retained parent's reconstructed bytes changed")
            if cube == [-1413, 1014]:
                require(file_hash(run.base) == "8791f627a2e567785018d46b1a6fa15ced009fc0490b3bab4f218108182460a8",
                        "retained cube's reconstructed bytes changed")
        nv, clauses = read_dimacs(run.base.read_bytes())
        require(all(abs(v) <= nv for v in cube), "initial cube exceeds host variable range")
        spec["variables"] = nv
        spec["clauses"] = len(clauses)
        spec["plan_id"] = digest(json_bytes({k: spec[k] for k in sorted(spec)
                                           if k not in ("plan_id", "deadline")}))
        run.spec = spec
        atomic_json(run.out / "plan.json", spec)
        return run

    @classmethod
    def resume(cls, out, overrides=None):
        overrides = overrides or {}
        out = Path(out).resolve()
        spec = read_json(out / "plan.json")
        if total := overrides.get("total_seconds"):
            require(total >= spec["total_seconds"], "cannot reduce cumulative campaign budget")
            spec["total_seconds"] = total
        require(not overrides.get("new", False), "explicit duplicate start is not allowed")
        run = cls(out, spec)
        require(file_hash(run.base) == spec["query_sha256"], "stored query bytes changed")
        # Keep the immutable original identity in the receipt chain, while a
        # larger total explicitly authorises more future work, never more past work.
        spec["previous_plan_id"] = spec.get("previous_plan_id", spec["plan_id"])
        spec["current_budget_seconds"] = spec["total_seconds"]
        return run

    def node_dir(self, node):
        return self._root / node["node"]

    def receipt_path(self, node):
        return self.node_dir(node) / "receipt.json"

    def receipt(self, node, required=False):
        path = self.receipt_path(node)
        if not path.exists():
            require(not required, f"missing receipt for {node['node']}")
            return None
        rec = read_json(path)
        require(rec["schema"] == SCHEMA and rec["node"] == node["node"]
                and rec["cube"] == node["cube"], f"receipt context mismatch at {node['node']}")
        require(rec["plan_id"] == self.spec["plan_id"], f"receipt is from another plan: {node['node']}")
        policy = dict(engine="native", native_policy=self.spec["native_policy"],
                      solver_sha256=file_hash(BINARY), conflicts=self.spec["conflicts"],
                      checker_sha256=file_hash(Path(self.spec["checker"])))
        require(rec["policy"] == policy, f"engine/checker policy mismatch at {node['node']}")
        if rec["status"] == "CHECKED_UNSAT":
            self.verify_leaf_rec(node, rec)
        elif rec["status"] == "CHECKED_SAT":
            self.verify_model_rec(node, rec)
        return rec

    def update_cursor(self, status, queue):
        atomic_json(self.out / "cursor.json", dict(plan_id=self.spec["plan_id"], status=status,
                    next=[v["node"] for v in queue], spent_wall_s=self.spent_records()))

    def log(self, value):
        print(json.dumps(value, sort_keys=True), flush=True)

    def probe(self, node, remaining):
        """Fresh ordinary CNF, then DRAT or a checked model, atomically kept."""
        directory = self.node_dir(node)
        directory.mkdir(parents=True, exist_ok=True)
        existing = self.receipt_path(node)
        if existing.exists():
            rec = self.receipt(node)
            status = rec["status"]
            if status == "SPLIT":
                return rec
            if status == "CHECKED_UNSAT":
                return rec
            if status == "CHECKED_SAT":
                return rec
            if status == "OPEN" and rec.get("allocated_seconds") == remaining and not self.spec["again"]:
                return rec
            if status not in ("OPEN", "CHECK_FAILED", "SPLIT"):
                raise ValueError(f"unsupported cached status {status} at {node['node']}")
        if node["cube"]:
            from leafcert import check_cube
            check_cube(node["cube"], self.spec["variables"])
        policy = dict(engine="native", native_policy=self.spec["native_policy"],
                      solver_sha256=file_hash(BINARY), conflicts=self.spec["conflicts"],
                      checker_sha256=file_hash(Path(self.spec["checker"])))
        started = time.monotonic()
        with tempfile.TemporaryDirectory(prefix="try-", dir=directory) as name:
            args = SimpleNamespace(seconds=remaining, conflicts=self.spec["conflicts"],
                                  native_policy=self.spec["native_policy"], lrat_trim=None)
            result = solve(self.base, Path(name), node["cube"], args, True)
            rec = dict(schema=SCHEMA, status=result["status"], node=node["node"],
                       cube=node["cube"], plan_id=self.spec["plan_id"], policy=policy,
                       allocated_seconds=remaining)
            if result["status"] == "UNSAT":
                proof = Path(name) / "leaf.drat"
                assert proof.is_file(), "UNSAT result emitted no proof"
                qsha = result.get("query_sha256")
                hash_query = directory / "query.cnf"
                extend_dimacs(self.base, hash_query, [(v,) for v in node["cube"]])
                require(qsha is None or qsha == file_hash(hash_query), "unexpected native query pin")
                passed, log = check_trace(hash_query, proof, self.spec["checker"],
                                          max(1, min(self.spec["check_seconds"],
                                                     int(self.remaining()) or 1)))
                rec.update(status="CHECKED_UNSAT" if passed else "CHECK_FAILED", checker_log=log)
                if passed:
                    proof.replace(directory / "proof.drat")
                    rec["proof_sha256"] = file_hash(directory / "proof.drat")
                    rec["query_sha256"] = file_hash(hash_query)
            elif result["status"] == "SAT":
                model = json.loads((Path(name) / "model.json").read_bytes())
                nv, clauses = read_dimacs(self.base.read_bytes())
                from problem import check_model
                check_model(clauses, node["cube"], model, nv)
                hash_query = directory / "query.cnf"
                extend_dimacs(self.base, hash_query, [(v,) for v in node["cube"]])
                atomic_json(directory / "model.json", model)
                rec.update(status="CHECKED_SAT", model_sha256=file_hash(directory / "model.json"),
                           query_sha256=file_hash(hash_query))
            elif result["status"] == "OPEN":
                rec.update(reason=result.get("reason", "local cap"))
            else:
                raise ValueError(f"solver failed before evidence: {result}")
            rec.update(solver=result, elapsed_wall_s=time.monotonic() - started)
        # An UNSAT proof is named only after successful replay. A failed check
        # leaves CHECK_FAILED, not a reusable proof receipt.
        atomic_json(self.receipt_path(node), rec)
        assert rec["status"] != "UNSAT"
        return rec

    def split(self, node):
        """Choose one ordinary cube literal, then verify it covers both children."""
        started = time.monotonic()
        clauses = read_dimacs(self.base.read_bytes())[1]
        from pentagons import marked_variables
        solver, fixed, _ = propagator(clauses)
        special = marked_variables(self.spec["row"]) if self.spec.get("row") is not None else []
        depth = len(node["cube"]) + 1
        splits = make_tree(clauses, self.spec["variables"], special, [],
                           depth, self.spec["lookahead"], solver, fixed, True,
                           root_cube=node["cube"])
        if not splits:
            rec = dict(schema=SCHEMA, status="OPEN", reason="no fresh split literal",
                       node=node["node"], cube=node["cube"], plan_id=self.spec["plan_id"],
                       allocated_seconds=self.spec["seconds"],
                       elapsed_wall_s=time.monotonic() - started,
                       policy=dict(engine="native", native_policy=self.spec["native_policy"],
                                   solver_sha256=file_hash(BINARY), conflicts=self.spec["conflicts"],
                                   checker_sha256=file_hash(Path(self.spec["checker"]))))
            atomic_json(self.receipt_path(node), rec)
            return []
        require(len(splits) == 1, "invalid fresh split count; solve must not be skipped")
        split_var = next(iter(splits.values()))
        require(1 <= split_var <= self.spec["variables"], "invalid split literal")
        require(split_var not in node["cube"] and -split_var not in node["cube"],
                f"split literal already represented at {node['node']}")
        # Traverse the new tree with the same nonempty root, checking that both
        # expected children use complementary physical variables exactly once.
        produced = [(child, tuple(cs)) for child, cs in
                    cover(splits, self.spec["variables"], depth, root_cube=node["cube"])]
        expected = [("r0", (*node["cube"], -split_var)),
                    ("r1", (*node["cube"], split_var))]
        assert produced == expected, (produced, expected)
        node["split"] = split_var
        children = [subcube(node, True), subcube(node, False)]
        require(children[0]["cube"][-1] == split_var and children[1]["cube"][-1] == -split_var,
                "split construction must be a binary exact cover")
        directory = self.node_dir(node)
        directory.mkdir(parents=True, exist_ok=True)
        ca = directory / "cover"
        ca.mkdir(exist_ok=True)
        result = inner_coverage([c["cube"] for c in children], self.base, ca,
                                parent_cube=node["cube"], conflicts=10000, seconds=5)
        ok = result["exhaustive"]
        rec = dict(schema=SCHEMA, status="SPLIT", node=node["node"], cube=node["cube"],
                   plan_id=self.spec["plan_id"], split=split_var,
                   children=[c["node"] for c in children], cover=result,
                   split_wall_s=time.monotonic() - started,
                   policy=dict(engine="native", native_policy=self.spec["native_policy"],
                               solver_sha256=file_hash(BINARY), conflicts=self.spec["conflicts"],
                               checker_sha256=file_hash(Path(self.spec["checker"]))))
        atomic_json(self.receipt_path(node), rec)
        require(ok, f"independent inner coverage proof failed at {node['node']}")
        return children

    def spent_records(self):
        """Non-refundable work across every actual past attempt, including checks.

        Native=1.9s/native.json unused historical files are not read. Each fresh
        solve/check spends once; cached closed leaves contribute their recorded
        cost from the original attempt, not a new attempt.
        """
        return sum(rec.get("elapsed_wall_s", rec.get("split_wall_s", 0.0))
                   for path in self._root.glob("r*/receipt.json") for rec in (read_json(path),))

    def remaining(self):
        return self.spec["total_seconds"] - self.spent_records()

    def verify_leaf_rec(self, node, rec):
        proof = self.node_dir(node) / "proof.drat"
        require(proof.is_file() and file_hash(proof) == rec["proof_sha256"], f"proof changed at {node['node']}")
        query = self.node_dir(node) / "query.cnf"
        require(file_hash(query) == rec["query_sha256"], f"query changed at {node['node']}")
        # Rebind the receipt to the frozen parent and ordered path, not just to
        # an arbitrary proof/query pair carrying self-consistent saved hashes.
        with tempfile.TemporaryDirectory(prefix="rebind-", dir=self.node_dir(node)) as temp:
            expected = Path(temp) / "query.cnf"
            extend_dimacs(self.base, expected, [(v,) for v in node["cube"]])
            require(file_hash(expected) == rec["query_sha256"],
                    f"query is not parent plus the ordered cube at {node['node']}")
        ok, log = check_trace(query, proof, self.spec["checker"], self.spec["check_seconds"])
        require(ok, f"refutation replay failed at {node['node']}: {log}")

    def verify_model_rec(self, node, rec):
        model_path = self.node_dir(node) / "model.json"
        require(model_path.is_file() and file_hash(model_path) == rec["model_sha256"],
                f"model changed at {node['node']}")
        model = read_json(model_path)
        nv, clauses = read_dimacs(self.base.read_bytes())
        from problem import check_model
        check_model(clauses, node["cube"], model, nv)

    def verify_subtree(self, node):
        """Replay the complete local induction; empty inputs are not closed."""
        directory = self.node_dir(node)
        if not self.receipt_path(node).exists():
            return "OPEN"
        rec = self.receipt(node, required=True)
        if rec["status"] in ("CHECKED_SAT", "CHECKED_UNSAT"):
            return rec["status"]
        if rec["status"] != "SPLIT":
            return "OPEN"
        require(rec.get("children") == [node["node"] + "1", node["node"] + "0"],
                f"wrong or missing children at {node['node']}")
        require(type(rec["split"]) is int and 1 <= rec["split"] <= self.spec["variables"],
                f"invalid stored split at {node['node']}")
        children = [dict(node=c) for c in rec["children"]]
        for child in children:
            child["cube"] = node["cube"] + [rec["split"] if child["node"] == node["node"] + "1"
                                           else -rec["split"]]
        states = [self.verify_subtree(child) for child in children]
        if "CHECKED_SAT" in states:
            return "CHECKED_SAT"
        if states != ["CHECKED_UNSAT"] * 2:
            return "OPEN"
        cover = rec["cover"]
        require(cover["exhaustive"] and cover["solver"]["drat"]["verified"], f"cover replay missing at {node['node']}")
        # Rebuild the independent blocking proof from the stored children, not
        # from the expected order of some external tree.
        with tempfile.TemporaryDirectory(prefix="covercheck-", dir=directory) as temp:
            result = inner_coverage([c["cube"] for c in children], self.base, Path(temp),
                                    parent_cube=node["cube"],
                                    conflicts=10000, seconds=self.spec["check_seconds"])
            require(result["exhaustive"], f"inner cover is not exhaustive at {node['node']}")
            require(file_hash(Path(temp) / "blocking.cnf") == cover["blocking_sha256"],
                    f"inner cover input changed at {node['node']}")
        return "CHECKED_UNSAT"

    def export(self, checker, checker_seconds=300):
        """Compose a flattened proof for exactly this original cube query."""
        nodes = []
        for path in sorted(self._root.glob("r*"), key=lambda p: len(p.name)):
            rec = read_json(path / "receipt.json")
            nodes.append(rec)
        target = self.out / "parent.drat"
        if target.exists():
            result = read_json(self.out / "result.json")
            expected = result.get("drat_sha256", file_hash(target))
            require(expected == file_hash(target), "existing parent proof has a different identity")
            method = result.get("method", self.spec.get("method", "isolated"))
            require(method in ("compact", "isolated"), "unknown composition method")
            options = ("-U",) if method == "compact" else ()
            ok, log = check_trace(self.base, target, checker, checker_seconds, *options)
            require(ok, f"stored exported parent DRAT failed replay: {log}")
            return {"status": "VERIFIED_UNSAT", "drat_sha256": file_hash(target),
                    "drat_bytes": target.stat().st_size, "query_sha256": file_hash(self.base)}
        target.parent.mkdir(parents=True, exist_ok=True)
        used, splits = {}, {}
        for rec in nodes:
            if rec["status"] == "SPLIT":
                splits[rec["node"]] = rec["split"]
            elif rec["status"] == "CHECKED_UNSAT":
                used[rec["node"]] = rec
        require(used, "no checked leaves to export")
        with tempfile.TemporaryDirectory(prefix="join-", dir=self.out) as name:
            candidate = Path(name) / "candidate.drat"
            method = self.spec.get("method", "isolated")
            require(method in ("compact", "isolated"), "unknown composition method")
            with candidate.open("wb") as dest:
                offset = self.spec["variables"]
                for node, rec in sorted(used.items()):
                    steps = binary_steps(self.node_dir(rec) / "proof.drat")
                    guard = [-v for v in rec["cube"]]
                    if method == "compact":
                        compact_leaf(dest, steps, guard)
                    else:
                        clauses = read_dimacs(self.base.read_bytes())[1]
                        offset = isolated_leaf(dest, clauses, rec["cube"], steps,
                                               self.spec["variables"], offset)
                for name, value in sorted(splits.items(), key=lambda item: len(item[0]), reverse=True):
                    rec = next(c for c in nodes if c["node"] == name)
                    # The negation of (split-node and its chosen child literal):
                    # the child literal is followed by every older unit.
                    cube = rec["cube"]
                    put(dest, [-value, *(-v for v in cube)])
            options = ("-U",) if method == "compact" else ()
            ok, log = check_trace(self.base, candidate, checker or self.spec["checker"],
                                  checker_seconds, *options)
            require(ok, f"composed parent DRAT failed replay ({method}): {log}")
            os.link(candidate, target)
        return {"status": "VERIFIED_UNSAT", "drat_sha256": file_hash(target),
                "drat_bytes": target.stat().st_size, "query_sha256": file_hash(self.base),
                "method": method}

    def execute(self):
        queue = deque([dict(node="r", cube=[])])
        while queue:
            node = queue.popleft()
            if self.remaining() <= 0:
                queue.appendleft(node)
                break
            remaining = min(self.spec["seconds"], max(1, int(self.remaining())))
            # Stop cleanly rather than using a fractional new budget as another 60s.
            if self.remaining() < self.spec["seconds"]:
                queue.appendleft(node)
                break
            cached = self.receipt_path(node).exists()
            rec = self.probe(node, remaining)
            if rec["status"] == "SPLIT":
                require(isinstance(rec.get("split"), int), f"missing stored split at {node['node']}")
                node["split"] = rec["split"]
            self.log(dict(node=node["node"], status=rec["status"], cube_depth=len(node["cube"]),
                          spent_wall_s=round(self.spent_records(), 3), cached_input=cached))
            if rec["status"] == "CHECKED_SAT":
                return self.report(rec, queue)
            if rec["status"] == "CHECKED_UNSAT":
                continue
            if rec["status"] == "CHECK_FAILED":
                self.update_cursor("CHECK_FAILED", queue)
                return self.report(rec, queue)
            if rec["status"] == "OPEN":
                children = self.split(node)
                if not children:
                    self.update_cursor("OPEN_NO_FRESH_SPLIT", queue.copy())
                    continue
                # Try positive first, then negative. The parent is not revisited
                # as a leaf; its result exists only after its children finish.
                queue.extendleft(reversed(children))
                self.update_cursor("DESCENDING", queue.copy())
            elif rec["status"] == "SPLIT":
                queue.extendleft(reversed([subcube(node, False), subcube(node, True)]))
        return self.report(None, queue)

    def report(self, model_rec, queue):
        if model_rec is not None and model_rec["status"] == "CHECKED_SAT":
            report = {"status": "VERIFIED_SAT", "model_leaf": model_rec["node"]}
        elif model_rec is not None and model_rec["status"] == "CHECK_FAILED":
            report = {"status": "CHECK_FAILED"}
        else:
            terminal = self.verify_subtree(dict(node="r", cube=[]))
            if terminal == "CHECKED_UNSAT":
                report = self.export(
                                      self.spec["checker"], self.spec["check_seconds"])
            else:
                report = {"status": "OPEN", "reason": "budget exhausted" if self.remaining() <= 0
                          else "unverified remaining branches"}
        report.update({"root_cube": [], "origin": self.spec["origin"],
                       "remaining_wall_s": round(self.remaining(), 3),
                       "proof_state": "logged partial results; OPEN is not refutation"})
        atomic_json(self.out / "result.json", report)
        return report

    def rerun_verification(self):
        state = self.verify_subtree(dict(node="r", cube=[]))
        if state == "CHECKED_SAT":
            return {"status": "VERIFIED_SAT", "note": "a checked model exists at the leaf"}
        if state == "CHECKED_UNSAT":
            target = self.out / "parent.drat"
            if target.exists():
                require(file_hash(target) == read_json(self.out / "result.json").get("drat_sha256", file_hash(target)),
                        "exported parent proof identity mismatch")
                method = self.spec.get("method", "isolated")
                require(method in ("compact", "isolated"), "unknown composition method")
                options = ("-U",) if method == "compact" else ()
                ok, log = check_trace(self.base, target, self.spec["checker"],
                                      self.spec["check_seconds"], *options)
                require(ok, f"stored parent proof failed replay: {log}")
                return {"status": "VERIFIED_UNSAT", "parent_sha256": file_hash(self.base),
                        "proof_sha256": file_hash(target)}
            return self.export( self.spec["checker"], self.spec["check_seconds"])
        return {"status": "OPEN", "note": "not every inner branch has been DRAT checked"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name, doc in (("run", "new nested run"), ("resume", "continue a nested run"),
                      ("verify", "independently replay a nested tree")):
        p = sub.add_parser(name, description=doc)
        p.add_argument("out", type=Path)
        p.add_argument("--seconds", type=int, default=60)
        p.add_argument("--conflicts", type=int, default=100000)
        p.add_argument("--total-seconds", type=int, default=900)
        p.add_argument("--check-seconds", type=int, default=300)
        p.add_argument("--lookahead", type=int, default=12)
        p.add_argument("--method", choices=("compact", "isolated"), default="isolated",
                       help="parent DRAT composition; compact is replayed RUP-only")
        p.add_argument("--native-policy", choices=("default", "search-only"), default="default")
        p.add_argument("--again", action="store_true")
        p.add_argument("--no-execute", action="store_true", help="do not claim full parent export; replay a node only")
        if name == "run": parser.set_defaults(cmd="run")
        if name == "run":
            p.add_argument("--row", required=True)
            p.add_argument("--cube", default="-1413,1014")
            p.add_argument("--tier", choices=("first", "retry"), default="first")
    args = parser.parse_args(argv)
    if args.cmd == "run":
        require(args.seconds > 0 and args.conflicts > 0 and args.total_seconds >= args.seconds,
                "invalid cumulative budget")
        cube = find_row_cube(args.cube)
        row = lookup(args.row)
        out = args.out.resolve()
        spec = dict(seconds=args.seconds, conflicts=args.conflicts, total_seconds=args.total_seconds,
                    check_seconds=args.check_seconds, lookahead=args.lookahead,
                    native_policy=args.native_policy, method=args.method, again=args.again, row=row)
        # Used only in the pilot CLI mapping. Import lazily to keep construction pure.
        from problem import ROOT
        spec["checker"] = str(ROOT / "tools/drat-trim")
        spec["tier"] = args.tier
        run = NestedRun.new(row, cube, out, spec)
        report = run.execute() if not args.no_execute else {"status": "PREPARED"}
        atomic_json(out / "report.json", report)
        return report
    if args.cmd == "resume":
        run = NestedRun.resume(args.out, dict(total_seconds=args.total_seconds)
                              if args.total_seconds != 900 else {})
        run.spec.update(seconds=args.seconds, conflicts=args.conflicts, check_seconds=args.check_seconds,
                        lookahead=args.lookahead, native_policy=args.native_policy, again=args.again)
        report = run.execute() if not args.no_execute else {"status": "PREPARED"}
        return report
    run = NestedRun.resume(args.out)
    return run.rerun_verification()


if __name__ == "__main__":
    print(json.dumps(main(), sort_keys=True))
