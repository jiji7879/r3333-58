#!/usr/bin/env python3
"""Exact second-level centre-1/centre-2 support split for attached pb58c.py.

No solver is called. Full mode partitions attached satisfying assignments by
centre 2's selector, host-0 template position, and three physical intersection
counts. Support mode uses only physical edge literals. Red is attachment colour 0.
"""
from __future__ import annotations
import argparse, functools, hashlib, itertools, json, os, random, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
ATTACH = Path(os.environ.get("K58_PB_ATTACHMENTS", REPO / "attachments" / "see-what-you-can-qcx4"))
DIFFERENCE_COLORS = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = {21, 22, 28, 31, 37, 38, 44, 47, 88, 91, 104, 107, 140, 143, 188, 191}
PERMS = list(itertools.permutations(range(3)))
CELLS = [list(range(16, 30)), list(range(30, 44)), list(range(44, 58))]


def template(size, kind):
    if kind not in "UT": raise ValueError(kind)
    ans = [[0] * size for _ in range(size)]
    for u in range(size):
        for v in range(size):
            c = DIFFERENCE_COLORS[u ^ v]
            if kind == "T" and 16 * min(u, v) + max(u, v) in TRADE:
                c = (0, 2, 1)[c]
            ans[u][v] = c
    return ans


T15 = {k: template(15, k) for k in "UT"}


def automorphisms(t):
    n, ans = len(t), []
    def extend(p, unused):
        i = len(p)
        if i == n:
            ans.append(p); return
        for v in sorted(unused):
            if all(t[i][j] == t[v][w] for j, w in enumerate(p)):
                extend(p + (v,), unused - {v})
    extend((), frozenset(range(n)))
    return ans


AUT = {k: automorphisms(T15[k]) for k in "UT"}


@functools.lru_cache(None)
def palette_realizers(k, pi):
    """All q with T[k][q_i,q_j] = PERMS[pi][T[k][i,j]] for i != j."""
    M, p, answer = T15[k], PERMS[pi], []
    def visit(prefix, unused):
        i = len(prefix)
        if i == 15:
            answer.append(tuple(prefix)); return
        for v in sorted(unused):
            if all(M[v][prefix[j]] == p[M[i][j]] for j in range(i)):
                visit(prefix + (v,), unused - {v})
    visit((), frozenset(range(15)))
    return tuple(answer)


def orbit_reps(k):
    return [i for i in range(15) if i == min(g[i] for g in AUT[k])]


def parent_cases():
    return [(r, (k, pi, i)) for r in "UT" for k in "UT"
            for pi in range(6) for i in orbit_reps(k)]


def margins(k, pi, root):
    counts = [0, 0, 0]
    for j in range(15):
        if j != root:
            counts[PERMS[pi][T15[k][root][j]]] += 1
    ans = tuple(counts)
    assert sorted(ans) == [4, 5, 5]
    return ans


def layout(k, pi, root):
    """Centre 1's placement and fixed outer support by physical root cell."""
    place, nxt = {root: 0}, [0, 0, 0]
    for j in range(15):
        if j == root: continue
        cell = PERMS[pi][T15[k][root][j]]
        place[j] = CELLS[cell][nxt[cell]]
        nxt[cell] += 1
    support = tuple(tuple(place[j] for j in range(15)
                          if j != root and place[j] in CELLS[c]) for c in range(3))
    assert tuple(map(len, support)) == margins(k, pi, root)
    assert len({0, *(x for s in support for x in s)}) == 15
    return place, support


def overlap_vectors(a, b, exclude_outer13=True, max_outer=11):
    """Bounds q[c]=|S1[c] intersect S2[c]|; cells are disjoint.

    red_codegree(1,2) = 1 + sum(q) <= 12, so max_outer=11 is the sound default.
    max_outer=14 is retained for raw arithmetic negative controls only.
    """
    return [q for q in itertools.product(*(range(min(x, y) + 1) for x, y in zip(a, b)))
            if sum(q) <= max_outer and not (exclude_outer13 and sum(q) == 13)]


def support_shapes():
    return [(4, 5, 5), (5, 4, 5), (5, 5, 4)]


def physical_branches(parent, exclude_outer13=True, max_outer=11):
    """Support-only exact physical split; child template labels are not used."""
    a = margins(*parent)
    ans = [{"child_margins": b, "overlap": q} for b in support_shapes()
           for q in overlap_vectors(a, b, exclude_outer13, max_outer)]
    assert len({(x["child_margins"], x["overlap"]) for x in ans}) == len(ans)
    return ans


def full_branches(parent, exclude_outer13=True, max_outer=11, quotient_root_orbits=False):
    """Default: disjoint partition of attached SAT assignments.

    quotient_root_orbits=True is only a satisfiability-cover variant: local template
    automorphisms reconstruct fresh auxiliary assignments, so it is not the default
    disjoint assignment partition.
    """
    a, ans = margins(*parent), []
    for k in "UT":
        roots = orbit_reps(k) if quotient_root_orbits else range(15)
        for pi in range(6):
            for root in roots:
                b = margins(k, pi, root)
                for q in overlap_vectors(a, b, exclude_outer13, max_outer):
                    ans.append({"kind": k, "palette": pi, "root": root,
                                "child_margins": b, "overlap": q})
    keys = [(x["kind"], x["palette"], x["root"], tuple(x["overlap"])) for x in ans]
    assert len(set(keys)) == len(keys)
    return ans


def normalize_local(k, pi, root):
    """Centre-local re-extension to identity palette and a root orbit representative.

    Returns (target,(h_i)), with new placement P'[h_i] = old placement P[i].
    Physical edges and support intersections are unchanged.  This is a satisfiability
    cover, not a disjoint partition of old attached auxiliary assignments.
    """
    qs = palette_realizers(k, pi)
    assert len(qs) == {"U": 10, "T": 2}[k]
    q = qs[0]
    middle = q[root]
    rep = min(g[middle] for g in AUT[k])
    g = next(g for g in AUT[k] if g[middle] == rep)
    h = tuple(g[q[i]] for i in range(15))
    assert h[root] == rep and sorted(h) == list(range(15))
    assert all(T15[k][h[i]][h[j]] == PERMS[pi][T15[k][i][j]]
               for i in range(15) for j in range(i))
    return (k, 0, rep), h


def normalized_branches(parent, exclude_outer13=True, max_outer=11):
    """Projection cover after independent centre-local auxiliary normalization."""
    a, ans = margins(*parent), []
    for k in "UT":
        for root in orbit_reps(k):
            b = margins(k, 0, root)
            for q in overlap_vectors(a, b, exclude_outer13, max_outer):
                ans.append({"kind": k, "palette": 0, "root": root,
                            "child_margins": b, "overlap": q})
    keys = [(x["kind"], x["palette"], x["root"], tuple(x["overlap"])) for x in ans]
    assert len(set(keys)) == len(keys)
    return ans


def normalization_receipt():
    targets, maps = Counter(), []
    for k in "UT":
        for pi in range(6):
            for root in range(15):
                target, h = normalize_local(k, pi, root)
                targets[target] += 1
                maps.append({"source": [k, pi, root], "target": list(target),
                             "source_to_normal": h})
    expected = {(k, 0, r) for k in "UT" for r in orbit_reps(k)}
    assert set(targets) == expected and len(expected) == 12
    return {"old_parameter_keys": 180, "normal_form_keys": len(expected),
            "multiplicities": {str(k): v for k, v in sorted(targets.items())},
            "maps": maps,
            "semantics": "new[h[i]]=old[i]; distinct-edge palette identity checked; all physical edges and support intersections unchanged"}


def synthetic_supports(a, b, q):
    """Realize every arithmetic q by abstract supports in three 14-point cells."""
    sa, sb = [], []
    for c, (na, nb, nq) in enumerate(zip(a, b, q)):
        assert 0 <= nq <= min(na, nb) and na + nb - nq <= 14
        vertices = list(range(14 * c, 14 * c + 14))
        common = set(vertices[:nq])
        only_a = set(vertices[nq:na])
        only_b = set(vertices[na:na + nb - nq])
        sa.append(common | only_a); sb.append(common | only_b)
    assert tuple(map(len, sa)) == a and tuple(map(len, sb)) == b
    assert tuple(len(x & y) for x, y in zip(sa, sb)) == q
    return sa, sb


def source_receipts():
    return {name: hashlib.sha256((ATTACH / name).read_bytes()).hexdigest()
            for name in ("pb58c.py", "pb58w.py", "pb58w_run.py")}


def stats(exclude_outer13=True, max_outer=11):
    aut_sizes = {k: len(AUT[k]) for k in "UT"}
    reps = {k: orbit_reps(k) for k in "UT"}
    pcs = parent_cases()
    full_counts = [len(full_branches(case, exclude_outer13, max_outer)) for _, case in pcs]
    physical_counts = [len(physical_branches(case, exclude_outer13, max_outer)) for _, case in pcs]
    normalized_counts = [len(normalized_branches(case, exclude_outer13, max_outer)) for _, case in pcs]
    norm = normalization_receipt()
    by_shape = {}
    for a in support_shapes():
        for b in support_shapes():
            raw = overlap_vectors(a, b, False, 14)
            kept = overlap_vectors(a, b, exclude_outer13, max_outer)
            assert all(sum(q) <= 14 for q in raw)
            for q in raw: synthetic_supports(a, b, q)
            by_shape[f"{a}:{b}"] = {"raw": len(raw), "kept": len(kept),
                "codegree14_only": len(overlap_vectors(a, b, True, 14)),
                "removed_by_bound": len(raw) - len(kept),
                "max_outer_overlap": max(map(sum, kept))}
    rng = random.Random(58001514)
    tested = 0
    for a in support_shapes():
        for b in support_shapes():
            allowed = set(overlap_vectors(a, b, exclude_outer13, max_outer))
            for _ in range(20):
                sa, sb = [], []
                for na, nb in zip(a, b):
                    pool = list(range(14)); rng.shuffle(pool); sa.append(set(pool[:na]))
                    pool = list(range(14)); rng.shuffle(pool); sb.append(set(pool[:nb]))
                q = tuple(len(x & y) for x, y in zip(sa, sb))
                declared = sum(q) <= max_outer and not (exclude_outer13 and sum(q) == 13)
                assert (q in allowed) == declared
                tested += 1
    return {
        "schema": "pb58-second-level-pair-split-v1",
        "sources_sha256": source_receipts(),
        "automorphism_orders": aut_sizes,
        "root_orbit_representatives_zero_based": reps,
        "parent_case_count": len(pcs),
        "outer13_excluded": exclude_outer13,
        "outer_overlap_upper_bound": max_outer,
        "overlap_counts_by_margins": by_shape,
        "full_child_parameter_count": 180,
        "full_branches_per_parent_min_max": [min(full_counts), max(full_counts)],
        "full_branches_over_144_parents": sum(full_counts),
        "physical_branches_per_parent_min_max": [min(physical_counts), max(physical_counts)],
        "physical_branches_over_144_parents": sum(physical_counts),
        "normalized_parameter_count": norm["normal_form_keys"],
        "normalized_transfer_multiplicities": norm["multiplicities"],
        "normalized_branches_per_parent_min_max": [min(normalized_counts), max(normalized_counts)],
        "normalized_branches_over_144_parents": sum(normalized_counts),
        "random_support_coverage_controls": tested,
        "notes": [
            "Finite branch counts only; no CNF except an explicitly requested one is built.",
            "Full default branches are disjoint on attached auxiliary assignments; physical branches are disjoint on physical supports.",
            "The 12-normal-form/1900-branch variant is a satisfiability cover through fresh auxiliary re-extension, not a disjoint partition of old assignments.",
            "No SAT/UNSAT/UNKNOWN claim is made. max_outer=11 is the kernel-checked nonred-edge codegree<=12 consequence; larger values are arithmetic controls only."]}


def load_attached():
    sys.path.insert(0, str(ATTACH))
    import pb58c
    import pb58w
    return pb58c, pb58w


def _cnf_chunks(top, clauses):
    yield f"p cnf {top} {len(clauses)}\n".encode()
    for cl in clauses: yield (" ".join(map(str, cl)) + " 0\n").encode()


def cnf_sha256(f, stop=None, top=None):
    clauses = f.cl if stop is None else f.cl[:stop]
    top = f.top if top is None else top
    h = hashlib.sha256()
    for chunk in _cnf_chunks(top, clauses): h.update(chunk)
    return h.hexdigest()


def add_overlap_pins(f, centre, support, q):
    """Exact intersection cardinalities; returns the raw red literals by cell."""
    intersection_literals = []
    for cell, wanted in enumerate(q):
        lits = [f.e(centre, w, 0) for w in support[cell]]
        intersection_literals.append(lits)
        f.card(lits, lo=wanted, hi=wanted)
    return intersection_literals


def build_physical_one(rootkind, parent, b, q, exclude_outer13=True, max_outer=11, nwit=2, output=None):
    """Build a support-only branch without reading or pinning witness auxiliaries."""
    a = margins(*parent)
    b = tuple(b)
    if b not in support_shapes() or q not in overlap_vectors(a, b, exclude_outer13, max_outer):
        raise ValueError(f"illegal physical branch margins={b} overlap={q}")
    pb58c, _ = load_attached()
    f = pb58c.build(rootkind, parent, nwit)
    base_ncl, base_top, base_sha = len(f.cl), f.top, cnf_sha256(f)
    _, support = layout(*parent)
    margin_literals = []
    for cell, wanted in enumerate(b):
        lits = [f.e(2, w, 0) for w in CELLS[cell]]
        margin_literals.append(lits)
        f.card(lits, lo=wanted, hi=wanted)
    intersection_literals = add_overlap_pins(f, 2, support, q)
    receipt = {
        "schema": "pb58-one-second-level-physical-cnf-v1",
        "sources_sha256": source_receipts(), "rootkind": rootkind,
        "parent_zero_based": parent, "nwit": nwit, "child_margins": b,
        "parent_margins": a, "outer_overlap_zero_based_cells": q,
        "outer_overlap_total": sum(q), "total_red_codegree_including_host0": 1 + sum(q),
        "outer_overlap_upper_bound": max_outer,
        "codegree12_bound_source": "PairOverlap.lean:nonred_edge_red_codegree_le_twelve_attached",
        "base_vars": base_top, "base_clauses": base_ncl, "base_cnf_sha256": base_sha,
        "margin_literals": margin_literals, "intersection_literals": intersection_literals,
        "added_clauses": len(f.cl) - base_ncl, "final_vars": f.top, "final_clauses": len(f.cl),
        "final_cnf_sha256": cnf_sha256(f),
        "prefixcheck_sha256_before_added_clauses": cnf_sha256(f, base_ncl, base_top),
        "solver_called": False,
        "status": "BUILT_NOT_SOLVED" if max_outer <= 11 else "IMPOSSIBLE_ARITHMETIC_CONTROL_NOT_A_LIVE_BRANCH"}
    assert receipt["prefixcheck_sha256_before_added_clauses"] == base_sha
    if output is not None:
        with output.open("wb") as out:
            for chunk in _cnf_chunks(f.top, f.cl): out.write(chunk)
        assert hashlib.sha256(output.read_bytes()).hexdigest() == receipt["final_cnf_sha256"]
        receipt["output"] = str(output)
    return receipt


def build_one(rootkind, parent, child, q, exclude_outer13=True, max_outer=11, nwit=2, output=None):
    """Build one exact intended CNF, expose child aux coordinates, and hash it."""
    if nwit < 2: raise ValueError("centre 2 is present only when nwit >= 2")
    k, pi, root = child
    a, b = margins(*parent), margins(*child)
    if q not in overlap_vectors(a, b, exclude_outer13, max_outer):
        raise ValueError(f"illegal overlap {q} for margins {a}, {b}")
    pb58c, pb58w = load_attached()
    records, original = [], pb58w.F.witness
    def recording(self, va, cands, red=0, others=(1, 2, 3)):
        before = self.top
        sel = original(self, va, cands, red=red, others=others)
        base_y = before + 12 + 105 * 3
        y = {(v, i): base_y + 1 + vi * 15 + i
             for vi, v in enumerate(cands) for i in range(15)}
        assert self.top == base_y + len(cands) * 15
        records.append({"a": va, "cands": list(cands), "before": before, "sel": sel, "y": y})
        return sel
    pb58w.F.witness = recording
    try: f = pb58c.build(rootkind, parent, nwit)
    finally: pb58w.F.witness = original
    rec = next(x for x in records if x["a"] == 2)
    base_ncl, base_top = len(f.cl), f.top
    base_sha = cnf_sha256(f)
    _, support = layout(*parent)
    unit_ids = [rec["sel"][k, pi], rec["y"][0, root]]
    f.cl.append([unit_ids[0]]); f.cl.append([unit_ids[1]])
    intersection_literals = add_overlap_pins(f, 2, support, q)
    added_ncl = len(f.cl) - base_ncl
    receipt = {
        "schema": "pb58-one-second-level-cnf-v1",
        "sources_sha256": source_receipts(), "rootkind": rootkind,
        "parent_zero_based": parent, "nwit": nwit, "child_zero_based": child,
        "child_margins": b, "parent_margins": a, "outer_overlap_zero_based_cells": q,
        "outer_overlap_total": sum(q), "total_red_codegree_including_host0": 1 + sum(q),
        "outer_overlap_upper_bound": max_outer,
        "codegree12_bound_source": "PairOverlap.lean:nonred_edge_red_codegree_le_twelve_attached",
        "base_vars": base_top, "base_clauses": base_ncl, "base_cnf_sha256": base_sha,
        "selector_unit": unit_ids[0], "host0_position_unit": unit_ids[1],
        "intersection_literals": intersection_literals, "added_clauses": added_ncl,
        "final_vars": f.top, "final_clauses": len(f.cl), "final_cnf_sha256": cnf_sha256(f),
        "prefixcheck_sha256_before_added_clauses": cnf_sha256(f, base_ncl, base_top),
        "solver_called": False,
        "status": "BUILT_NOT_SOLVED" if max_outer <= 11 else "IMPOSSIBLE_ARITHMETIC_CONTROL_NOT_A_LIVE_BRANCH"}
    assert receipt["prefixcheck_sha256_before_added_clauses"] == base_sha
    if output is not None:
        with output.open("wb") as out:
            for chunk in _cnf_chunks(f.top, f.cl): out.write(chunk)
        assert hashlib.sha256(output.read_bytes()).hexdigest() == receipt["final_cnf_sha256"]
        receipt["output"] = str(output)
    return receipt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-outer", type=int, choices=range(15), default=11)
    ap.add_argument("--out", type=Path, default=Path("split_stats.json"))
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--physical", action="store_true",
                    help="build only physical margin/intersection pins, no selector/position units")
    ap.add_argument("--rootkind", choices=list("UT"), default="U")
    ap.add_argument("--parent", default="U,0,0")
    ap.add_argument("--child", default="U,0,0")
    ap.add_argument("--child-margins", default="4,5,5")
    ap.add_argument("--overlap", default="4,4,3")
    ap.add_argument("--nwit", type=int, default=2)
    ap.add_argument("--cnf", type=Path)
    args = ap.parse_args()
    exclude = args.max_outer < 14
    if args.build:
        p = args.parent.split(","); c = args.child.split(",")
        parent, child = (p[0], *map(int, p[1:])), (c[0], *map(int, c[1:]))
        q = tuple(map(int, args.overlap.split(",")))
        if args.physical:
            b = tuple(map(int, args.child_margins.split(",")))
            receipt = build_physical_one(args.rootkind, parent, b, q, exclude,
                                         args.max_outer, args.nwit, args.cnf)
        else:
            receipt = build_one(args.rootkind, parent, child, q, exclude, args.max_outer, args.nwit, args.cnf)
        text = json.dumps(receipt, indent=2, sort_keys=True) + "\n"
    else:
        text = json.dumps(stats(exclude, args.max_outer), indent=2, sort_keys=True) + "\n"
    args.out.write_text(text)
    print(text, end="")


if __name__ == "__main__": main()
