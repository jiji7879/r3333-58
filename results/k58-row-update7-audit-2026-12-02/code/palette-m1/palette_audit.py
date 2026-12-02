#!/usr/bin/env python3
"""Clause-complete physical palette audit for K58 near case 199.62.

Only the frozen CNF and independently reconstructed parent/counter/cube data are
used. Tiny SAT calls concern one four-colour edge, never the near instance.
Outputs: palette_receipt.json and palette_residuals.jsonl.gz.
"""
from __future__ import annotations
import argparse
import gzip
import hashlib
import importlib.metadata
import itertools
import json
from collections import Counter
import os
from pathlib import Path
from pysat.card import CardEnc
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("K58_PALETTE_ROOT", HERE.parents[2])).resolve()
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
REPRESENTATIVE = REPO / ".ultramath/smx5jyx8o/m6/near199_62_fixed00_U.cnf"
ROW_SHA = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
NEAR_SHA = "648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e"
REP_SHA = "cdbf4f28f95a3a374d513aeff46d11f94c3d40c1cea0148170f8884ab023f93f"
N = 58
EDGES = list(itertools.combinations(range(N), 2))
EDGE_INDEX = {e: i for i, e in enumerate(EDGES)}
P = 4 * len(EDGES)
A = list(range(1, 16)); B = list(range(16, 30))
C = list(range(30, 44)); D = list(range(44, 58))
OUTSIDE_B = A + C + D
PARENT_A = (1, 3, 6, 7, 12)
PARENT_C = (32, 34, 35, 36, 37)
PARENT_D = (44, 45, 47, 48, 49)
CUBE_A = (1, 3, 6, 7, 12)
CUBE_C = (32, 35, 36, 37)
CUBE_D = (44, 45, 46, 47, 48)
PALETTE = (0, 2, 3)  # internal names; human non-root colours 2,3,4
HUMAN = {0: 2, 2: 3, 3: 4, 1: 1}


def var(u: int, v: int, colour: int) -> int:
    return 4 * EDGE_INDEX[tuple(sorted((u, v)))] + 1 + colour


def decode_edge_var(q: int) -> tuple[int, int, int]:
    assert 1 <= q <= P
    z = q - 1
    u, v = EDGES[z // 4]
    return u, v, z % 4


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canon(clause) -> tuple[int, ...]:
    return tuple(sorted(clause))


def read_row():
    raw = ROW.read_bytes()
    assert sha(raw) == ROW_SHA
    lines = raw.decode("ascii").splitlines()
    assert lines[0] == "p cnf 17847 169339"
    assert all(line and line.split()[-1] == "0" for line in lines[1:])
    clauses = [tuple(map(int, line.split()[:-1])) for line in lines[1:]]
    assert len(clauses) == 169339
    return raw, clauses


def sender_guard(v: int) -> int:
    assert 17 <= v <= 29
    return 11598 + 478 * (v - 17)


def sinz_at_most(xs, k: int, top: int):
    xs = list(xs)
    if k >= len(xs):
        return [], top
    s = [[top + i * k + j + 1 for j in range(k)] for i in range(len(xs) - 1)]
    top += (len(xs) - 1) * k
    out = [[-xs[0], s[0][0]]] + [[-s[0][j]] for j in range(1, k)]
    for i in range(1, len(xs) - 1):
        out += [[-xs[i], s[i][0]], [-s[i - 1][0], s[i][0]]]
        for j in range(1, k):
            out += [[-xs[i], -s[i - 1][j - 1], s[i][j]],
                    [-s[i - 1][j], s[i][j]]]
        out.append([-xs[i], -s[i - 1][k - 1]])
    out.append([-xs[-1], -s[-1][k - 1]])
    return [tuple(c) for c in out], top


def palette_permutations(include_identity=False):
    for images in itertools.permutations(PALETTE):
        if include_identity or images != PALETTE:
            yield {1: 1, **dict(zip(PALETTE, images))}


def cycle_name(p, values) -> str:
    seen, cycles = set(), []
    for x in values:
        if x in seen or p[x] == x:
            continue
        cyc, y = [], x
        while y not in seen:
            seen.add(y); cyc.append(y); y = p[y]
        cycles.append("(" + " ".join(map(str, cyc)) + ")")
    return " ".join(cycles) if cycles else "id"


def perm_name(p) -> str:
    return cycle_name(p, PALETTE)


def human_perm_name(p) -> str:
    q = {HUMAN[k]: HUMAN[v] for k, v in p.items()}
    return cycle_name(q, (2, 3, 4))


def map_lit(lit: int, p) -> int:
    sign = -1 if lit < 0 else 1
    q = abs(lit)
    if q > P:
        return lit
    u, v, c = decode_edge_var(q)
    return sign * var(u, v, p[c])


def map_clause(clause, p):
    return tuple(map_lit(l, p) for l in clause)


def parent_units():
    out = [sender_guard(v) for v in range(17, 21)]
    z = set(PARENT_A + PARENT_C + PARENT_D)
    for cls in (A, C, D):
        out += [var(17, y, 1) if y in z else -var(17, y, 1) for y in cls]
    assert len(out) == 47
    return out


def cube_units():
    chosen = set(CUBE_A + CUBE_C + CUBE_D)
    out = []
    for cls in (A, C, D):
        out += [var(18, y, 1) if y in chosen else -var(18, y, 1) for y in cls]
    assert len(out) == 43
    return out


def build_near(row_raw, row):
    z = tuple(sorted(set(PARENT_A + PARENT_C + PARENT_D)))
    counter, top = sinz_at_most([var(18, y, 1) for y in z], 13, 17847)
    assert top == 18029 and len(counter) == 365
    parents = [(u,) for u in parent_units()]
    cube = [(u,) for u in cube_units()]
    base = row + parents + list(counter) + cube
    assert len(base) == 169794
    body = "".join(line + "\n" for line in row_raw.decode("ascii").splitlines()[1:])
    text = f"p cnf {top} {len(base)}\n" + body
    text += "".join(f"{u} 0\n" for u in parent_units())
    text += "".join(" ".join(map(str, c)) + " 0\n" for c in counter)
    text += "".join(f"{u} 0\n" for u in cube_units())
    raw = text.encode("ascii")
    assert sha(raw) == NEAR_SHA
    return base, counter, raw


def audit_edge_parsing_and_units(row):
    for u, v in EDGES:
        for c in range(4):
            q = var(u, v, c)
            assert decode_edge_var(q) == (u, v, c)
    physical = row[:135308]
    assert all(abs(l) <= P for c in physical for l in c)
    existence = [[var(u, v, c) for c in range(4)] for u, v in EDGES]
    pairwise = [[-var(u, v, c), -var(u, v, d)]
                for u, v in EDGES for c in range(4) for d in range(c + 1, 4)]
    triangles = [[-var(u, v, c), -var(u, w, c), -var(v, w, c)]
                 for u, v, w in itertools.combinations(range(N), 3) for c in range(4)]
    assert (len(existence), len(pairwise), len(triangles)) == (1653, 9918, 123424)
    # Existence and pairwise clauses are interleaved seven at a time per edge.
    existence_ids = [i for i in range(11571) if len(row[i]) == 4]
    pairwise_ids = [i for i in range(11571) if len(row[i]) == 2]
    triangle_ids = list(range(11571, 134995))
    assert len(existence_ids) == 1653 and len(pairwise_ids) == 9918
    for expected, ids in zip((existence, pairwise, triangles),
                             (existence_ids, pairwise_ids, triangle_ids)):
        got = [canon(row[i]) for i in ids]
        assert Counter(got) == Counter(map(canon, expected))
        assert len(set(got)) == len(ids)
    units = row[134995:135308]
    assert all(len(c) == 1 for c in units) and len(units) == 313
    positive = {c[0] for c in units if c[0] > 0}
    negative = {-c[0] for c in units if c[0] < 0}
    assert (len(positive), len(negative)) == (272, 41)
    assert len({(q - 1) // 4 for q in positive}) == 272
    root = {}
    for v in range(1, 58):
        hits = [c for c in range(4) if var(0, v, c) in positive]
        assert len(hits) == 1
        root[v] = hits[0]
    assert Counter(root.values()) == {0: 15, 1: 14, 2: 14, 3: 14}
    return {
        "host_literal_index": "var(u,v,c)=4*index(sorted(u,v))+1+c; index is zero-based in lexicographic combinations(range(58),2)",
        "host_edges": len(EDGES), "host_variables": P,
        "existence_clauses": len(existence), "pairwise_exclusion_clauses": len(pairwise),
        "triangle_clauses": len(triangles), "unit_clauses": len(units),
        "positive_units": len(positive), "negative_units": len(negative),
        "unit_colour_counts": {str(c): sum((abs(c0[0]) - 1) % 4 == c for c0 in units) for c in range(4)},
        "root_colour_counts": {str(c): sum(x == c for x in root.values()) for c in range(4)},
        "root_units": {str(v): var(0, v, c) for v, c in root.items()},
    }, positive, negative, root


def regenerate_auxiliaries(row, positive, negative):
    known = {(q - 1) // 4 for q in positive}
    class0 = []
    guard, start = 6613, 135308
    for x in A:
        candidates, needed = [], 14
        for y in A + B + C + D:
            if y in A:
                continue
            lit = var(x, y, 0)
            if lit in positive:
                needed -= 1
            elif lit not in negative and (lit - 1) // 4 not in known:
                candidates.append(lit)
        enc = CardEnc.atleast(candidates, bound=needed, top_id=guard)
        expected = [tuple([-guard] + c) for c in enc.clauses]
        assert row[start:start + len(expected)] == expected
        class0.append({"vertex": x, "guard": guard, "first_clause": start,
            "last_clause": start + len(expected) - 1,
            "candidate_count": len(candidates), "bound": needed,
            "candidate_literals": candidates,
            "aux_first": guard + 1, "aux_last": enc.nv, "clauses": len(expected)})
        start += len(expected); guard = enc.nv + 1
    assert (start, guard) == (145053, 11598)
    assert sum(r["clauses"] for r in class0) == 9745

    # Decode the pinned class-0 template from positive physical units.
    template = {}
    for u, v in itertools.combinations(A, 2):
        hits = [c for c in range(4) if var(u, v, c) in positive]
        assert len(hits) == 1
        template[u, v] = hits[0]
    assert Counter(template.values()) == {1: 35, 2: 35, 3: 35}
    allowed = []
    for order in (4, 5):
        for pts in itertools.combinations(A, order):
            def colour(u, v):
                return template[tuple(sorted((u, v)))]
            if any(colour(u, v) == 1 for u, v in itertools.combinations(pts, 2)):
                continue
            degrees = sorted(sum(colour(u, v) == 2 for v in pts if v != u) for u in pts)
            if order == 5 and degrees == [2, 2, 2, 2, 2]: allowed.append(pts)
            if order == 4 and degrees == [1, 1, 2, 2]: allowed.append(pts)
    assert len(allowed) == 71 and Counter(map(len, allowed)) == {4: 60, 5: 11}

    senders, decoded_reference = [], None
    for v in range(17, 30):
        g = sender_guard(v); start = 145053 + 1863 * (v - 17)
        candidates = [var(v, y, 1) for y in OUTSIDE_B]
        enc = CardEnc.atleast(candidates, bound=14, top_id=g)
        assert enc.nv == g + 406 and len(enc.clauses) == 797
        assert row[start:start + 797] == [tuple([-g] + c) for c in enc.clauses]
        support = row[start + 797:start + 1863]
        assert len(support) == 1066
        selectors = list(range(g + 407, g + 478))
        decoded = []
        for k, s in enumerate(selectors):
            block = support[15 * k:15 * (k + 1)]
            assert len(block) == 15
            signs = []
            for j, y in enumerate(A):
                clause = block[j]
                assert len(clause) == 2 and clause[0] == -s
                assert abs(clause[1]) == var(v, y, 1)
                signs.append(clause[1] > 0)
            decoded.append(tuple(y for y, take in zip(A, signs) if take))
        assert support[-1] == tuple([-g] + selectors)
        assert len(set(decoded)) == 71 and set(decoded) == set(allowed)
        if decoded_reference is None: decoded_reference = decoded
        assert decoded == decoded_reference
        senders.append({"vertex": v, "guard": g, "first_clause": start,
            "threshold_clauses": [start, start + 796],
            "support_clauses": [start + 797, start + 1862],
            "counter_aux": [g + 1, g + 406], "selector_aux": [g + 407, g + 477],
            "support_binary_clauses": 1065, "support_disjunction_literals": 72,
            "decoded_supports_sha256": sha(json.dumps(decoded, separators=(",", ":")).encode())})
    global_enc = CardEnc.atleast([sender_guard(v) for v in range(17, 30)], bound=4, top_id=17811)
    assert global_enc.nv == 17847 and len(global_enc.clauses) == 67
    assert row[169272:169339] == [tuple(c) for c in global_enc.clauses]
    private_vars = sorted({abs(l) for c in row[135308:] for l in c if abs(l) > P})
    assert private_vars == list(range(P + 1, 17848))
    return {"class0_counters": class0, "senders": senders,
        "class0_support_template": {
            "description": "Decoded selector supports are exactly the colour-1-free 4/5-subsets whose colour-2 induced degrees are [1,1,2,2] (P4) or [2,2,2,2,2] (C5).",
            "internal_positive_pin_colour_counts": {str(c): sum(x == c for x in template.values()) for c in range(4)},
            "allowed_supports": allowed},
        "global_counter": {"first_clause": 169272, "clauses": 67, "bound": 4, "aux": [17812, 17847]},
        "all_private_variables_accounted": [P + 1, 17847],
        "accounting": "135308 + 9745 + 13*(797+1066) + 67 = 169339"}


def region_entries(base, layout):
    regions = [("row.existence", [i for i in range(11571) if len(base[i]) == 4]),
        ("row.pairwise", [i for i in range(11571) if len(base[i]) == 2]),
        ("row.triangles", list(range(11571, 134995))),
        ("row.units", list(range(134995, 135308))),
        ("row.class0_counters", list(range(135308, 145053))),
        ("row.global_counter", list(range(169272, 169339))),
        ("parent.units", list(range(169339, 169386))),
        ("near.sinz_counter", list(range(169386, 169751))),
        ("near.cube_units", list(range(169751, 169794)))]
    thresholds, supports = [], []
    for s in layout["senders"]:
        lo = s["first_clause"]
        thresholds.extend(range(lo, lo + 797)); supports.extend(range(lo + 797, lo + 1863))
    regions.insert(5, ("row.sender_thresholds", thresholds))
    regions.insert(6, ("row.sender_support_selectors", supports))
    assert sorted(i for _, ids in regions for i in ids) == list(range(169794))
    return [(name, [(i, base[i]) for i in ids]) for name, ids in regions]


def audit_region(name, entries, p):
    target = {canon(c) for _, c in entries}
    residual, fixed_point = [], 0
    for i, c in entries:
        image = map_clause(c, p)
        fixed_point += image == c
        if canon(image) not in target:
            residual.append({"source_index": i, "region": name, "source": list(c)})
    return {"clauses": len(entries), "fixed_point_clauses": fixed_point,
            "same_region_residual": len(residual),
            "ordered_list_fixed": fixed_point == len(entries)}, residual


def tiny_controls(base, p, witness):
    u, mapped = witness["unit"], witness["mapped_unit"]
    q = u - 1; xs = [q - q % 4 + i + 1 for i in range(4)]
    one = [xs] + [[-xs[i], -xs[j]] for i in range(4) for j in range(i + 1, 4)]
    physical = {canon(c) for c in base[:11571]}
    assert all(canon(c) in physical for c in one)
    checks = []
    for name, extras, expected in [
        ("positive_original_pin_only", [[u]], True),
        ("negative_both_original_and_permuted_pins", [[u], [mapped]], u == mapped),
        ("negative_permuted_pin_alone_still_satisfiable", [[mapped]], True)]:
        with Solver(bootstrap_with=one + extras) as solver:
            got = bool(solver.solve())
        assert got == expected, (name, got, expected)
        checks.append({"case": name, "clauses": len(one) + len(extras),
                       "satisfiable": got, "expected": expected})
    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=HERE)
    args = ap.parse_args()
    outdir = args.out_dir.resolve()
    assert outdir == HERE or HERE in outdir.parents, "writes must stay in this member directory"
    outdir.mkdir(parents=True, exist_ok=True)
    row_raw, row = read_row()
    unit_info, positive, negative, root = audit_edge_parsing_and_units(row)
    base, counter, near_raw = build_near(row_raw, row)
    layout = regenerate_auxiliaries(row, positive, negative)
    regions = region_entries(base, layout)
    row_target = {canon(c) for c in row}; base_target = {canon(c) for c in base}
    pairwise = {canon(c) for c in row[:11571] if len(c) == 2}

    rep_raw = REPRESENTATIVE.read_bytes()
    assert sha(rep_raw) == REP_SHA
    rep_head, rep_tail = rep_raw.split(b"\n", 1)
    near_head, near_tail = near_raw.split(b"\n", 1)
    assert rep_head == b"p cnf 18629 350111" and near_head == b"p cnf 18029 169794"
    assert rep_tail.startswith(near_tail)
    assert rep_tail[len(near_tail):].split(b"\n", 3)[:2] == [f"{var(18, 16, 0)} 0".encode(), f"{var(18, 17, 0)} 0".encode()]

    reports, ledger = [], []
    for p in palette_permutations():
        region_reports, region_residual = [], []
        for name, entries in regions:
            summary, bad = audit_region(name, entries, p)
            region_reports.append({"region": name, **summary})
            for rec in bad:
                rec["permutation"] = perm_name(p)
                rec["image"] = list(map_clause(base[rec["source_index"]], p))
                rec["image_in_whole_row"] = canon(rec["image"]) in row_target
                rec["image_in_whole_near_base"] = canon(rec["image"]) in base_target
            region_residual.extend(bad)
        whole_row_bad = whole_base_bad = 0
        for i, c in enumerate(base):
            image = map_clause(c, p)
            whole_row_bad += i < len(row) and canon(image) not in row_target
            whole_base_bad += canon(image) not in base_target
        ledger.extend(r for r in region_residual if not r["image_in_whole_near_base"])
        candidates = [v for v in range(1, 58) if root[v] != 1 and p[root[v]] != root[v]]
        assert candidates
        v = min(candidates); c = root[v]
        u, mapped = var(0, v, c), var(0, v, p[c])
        assert (u,) in row and (mapped,) not in row and canon([-u, -mapped]) in pairwise
        witness = {"vertex": v, "edge": [0, v], "internal_colour": c,
                   "human_colour": HUMAN[c], "unit": u, "mapped_unit": mapped,
                   "at_most_one_clause": sorted([-u, -mapped])}
        controls = tiny_controls(base, p, witness)
        unit_residual = next(r for r in region_reports if r["region"] == "row.units")
        class0_residual = next(r for r in region_reports if r["region"] == "row.class0_counters")
        reports.append({"permutation": perm_name(p), "human_permutation": human_perm_name(p),
            "images": {str(k): p[k] for k in (0, 1, 2, 3)},
            "whole_row_residual_against_whole_row": whole_row_bad,
            "whole_near_base_residual_against_whole_near_base": whole_base_bad,
            "sum_of_disjoint_same_region_residuals": sum(r["same_region_residual"] for r in region_reports),
            "whole_near_base_residual_ledger_rows": sum(not r["image_in_whole_near_base"] for r in region_residual),
            "root_obstruction": witness,
            "root_obstruction_meaning": "Palette relabelling makes mapped_unit true, while the unchanged target base requires unit; exact-one forbids both. No auxiliary extension can change this.",
            "unit_residual": unit_residual["same_region_residual"],
            "class0_residual_with_fixed_aux": class0_residual["same_region_residual"],
            "regions": region_reports, "tiny_sat_controls": controls})

    identity = {0: 0, 1: 1, 2: 2, 3: 3}
    assert all(map_clause(c, identity) == c for c in base)
    assert len(reports) == 5
    assert all(r["whole_near_base_residual_against_whole_near_base"] > 0 for r in reports)
    for region in ("parent.units", "near.sinz_counter", "near.cube_units", "row.sender_support_selectors"):
        assert all(next(x for x in r["regions"] if x["region"] == region)["ordered_list_fixed"] for r in reports)

    ledger_path = outdir / "palette_residuals.jsonl.gz"
    with ledger_path.open("wb") as raw:
        with gzip.GzipFile(filename="palette_residuals.jsonl", mode="wb", fileobj=raw, mtime=0) as gz:
            for rec in ledger:
                gz.write(json.dumps(rec, sort_keys=True, separators=(",", ":")).encode() + b"\n")
    with gzip.open(ledger_path, "rt") as stream:
        assert sum(1 for _ in stream) == len(ledger)
    summary = {
        "status": "PASS physical audit; all five nonidentity palette actions have an auxiliary-independent root-pin obstruction",
        "row": {"path": str(ROW.relative_to(REPO)), "sha256": ROW_SHA, "variables": 17847, "clauses": 169339},
        "near_base": {"sha256": NEAR_SHA, "variables": 18029, "clauses": 169794, "bytes": len(near_raw)},
        "representative_guard0_U": {"path": str(REPRESENTATIVE.relative_to(REPO)), "sha256": REP_SHA,
            "variables": 18629, "clauses": 350111, "bytes": len(rep_raw),
            "near_prefix_byte_identical": True, "following_orientation_units": [var(18, 16, 0), var(18, 17, 0)]},
        "colour_convention": {"root": "internal 1 / human 1", "nonroot": "internal (0,2,3) / human (2,3,4)"},
        "edge_layout": unit_info, "auxiliary_layout": layout, "permutations": reports,
        "identity_positive_control": "all 169794 clauses fixed pointwise",
        "literal_map_definition": "Map each signed host-edge literal by (u,v,c)->(u,v,sigma(c)); preserve its sign; leave all auxiliary variables fixed. Clause membership uses sorted literals.",
        "residual_ledger": {"path": ledger_path.name, "rows": len(ledger), "sha256": sha(ledger_path.read_bytes()),
            "contents": "Every source near-base clause whose image is absent from the whole near-base canonical clause set, with region, source index, source clause, image, and target-membership flags."},
        "projection_conclusion": "For every nonidentity sigma, B and sigma(B) contain incompatible root pins relative to exact-one; the natural edge relabelling sends no hypothetical B-model into B. Fresh auxiliaries cannot repair a host unit. This does not decide B's SAT/UNSAT status or incidental equisatisfiability of B and sigma(B).",
        "scope": "Physical near-base palette obstruction only. No catalogue/gadget orbit reduction, no branch solve, no near/far closure, no parent closure, no F18 cover, and no Ramsey-bound advancement.",
        "python_sat": importlib.metadata.version("python-sat")}
    receipt = outdir / "palette_receipt.json"
    receipt.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    concise = {"status": summary["status"], "row_sha256": ROW_SHA, "near_sha256": NEAR_SHA,
        "representative_prefix_checked": REP_SHA, "ledger": summary["residual_ledger"],
        "permutations": [{"permutation": r["permutation"],
            "whole_near_base_residual": r["whole_near_base_residual_against_whole_near_base"],
            "unit_residual": r["unit_residual"], "class0_residual": r["class0_residual_with_fixed_aux"],
            "root_unit": r["root_obstruction"]["unit"], "mapped_unit": r["root_obstruction"]["mapped_unit"]}
            for r in reports]}
    print(json.dumps(concise, indent=2))


if __name__ == "__main__":
    main()
