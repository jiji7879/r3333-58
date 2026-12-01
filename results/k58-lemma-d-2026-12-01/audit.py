#!/usr/bin/env python3
"""Independent finite checks supporting lemma-d-audit.md (no proof shortcuts)."""
from itertools import combinations, product
from pathlib import Path
import importlib.util
import json


def check_ramsey_two_colours():
    vertices = range(6)
    edges = list(combinations(vertices, 2))
    edge_id = {edge: i for i, edge in enumerate(edges)}
    triangles = []
    for a, b, c in combinations(vertices, 3):
        triangles.append(tuple(edge_id[tuple(sorted(edge))]
                               for edge in ((a, b), (a, c), (b, c))))
    free = []
    for mask in range(1 << len(edges)):
        monochromatic = False
        for triangle in triangles:
            colours = [(mask >> i) & 1 for i in triangle]
            if colours == [0, 0, 0] or colours == [1, 1, 1]:
                monochromatic = True
                break
        if not monochromatic:
            free.append(mask)
    assert not free, free[:5]
    print(f"R(3,3)<=6 exhaustive check: {1 << len(edges)} colourings, 0 triangle-free")


def check_guard_encoding():
    """All sixteen 'one 15-subset is not contained' clauses <=> overlap<=14."""
    mismatches = []
    for mask in range(1 << 16):
        clauses_hold = all(
            any(((mask >> y) & 1) == 0 for y in range(16) if y != z)
            for z in range(16)
        )
        expected = mask.bit_count() <= 14
        if clauses_hold != expected:
            mismatches.append(mask)
    assert not mismatches, mismatches[:5]
    print("At-most-14 direct 16-clause encoding: 65536 assignments, 0 mismatches")


def check_arithmetic_and_set_examples():
    bounds = {k: 58 - 49 + 5 * k for k in (1, 2, 3)}
    assert bounds == {1: 14, 2: 19, 3: 24}
    assert 58 - 39 == 19
    assert [40 - 39, 41 - 39] == [1, 2]
    print(f"D_k(58) lower bounds: {bounds}; triple=19; K40/K41 triple=1/2")

    R = set(range(16))
    assert len(R) == 16

    # Exact copy plus an overlap-14 partner adding two points.
    exact = set(R)
    partner = (R - {0, 1}) | {16, 17}
    assert len(exact & R) == 16
    assert len(partner) == 16 and len(partner & R) == 14
    outside_exact = exact - R
    outside_partner = partner - R
    assert len(outside_exact | outside_partner) == 2
    assert len(R | exact | partner) == 18
    print("Set example exact + overlap-14: outside-union=2, total union=18")

    # Two different overlap-14 partners adding the same two points.
    p1 = (R - {0, 1}) | {16, 17}
    p2 = (R - {2, 3}) | {16, 17}
    assert p1 != p2
    assert all(len(p) == 16 and len(p & R) == 14 for p in (p1, p2))
    assert (p1 - R) == (p2 - R) == {16, 17}
    assert len(R | p1 | p2) == 18
    print("Set example two overlap-14/shared additions: outside-union=2, total=18")

    # Three overlap-14 partners with disjoint two-point additions attain 22.
    ps = [(R - {2 * i, 2 * i + 1}) | {16 + 2 * i, 17 + 2 * i}
          for i in range(3)]
    assert all(len(p) == 16 and len(p & R) == 14 for p in ps)
    union = R.union(*ps)
    assert len(union) == 22
    assert 24 > len(union)
    print(f"Set example D_3 overlap-14 partners: union={len(union)}, lower bound=24")

    # This abstract set collection has the size disputed by D_3.  It is used
    # only to check the cardinal arithmetic, not claimed to be a good colouring.
    # The displayed 24>22 inequality is exactly the colouring contradiction.


def check_small_good_models():
    """Replay the supplied good models and exhaust their D_k/triple instances."""
    repo = Path(__file__).resolve().parents[2]
    work = repo / "results/k58-five-copies-2026-11-30/work"
    for name in ("model_40p.json", "model_41d.json"):
        doc = json.loads((work / name).read_text())
        n = doc["n"]
        edges = {tuple(sorted(e)): colour for e, colour in doc["colouring"]}
        assert len(edges) == n * (n - 1) // 2
        assert set(edges) == set(combinations(range(n), 2))
        for triangle in combinations(range(n), 3):
            a, b, c = triangle
            colours = (edges[(a, b)], edges[(a, c)], edges[(b, c)])
            assert not (colours[0] == colours[1] == colours[2])
        N = {}
        for v in range(n):
            for colour in range(4):
                N[v, colour] = frozenset(
                    w for w in range(n) if w != v
                    and edges[tuple(sorted((v, w)))] == colour
                )

        endpoint_checks = 0
        for x in range(n):
            for p in range(n):
                if p == x:
                    continue
                d = edges[tuple(sorted((x, p)))]
                for c in range(4):
                    if c == d:
                        continue
                    degree = len(N[x, d])
                    c_part = N[p, c] & N[x, d]
                    assert c_part <= N[p, c] - N[x, c]
                    assert degree <= 11 + len(c_part)
                    assert degree <= 11 + len(N[p, c] - N[x, c])
                    endpoint_checks += 1

        d_checks = {1: 0, 2: 0, 3: 0}
        for x in range(n):
            for c in range(4):
                other_colours = tuple(e for e in range(4) if e != c)
                for k in (1, 2, 3):
                    for ds in combinations(other_colours, k):
                        pools = [sorted(N[x, d]) for d in ds]
                        for partners in product(*pools):
                            union = set(N[x, c])
                            for p in partners:
                                union.update(N[p, c])
                            assert len(union) >= n - 49 + 5 * k
                            d_checks[k] += 1

        triple_checks = 0
        for x, y, z in combinations(range(n), 3):
            for c in range(4):
                if c in (edges[(x, y)], edges[(x, z)], edges[(y, z)]):
                    continue
                union = N[x, c] | N[y, c] | N[z, c]
                assert len(union) >= n - 39
                triple_checks += 1
        print(f"{name}: good K_{n}; endpoint={endpoint_checks}, "
              f"D_k={d_checks}, triple={triple_checks}, all passed")


def check_parent_geometry():
    repo = Path(__file__).resolve().parents[2]
    module_path = repo / "results/k58-pin-node-closures-2026-11-30/code/k58m7.py"
    spec = importlib.util.spec_from_file_location("k58_case_encoder", module_path)
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    _, row = K.parse_cnf(
        repo / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
    )
    cases = K.case_list(row)
    assert len(cases) == 125248
    expected = {
        1166: ("555", (1, 3, 6, 7, 12), (33, 35, 36, 37, 38),
               (46, 48, 49, 50, 51)),
        1825: ("555", (1, 3, 6, 7, 12), (32, 33, 34, 35, 36),
               (44, 49, 50, 51, 52)),
        1828: ("555", (1, 3, 6, 7, 12), (32, 33, 34, 35, 36),
               (47, 49, 50, 51, 52)),
    }
    result = {}
    for case_id, tuple_expected in expected.items():
        case = cases[case_id]
        assert case == tuple_expected, (case_id, case)
        z17 = [0] + list(case[1]) + list(case[2]) + list(case[3])
        assert len(z17) == len(set(z17)) == 16
        result[case_id] = z17
    print("Parent fixed Z17 sets (all size 16):")
    print(json.dumps(result, sort_keys=True))
    print("Only these case tuples/geometries were checked; no DRAT proof was rerun.")


def main():
    check_ramsey_two_colours()
    check_guard_encoding()
    check_arithmetic_and_set_examples()
    check_small_good_models()
    check_parent_geometry()
    print("ALL INDEPENDENT FINITE CHECKS PASSED")


if __name__ == "__main__":
    main()
