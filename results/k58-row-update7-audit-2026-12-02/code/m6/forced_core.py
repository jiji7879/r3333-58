#!/usr/bin/env python3
"""Constructive forced-catalogue split for parent 1500 / x18 / key 199.62.

No solver is called.  `selftest` checks the frozen CNF semantics, exact base
identity, orientation cover, and embedding gadget.  `emit-one` writes one of the
36 rotated-centre or 24 fixed-centre strengthened formulas; one formula alone is
NOT a cover.  The mathematical union-|U|<=20 premise is checked from the fixed
colour-1 neighbourhoods.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("K58_REPO_ROOT", HERE.parents[2])).resolve()
ATTACH = REPO / ".scratch/k58-row-update-7/K58-row-update-7"
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
EXPECTED_ROW_SHA = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
EXPECTED_NEAR_SHA = "648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e"
EDGES = list(itertools.combinations(range(58), 2))
EI = {e: i for i, e in enumerate(EDGES)}
A = list(range(1, 16)); C = list(range(30, 44)); D = list(range(44, 58))
CLASS1 = list(range(16, 30)); NON1 = (0, 2, 3)
GUARD = {17: 11598, 18: 12076, 19: 12554, 20: 13032}
PARENT = ((1, 3, 6, 7, 12), (32, 34, 35, 36, 37), (44, 45, 47, 48, 49))
CUBE = ((1, 3, 6, 7, 12), (32, 35, 36, 37), (44, 45, 46, 47, 48))
DIFFERENCE_COLORS = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = {21, 22, 28, 31, 37, 38, 44, 47, 88, 91, 104, 107, 140, 143, 188, 191}


def var(a: int, b: int, c: int) -> int:
    return 4 * EI[min(a, b), max(a, b)] + 1 + c


def template(size: int, kind: str) -> tuple[tuple[int, ...], ...]:
    assert size == 15 and kind in ("U", "T")
    def color(u: int, v: int) -> int:
        ans = DIFFERENCE_COLORS[u ^ v]
        if kind == "T" and 16 * min(u, v) + max(u, v) in TRADE:
            return (0, 2, 1)[ans]
        return ans
    return tuple(tuple(color(u, v) for v in range(size)) for u in range(size))


def at_most(xs: list[int], k: int, top: int) -> tuple[list[list[int]], int]:
    """The attachment's Sinz sequential counter, independently tested below."""
    if k >= len(xs):
        return [], top
    s = [[top + i * k + j + 1 for j in range(k)] for i in range(len(xs) - 1)]
    top += (len(xs) - 1) * k
    cl = [[-xs[0], s[0][0]]] + [[-s[0][j]] for j in range(1, k)]
    for i in range(1, len(xs) - 1):
        cl += [[-xs[i], s[i][0]], [-s[i - 1][0], s[i][0]]]
        for j in range(1, k):
            cl += [[-xs[i], -s[i - 1][j - 1], s[i][j]], [-s[i - 1][j], s[i][j]]]
        cl.append([-xs[i], -s[i - 1][k - 1]])
    cl.append([-xs[-1], -s[-1][k - 1]])
    return cl, top


def read_row() -> tuple[str, str, list[list[int]], int]:
    raw = ROW.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_ROW_SHA
    lines = [s for s in raw.decode().split("\n") if s.strip()]
    head = lines[0].split()
    assert head[:2] == ["p", "cnf"] and (int(head[2]), int(head[3])) == (17847, 169339)
    body = "\n".join(lines[1:]) + "\n"
    clauses = [[int(x) for x in s.split()[:-1]] for s in lines[1:]]
    return body, "\n".join(lines[1:]) + "\n", clauses, int(head[2])


def cnf_clause_set(clauses: list[list[int]]) -> set[tuple[int, ...]]:
    # Row clauses are already ordered by literal number, but canonicalization
    # makes this check insensitive to that incidental fact.
    return {tuple(sorted(c, key=lambda x: (abs(x), x < 0))) for c in clauses}


def validate_row(clauses: list[list[int]]) -> dict[str, int]:
    """Check the complete-graph exact-colour and triangle-free semantics."""
    S = cnf_clause_set(clauses)
    def has(c): return tuple(sorted(c, key=lambda x: (abs(x), x < 0))) in S
    for u, v in EDGES:
        assert has([var(u, v, c) for c in range(4)]), ("missing colour", u, v)
        for c in range(4):
            for d in range(c + 1, 4):
                assert has([-var(u, v, c), -var(u, v, d)]), ("two colours", u, v, c, d)
    triangles = 0
    for u, v, w in itertools.combinations(range(58), 3):
        for c in range(4):
            assert has([-var(u, v, c), -var(u, w, c), -var(v, w, c)]), ("triangle", u, v, w, c)
            triangles += 1
    return {"edges": len(EDGES), "triangle_clauses": triangles}


def cube(cls: list[int], chosen: tuple[int, ...], x: int = 18) -> list[int]:
    return [var(x, y, 1) if y in chosen else -var(x, y, 1) for y in cls]


def build_base() -> dict:
    body, _, clauses, oldtop = read_row()
    z17 = set().union(*map(set, PARENT))
    parent_units = list(GUARD.values())
    for cls, chosen in zip((A, C, D), PARENT):
        for y in cls:
            parent_units.append(var(17, y, 1) if y in chosen else -var(17, y, 1))
    counter, top = at_most([var(18, z, 1) for z in sorted(z17)], 13, oldtop)
    assert top == 18029 and len(counter) == 365
    case_units = cube(A, CUBE[0]) + cube(C, CUBE[1]) + cube(D, CUBE[2])
    assert len(parent_units) == 47 and len(case_units) == 43
    base_units = parent_units + case_units
    all_new = [[u] for u in parent_units] + counter + [[u] for u in case_units]
    text = (f"p cnf {top} {len(clauses) + len(all_new)}\n" + body +
            "".join(f"{u} 0\n" for u in parent_units) +
            "".join(" ".join(map(str, c)) + " 0\n" for c in counter) +
            "".join(f"{u} 0\n" for u in case_units))
    digest = hashlib.sha256(text.encode()).hexdigest()
    assert digest == EXPECTED_NEAR_SHA, digest
    row_units = [c[0] for c in clauses if len(c) == 1]
    return {"body": body, "clauses": clauses, "oldtop": oldtop, "top": top,
            "parent_units": parent_units, "counter": counter, "case_units": case_units,
            "base_units": base_units, "text": text, "sha256": digest,
            "all_units": row_units + base_units,
            "base_clause_count": len(clauses) + len(all_new), "z17nonroot": z17}


def orientations() -> list[dict]:
    out = []
    for q in CLASS1[:3]:
        p, r = [x for x in CLASS1[:3] if x != q]
        for d in NON1:
            for e in NON1:
                if d == e:
                    continue
                f = next(x for x in NON1 if x != d and x != e)
                units = [var(q, p, d), var(q, r, e)]
                out.append({"index": len(out), "q": q, "p": p, "r": r,
                            "d": d, "e": e, "f": f, "units": units})
    assert len(out) == 18
    return out


def fixed_centre_orientations() -> list[dict]:
    """Twelve x=18 guards: six rainbow and six equal-colour/large-arm choices."""
    out = []
    q, p, r = 18, 16, 17
    for d in (0, 2, 3):
        for e in (0, 2, 3):
            choices = [f for f in NON1 if f != d and f != e]
            # If d=e, two possible critical colours remain; otherwise f is unique.
            for f in choices:
                out.append({"index": len(out), "q": q, "p": p, "r": r,
                            "d": d, "e": e, "f": f, "units": [var(q, p, d), var(q, r, e)]})
    assert len(out) == 6 + 6 == 12
    return out


def fixed_neighbourhoods(base: dict) -> dict[int, frozenset[int]]:
    """Read exact external Z sets and use the pinned root/class-1 triangles.

    Inside class 1, colour 1 is excluded by each triangle with vertex 0; on
    the other 44 vertices the direct units below must decide every sign.
    """
    units = set(base["all_units"])
    for v in CLASS1:
        assert var(0, v, 1) in units, ("unfixed root/class-1 colour", v)
    result = {}
    for q, chosen in ((16, ({0},) + PARENT), (17, ({0},) + PARENT), (18, ({0},) + CUBE)):
        # 16 is fully pinned by row; for 17/18 the parent/cube fixes outsiders.
        z = set()
        for v in [0] + A + C + D:
            if v == q:
                continue
            if q == 16:
                pos, neg = var(q, v, 1) in units, -var(q, v, 1) in units
                assert pos != neg, ("external colour 1 not fixed", q, v, pos, neg)
                if pos:
                    z.add(v)
            else:
                expected = (v == 0) or (v in set().union(*map(set, chosen[1:])))
                assert (var(q, v, 1) in units) == expected, ("positive Z mismatch", q, v)
                assert (-var(q, v, 1) in units) != expected, ("negative Z mismatch", q, v)
                if expected:
                    z.add(v)
        for v in CLASS1:
            if v != q:
                assert v not in z
        result[q] = frozenset(z)
    assert result[16] == frozenset({0, 1, 3, 6, 7, 12, 30, 31, 32, 33, 34,
                                      44, 45, 46, 47, 48})
    assert result[17] == frozenset({0} | set().union(*map(set, PARENT)))
    assert result[18] == frozenset({0} | set().union(*map(set, CUBE)))
    union = result[16] | result[17] | result[18]
    assert [len(result[q]) for q in (16, 17, 18)] == [16, 16, 15]
    assert len(union) == 20 and result[18] <= result[16] | result[17]
    return result


def eligible_hosts(base: dict, o: dict, row_semantics_checked: bool = True) -> list[int]:
    assert row_semantics_checked, "other-colour unit elimination uses exact-one-edge-colour"
    units = set(base["all_units"] + o["units"])
    q, f = o["q"], o["f"]
    positive = {}
    for lit in units:
        if lit <= 0 or lit > 4 * len(EDGES):
            continue
        u, v = EDGES[(lit - 1) // 4]
        colour = (lit - 1) % 4
        positive.setdefault((u, v), set()).add(colour)
    assert all(len(cs) == 1 for cs in positive.values())
    hosts = []
    for v in range(58):
        if v == q or -var(q, v, f) in units:
            continue
        fixed = positive.get((min(q, v), max(q, v)), set())
        if fixed and f not in fixed:
            continue
        hosts.append(v)
    return hosts


def embedding_gadget(mat: tuple[tuple[int, ...], ...], hosts: list[int],
                     edge_lit, arm_lit, forbidden: int, first_var: int):
    """Exact one-hot injective colour-preserving template embedding.

    edge_lit(u,v,c) uses host colours 0..3.  Local colour k is mapped to the
    k-th host colour different from `forbidden`, i.e. Fin.succAbove semantics.
    """
    n = len(mat)
    palette = [c for c in range(4) if c != forbidden]
    M = {(i, v): first_var + k for k, (i, v) in enumerate(
        (pair for i in range(n) for pair in [(i, v) for v in hosts]))}
    # The enumerate order above is intentionally explicit and checked unique.
    assert len(M) == n * len(hosts) and len(set(M.values())) == len(M)
    clauses = []
    for i in range(n):
        clauses.append([M[i, v] for v in hosts])
        for u, v in itertools.combinations(hosts, 2):
            clauses.append([-M[i, u], -M[i, v]])
    for v in hosts:
        for i, j in itertools.combinations(range(n), 2):
            clauses.append([-M[i, v], -M[j, v]])
    for i in range(n):
        for v in hosts:
            clauses.append([-M[i, v], arm_lit(v)])
    for i, j in itertools.combinations(range(n), 2):
        colour = palette[mat[i][j]]
        for u, v in itertools.combinations(hosts, 2):
            # Both host orders are necessary: no order-preserving map is assumed.
            clauses.append([-M[i, u], -M[j, v], edge_lit(u, v, colour)])
            clauses.append([-M[i, v], -M[j, u], edge_lit(u, v, colour)])
    return M, clauses


def gadget_counts(n: int, m: int) -> dict[str, int]:
    return {"map_variables": n * m, "at_least_one": n,
            "local_at_most_one": n * (m * (m - 1) // 2),
            "injective": m * (n * (n - 1) // 2), "arm_membership": n * m,
            "internal_colour": 2 * (n * (n - 1) // 2) * (m * (m - 1) // 2)}


def strengthened(base: dict, o: dict, kind: str, with_text: bool = False) -> dict:
    hosts = eligible_hosts(base, o)
    M, gadget = embedding_gadget(template(15, kind), hosts,
                                 lambda u, v, c: var(u, v, c),
                                 lambda v: var(o["q"], v, o["f"]),
                                 o["f"], base["top"] + 1)
    counts = gadget_counts(15, len(hosts))
    assert len(gadget) == sum(v for k, v in counts.items() if k != "map_variables")
    top = base["top"] + len(M)
    assert min(M.values()) == 18030 and max(M.values()) == top
    for c in o["units"]:
        assert abs(c) <= base["oldtop"]
    rec = {"orientation": {k: v for k, v in o.items() if k != "units"},
           "kind": kind, "hosts": len(hosts), "host_vertices": hosts,
           "map_first": min(M.values()), "map_last": top, "top": top,
           "counts": counts, "added_orientation_units": 2,
           "added_gadget_clauses": len(gadget),
           "total_clauses": base["base_clause_count"] + 2 + len(gadget)}
    if with_text:
        text = (f"p cnf {top} {rec['total_clauses']}\n" + base["text"].split("\n", 1)[1] +
                "".join(f"{u} 0\n" for u in o["units"]) +
                "".join(" ".join(map(str, c)) + " 0\n" for c in gadget))
        rec["text"] = text
        rec["sha256"] = hashlib.sha256(text.encode()).hexdigest()
    return rec


def eval_clause(clause, values) -> bool:
    return any(values.get(abs(l), False) == (l > 0) for l in clause)


def test_toy_gadget() -> dict:
    """All 3-colourings of K4 against a fixed 3-vertex local pattern."""
    mat = ((0, 0, 1), (0, 0, 2), (1, 2, 0))
    hosts = list(range(4))
    edge_pairs = list(itertools.combinations(hosts, 2))
    def edge(u, v, c): return 1000 + 10 * edge_pairs.index((u, v)) + c
    M, clauses = embedding_gadget(mat, hosts, edge, lambda v: 500 + v, 3, 1)
    injections = list(itertools.permutations(hosts, len(mat)))
    tested = 0
    for colours in itertools.product(range(3), repeat=len(edge_pairs)):
        actual = dict(zip(edge_pairs, colours))
        expected = any(all(actual[min(image[a], image[b]), max(image[a], image[b])] == mat[a][b]
                           for a, b in itertools.combinations(range(3), 2))
                       for image in injections)
        found = False
        for image in injections:
            values = {500 + v: True for v in hosts}
            for (u, v), c in actual.items():
                values[edge(u, v, c)] = True
            for i, v in enumerate(image):
                values[M[i, v]] = True
            if all(eval_clause(c, values) for c in clauses):
                found = True
                break
        assert found == expected, (colours, found, expected)
        tested += 1
    return {"host_vertices": 4, "host_colourings": tested, "injections_per_colouring": len(injections),
            "result": "exact equivalence to direct embedding definition"}


def test_actual_template() -> dict:
    out = []
    for kind in ("U", "T"):
        mat = template(15, kind)
        for i, j, k in itertools.combinations(range(15), 3):
            assert len({mat[i][j], mat[i][k], mat[j][k]}) > 1, ("mono triangle", kind, i, j, k)
        hosts = list(range(15))
        M, clauses = embedding_gadget(mat, hosts, lambda u, v, c: var(u, v, c),
                                      lambda v: 20000 + v, 3, 18030)
        values = {20000 + v: True for v in hosts}
        for u, v in itertools.combinations(hosts, 2):
            values[var(u, v, mat[u][v])] = True
        for i, v in enumerate(hosts):
            values[M[i, v]] = True
        assert all(eval_clause(c, values) for c in clauses)
        # Same map with one wrong internal edge must fail a colour clause.
        bad = dict(values)
        good_colour = mat[0][1]
        bad_colour = next(c for c in (0, 2) if c != good_colour)
        bad[var(0, 1, good_colour)] = False
        bad[var(0, 1, bad_colour)] = True
        assert not all(eval_clause(c, bad) for c in clauses)
        out.append({"kind": kind, "triangle_free_checked": True,
                    "identity_embedding_accepted": True, "wrong_edge_rejected_for_identity": True,
                    "clauses": len(clauses)})
    return {"templates": out}


def test_counters() -> int:
    tested = 0
    for n, k in ((3, 1), (4, 2), (5, 3), (6, 3), (7, 1), (5, 4)):
        cl, top = at_most(list(range(1, n + 1)), k, n)
        aux = list(range(n + 1, top + 1))
        if len(aux) > 18:
            continue
        for bits in itertools.product((0, 1), repeat=n):
            okay = False
            for mask in range(1 << len(aux)):
                values = {i + 1: bool(bits[i]) for i in range(n)}
                values.update({v: bool(mask >> j & 1) for j, v in enumerate(aux)})
                if all(eval_clause(c, values) for c in cl):
                    okay = True
                    break
            assert okay == (sum(bits) <= k), (n, k, bits)
            tested += 1
    return tested


def test_orientation_cover() -> dict:
    tested = 0
    minima = 99
    for colours in itertools.product(NON1, repeat=3):
        if len(set(colours)) == 1:  # prohibited monochromatic sender triangle
            continue
        edge = {(16, 17): colours[0], (16, 18): colours[1], (17, 18): colours[2]}
        hits = 0
        for o in orientations():
            actual_d = edge[tuple(sorted((o["q"], o["p"])))]
            actual_e = edge[tuple(sorted((o["q"], o["r"])))]
            if (actual_d, actual_e) == (o["d"], o["e"]):
                hits += 1
        assert hits >= 1, (colours, hits)
        minima = min(minima, hits)
        tested += 1
    assert tested == 24 and minima == 2
    return {"nonmonochrome_triangles": tested, "minimum_orientation_cubes_hit": minima,
            "orientation_cubes": 18, "template_types_per_cube": 2, "strengthened_formulas": 36}


def test_fixed_orientation_cover(z: dict[int, frozenset[int]]) -> dict:
    assert len(z[17] - z[18]) == 2 and len(z[18]) == 15
    hits = {}
    for d in NON1:
        for e in NON1:
            found = [o for o in fixed_centre_orientations() if (o["d"], o["e"]) == (d, e)]
            assert len(found) == (2 if d == e else 1)
            hits[f"{d},{e}"] = [o["f"] for o in found]
    # Lean: in the rainbow case union<=20 forces the unique remaining f.
    # Lean: if d=e, deg(d)<=11+|Z17\\Z18|=13, so one of the two remaining
    # degrees is at least 15; choosing both f values therefore covers either.
    return {"colour_guards": 12, "template_types_per_guard": 2,
            "strengthened_formulas": 24, "same_colour_guards": 6,
            "rainbow_guards": 6, "outside_Z17_minus_Z18": sorted(z[17] - z[18]),
            "guard_choices": hits}


def selftest() -> dict:
    base = build_base()
    semantics = validate_row(base["clauses"])
    z = fixed_neighbourhoods(base)
    union = z[16] | z[17] | z[18]
    records = json.loads((ATTACH / "1500_x18.open.json").read_text())
    W = z[16] | z[17]
    inside = []
    for r in records:
        z18 = {0} | set(r["A"]) | set(r["C"]) | set(r["D"])
        if z18 <= W:
            inside.append(r["key"])
    assert len(records) == 154 and len(inside) == 49 and "199.62" in inside
    result = {"row_sha256": EXPECTED_ROW_SHA, "near_base_sha256": base["sha256"],
              "near_base_variables": base["top"], "near_base_clauses": base["base_clause_count"],
              "row_semantics": semantics,
              "Z16": sorted(z[16]), "Z17": sorted(z[17]), "Z18": sorted(z[18]),
              "union_size": len(union), "union_vertices": sorted(union),
              "records_with_triple_union_at_most_20": inside,
              "counter_assignments": test_counters(),
              "orientation_cover": test_orientation_cover(),
              "fixed_centre_cover": test_fixed_orientation_cover(z),
              "toy_gadget": test_toy_gadget(), "actual_template": test_actual_template()}
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("selftest", "manifest", "emit-one"))
    ap.add_argument("--orientation", type=int, default=0)
    ap.add_argument("--kind", choices=("U", "T"), default="U")
    ap.add_argument("--scheme", choices=("rotated36", "fixed24"), default="rotated36")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    base = build_base()
    if args.command == "selftest":
        result = selftest()
    else:
        validate_row(base["clauses"])
        fixed_neighbourhoods(base)
        chosen_orientations = fixed_centre_orientations() if args.scheme == "fixed24" else orientations()
        expected_count = 24 if args.scheme == "fixed24" else 36
        if args.command == "manifest":
            result = {"scheme": args.scheme,
                      "warning": f"Each of {expected_count} formulas is one conjunctive branch; all {expected_count // 2} orientations x two kinds are required for this forced-core cover.",
                      "near_base_sha256": base["sha256"],
                      "branches": [strengthened(base, o, kind) for o in chosen_orientations for kind in ("U", "T")]}
        else:
            o = chosen_orientations[args.orientation]
            rec = strengthened(base, o, args.kind, with_text=True)
            rec["scheme"] = args.scheme
            if args.out is None:
                args.out = HERE / f"near199_62_{args.scheme}_o{args.orientation:02d}_{args.kind}.cnf"
            args.out.write_text(rec.pop("text"))
            rec["path"] = str(args.out)
            rec["bytes"] = args.out.stat().st_size
            rec["warning"] = "One strengthened branch only; no solver verdict and no cover by itself."
            result = rec
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
