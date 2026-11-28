"""Exact four-way recursive splitting, layered on the checked nested runner.

A candidate is four consecutive literals with an ALO clause and all six
pairwise AMO clauses. The child branches retain the whole ordered parent
cube. Full-case completion is still verified by the ordinary leaf/model and
parent-DRAT gates; local colour choices alone do not prove a Ramsey result.
"""
from __future__ import annotations

from collections import Counter
import math
from pathlib import Path
import time

from cubing import propagator
from export_drat import binary_steps, compact_leaf, isolated_leaf, put
from campaign import check_trace
from nested_cc import SCHEMA, NestedRun, atomic_json, inner_coverage, read_json
from problem import file_hash, read_dimacs, require


def one_hot_groups(clauses, nv):
    """Return eligible first literals, not any presumed edge or K58 mapping."""
    rows = {tuple(sorted(c)) for c in clauses}
    result = []
    for first in range(1, nv - 2):
        literals = list(range(first, first + 4))
        a, b, c, d = literals
        keys = (literals, [a, b], [a, c], [a, d], [b, c], [b, d], [c, d])
        if tuple(literals) in rows and all(tuple(sorted([-x, -y])) in rows for x, y in keys[1:]):
            result.append(first)
    return result


def fresh_source_groups(raw):
    nv, clauses = read_dimacs(raw)
    return one_hot_groups(clauses, nv)


class PaletteRun(NestedRun):
    """NestedRun with four-child exact-one groups and full parent composition."""

    def __init__(self, out, spec):
        super().__init__(out, spec)
        self.groups = tuple(spec.get("palette_groups", ()))
        self.ordered = []
        if self.spec.get("policy") == "palette":
            require(self.groups, "palette policy requires a four-literal exact-one group")

    @classmethod
    def new_external(cls, source, out, spec, cube=()):
        run = super().new_external(source, out, spec, cube)
        run._prepare_palette()
        return run

    @classmethod
    def resume(cls, out, overrides=None):
        run = super().resume(out, overrides)
        run._prepare_palette()
        return run

    def _prepare_palette(self):
        if self.spec.get("policy") != "palette":
            return
        occurrences = Counter(abs(v) for c in read_dimacs(self.base.read_bytes())[1] for v in c)
        weights = {g: sum(occurrences[g + i] for i in range(4)) for g in self.groups}
        priorities = list(self.spec.get("palette_priority", []))
        require(all(v in self.groups for v in priorities),
                "requested palette literal does not begin an exact-one group")
        require(len(priorities) == len(set(priorities)), "duplicate palette priority")
        chosen = set(priorities)
        self.ordered = [*priorities,
            *sorted((g for g in self.groups if g not in chosen),
                    key=lambda g: (-weights[g], g))]

    def _group_literals(self, group):
        return [group + i for i in range(4)]

    def _current_group(self, cube):
        """Continue a negative hue chain, otherwise choose a fresh group."""
        for group in self.ordered:
            literals = self._group_literals(group)
            if any(v in cube for v in literals):
                continue  # a hue is already selected
            if all(v in cube or -v in cube for v in literals):
                continue  # the decision is explicit in the cube
            negatives = 0
            while negatives < 3 and -literals[negatives] in cube:
                negatives += 1
            if negatives >= 3:
                continue  # ALO forces the fourth hue; no fresh decision remains.
            if negatives:
                candidate = literals[negatives]
                if candidate not in cube and -candidate not in cube:
                    return group
        for group in self.ordered:
            if all(v in cube or -v in cube for v in self._group_literals(group)):
                continue
            if any(v in cube for v in self._group_literals(group)):
                continue
            return group
        return None

    def choose_palette(self, node):
        group = self._current_group(node["cube"])
        if group is None:
            return None
        literals = self._group_literals(group)
        require(any(value not in node["cube"] and -value not in node["cube"]
                    for value in literals), "requested palette decision repeats its group")
        clauses = read_dimacs(self.base.read_bytes())[1]
        solver, root_fixed, feasible = propagator(clauses)
        if not feasible:
            return None
        ok, trail = solver.propagate(assumptions=node["cube"])
        if not ok:
            return None
        here = root_fixed.union(trail or (), node["cube"])
        counts, feasible = [], []
        with solver:
            for lit in literals:
                if lit in here or -lit in here:
                    return None
                possible, extended = solver.propagate(assumptions=[*node["cube"], lit])
                feasible.append(possible)
                counts.append(len(set(extended or ()) - here - {lit}) if possible else 0)
        # Failure count and two-sided propagation guide, not a K58 root template.
        failures = feasible.count(False)
        score = (failures, min(counts), sum(counts), math.prod(1 + x for x in counts), -group)
        return {"literals": literals, "up_counts": counts, "score": list(score),
                "group_first_literal": group}

    def split(self, node):
        started = time.monotonic()
        if self.spec.get("policy") == "palette":
            selected = self.choose_palette(node)
            if selected is not None:
                selected_literals = selected["literals"]
                children = [dict(node=node["node"] + str(i), cube=node["cube"] + [lit])
                            for i, lit in enumerate(selected_literals)]
                coverage = inner_coverage([c["cube"] for c in children], self.base,
                                          self.node_dir(node) / "cover",
                                          parent_cube=node["cube"], seconds=5)
                policy = dict(engine="native", native_policy=self.spec["native_policy"],
                              solver_sha256=file_hash(__import__('native_leaf').BINARY),
                              conflicts=self.spec["conflicts"],
                              checker_sha256=file_hash(Path(self.spec["checker"])))
                rec = dict(schema=SCHEMA, status="SPLIT", node=node["node"],
                           cube=node["cube"], plan_id=self.spec["plan_id"],
                           split=selected_literals[0], split_kind="one_hot_four",
                           group=selected_literals,
                           children=children, cover=coverage,
                           selection=selected, policy=policy,
                           split_wall_s=time.monotonic() - started)
                require(coverage["exhaustive"],
                        f"four-colour cover did not replay at {node['node']}")
                self.store_split_receipt(node, rec)
                return children
        # An explicit, ordinary binary fallback when no new hue is appropriate.
        return super().split(node)

    def rec_children(self, node, rec):
        if rec.get("split_kind") == "one_hot_four":
            group = rec.get("group")
            require(isinstance(group, list) and len(group) == 4
                    and all(type(x) is int and 1 <= x <= self.spec["variables"] for x in group),
                    f"invalid palette group at {node['node']}")
            require(rec.get("children") == [dict(node=node["node"] + str(i),
                                                 cube=node["cube"] + [lit])
                                          for i, lit in enumerate(group)],
                    f"wrong or missing palette children at {node['node']}")
            return [dict(node=c["node"], cube=list(c["cube"])) for c in rec["children"]]
        return super().rec_children(node, rec)

    def resume_split_children(self, node, rec):
        if rec.get("split_kind") == "one_hot_four":
            return self.rec_children(node, rec)
        return super().resume_split_children(node, rec)

    def export(self, checker, checker_seconds=300):
        """Reuse checked leaf guards, then discharge every split correctly."""
        require(self.verify_subtree(dict(node="r", cube=[])) == "CHECKED_UNSAT",
                "cannot compose an incomplete or satisfiable palette tree")
        target = self.out / "parent.drat"
        if target.exists():
            # The already-composed parent proof has its own replay contract.
            return super().export(checker, checker_seconds)
        records = [read_json(path / "receipt.json")
                   for path in sorted(self._root.glob("r*"), key=lambda p: len(p.name))]
        method = self.spec.get("method", "isolated")
        require(method in ("isolated", "compact"), "unknown proof-composition method")
        # Temporary compositions are not exposed as a completed parent.
        import tempfile
        with tempfile.TemporaryDirectory(prefix="compose-", dir=self.out) as temp:
            candidate = Path(temp) / "parent.drat"
            offset = self.spec["variables"]
            with candidate.open("wb") as dest:
                for rec in sorted((r for r in records if r["status"] == "CHECKED_UNSAT"),
                                  key=lambda r: r["node"]):
                    guard = [-v for v in rec["cube"]]
                    proof = self.node_dir(rec) / "proof.drat"
                    steps = binary_steps(proof)
                    if method == "compact":
                        compact_leaf(dest, steps, guard)
                    else:
                        clauses = read_dimacs(self.base.read_bytes())[1]
                        offset = isolated_leaf(dest, clauses, rec["cube"], steps,
                                               self.spec["variables"], offset)
                for rec in sorted((r for r in records if r["status"] == "SPLIT"),
                                  key=lambda r: len(r["node"]), reverse=True):
                    if rec.get("split_kind") == "one_hot_four":
                        for lit in rec["group"]:
                            put(dest, [-lit, *(-v for v in rec["cube"])])
                    else:
                        put(dest, [-rec["split"], *(-v for v in rec["cube"])])
                    # The all-negative children clauses imply this guard.
                    # At the root it is the final empty clause.
                    put(dest, [-v for v in rec["cube"]])
            options = ("-U",) if method == "compact" else ()
            passed, log = check_trace(self.base, candidate, checker,
                                      checker_seconds, *options)
            require(passed, f"palette parent DRAT failed replay ({method}): {log}")
            import os
            os.link(candidate, target)
        return {"status": "VERIFIED_UNSAT", "query_sha256": file_hash(self.base),
                "drat_sha256": file_hash(target), "drat_bytes": target.stat().st_size,
                "method": method}

    def frontier(self):
        pending = []
        def visit(node):
            path = self.receipt_path(node)
            if not path.exists():
                pending.append(dict(node=node["node"], cube=node["cube"], status="NOT_RUN"))
                return
            rec = read_json(path)
            if rec["status"] != "SPLIT":
                if rec["status"] != "CHECKED_UNSAT":
                    pending.append(dict(node=node["node"], cube=node["cube"],
                                        status=rec["status"]))
                return
            for child in self.rec_children(node, rec):
                visit(child)
        root = dict(node="r", cube=[])
        visit(root)
        return pending

    def report(self, model_rec, queue):
        report = super().report(model_rec, queue)
        if report["status"] == "VERIFIED_UNSAT":
            report["proof_state"] = "parent-level DRAT replayed for the exact query_sha256"
        elif report["status"] == "OPEN":
            report["pending"] = self.frontier()
        return report


def group_cnf():
    """A tiny complete UNSAT control, with all four exact colour branches closed."""
    clauses = [[1, 2, 3, 4]]
    clauses += [[-i, -j] for i in range(1, 5) for j in range(i + 1, 5)]
    clauses += [[-i, 5] for i in range(1, 5)]
    clauses += [[-i, -5] for i in range(1, 5)]
    return f"p cnf 5 {len(clauses)}\n".encode() + b"".join(
        " ".join(map(str, c)).encode() + b" 0\n" for c in clauses)
