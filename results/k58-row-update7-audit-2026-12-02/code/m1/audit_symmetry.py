#!/usr/bin/env python3
"""Clause-complete symmetry prerequisites for parent-1500 tail orbits.

This proves/checks the computational premises; REPORT.md supplies the short
semantic argument. No solver and no auxiliary-clause renaming are used.
"""
from collections import Counter
from itertools import combinations
import importlib.metadata
import json
from pathlib import Path
from pysat.card import CardEnc
import audit_encoding as A


def decode(q):
    e = A.EDGES[(abs(q)-1)//4]
    return e, (abs(q)-1) % 4


def mapper(x, y):
    def f(q):
        sign = 1 if q > 0 else -1
        (u, v), c = decode(q)
        u = y if u == x else x if u == y else u
        v = y if v == x else x if v == y else v
        return sign*A.var(u, v, c)
    return f


def ramsey_3_3_finite_check():
    edges = list(combinations(range(6), 2))
    triangles = list(combinations(range(6), 3))
    checked = 0
    for bits in range(1 << len(edges)):
        col = {e: (bits >> i) & 1 for i, e in enumerate(edges)}
        assert any(len({col[tuple(sorted(e))] for e in combinations(t, 2)}) == 1
                   for t in triangles)
        checked += 1
    assert checked == 32768
    return checked


def main():
    head, body, clauses = A.parse_row()
    physical = {tuple(sorted(c)) for c in clauses if all(abs(q) <= A.P for q in c)}
    assert len(physical) == 135308
    auxiliary = {c for c in clauses if any(abs(q) > A.P for q in c)}
    assert len(auxiliary) == 34031

    # Identify every guarded degree block by exact clause-set equality, not by
    # the source's variable labels. Candidate order is physical target order.
    neg_frequency = Counter(-q for c in clauses for q in c if q < -A.P)
    guards = sorted(v for v, count in neg_frequency.items() if count >= 100)
    assert len(guards) == 28
    degree_clauses = set()
    degrees = []
    for g in guards:
        frozen = {c for c in clauses if -g in c and len(c) <= 4}
        xs = sorted({q for c in frozen for q in c if 0 < q <= A.P})
        matches = []
        for bound in range(1, 16):
            try:
                enc = CardEnc.atleast(xs, bound=bound, top_id=g)
            except (ValueError, AssertionError):
                continue
            if {tuple([-g, *c]) for c in enc.clauses} == frozen:
                matches.append((bound, enc))
        assert len(matches) == 1, (g, len(xs), len(frozen))
        bound, enc = matches[0]
        dual = CardEnc.atmost([-q for q in xs], bound=len(xs)-bound, top_id=g)
        assert dual.clauses == enc.clauses and dual.nv == enc.nv
        degree_clauses |= frozen
        degrees.append({"guard": g, "inputs": xs, "at_least": bound,
                        "dual_at_most_false_inputs": len(xs)-bound,
                        "exact_dual_clause_list_match": True,
                        "clauses": len(frozen), "top_after": enc.nv})

    global_guards = [11598+478*i for i in range(13)]
    global_enc = CardEnc.atleast(global_guards, bound=4, top_id=17811)
    global_dual = CardEnc.atmost([-q for q in global_guards], bound=9, top_id=17811)
    assert global_dual.clauses == global_enc.clauses and global_dual.nv == global_enc.nv
    global_clauses = {c for c in clauses if any(abs(q) >= 17812 for q in c)}
    assert set(map(tuple, global_enc.clauses)) == global_clauses
    support_clauses = auxiliary - degree_clauses - global_clauses
    assert len(support_clauses) == 13858
    assert len(degree_clauses) == 20106  # 5*409 + 10*770 + 13*797
    assert len(degree_clauses | support_clauses | global_clauses) == 34031
    assert auxiliary == degree_clauses | support_clauses | global_clauses

    # Every physical input of every support-table clause avoids both nine-tail
    # groups. Consequently the support clauses are fixed literal-for-literal
    # by the permutations used below.
    support_vertices = set()
    for c in support_clauses:
        for q in c:
            if abs(q) <= A.P:
                support_vertices.update(decode(q)[0])
    tails = [tuple(range(35, 44)), tuple(range(49, 58))]
    assert support_vertices.isdisjoint(set(tails[0]) | set(tails[1]))

    swaps = [(v, v+1) for tail in tails for v in tail[:-1]]
    clause_images = 0
    degree_preservation = []
    for x, y in swaps:
        f = mapper(x, y)
        for c in physical:
            image = tuple(sorted(f(q) for q in c))
            assert image in physical, (x, y, c, image)
            clause_images += 1
        # Each guard's complete physical input set is invariant; its cardinality
        # therefore has exactly the same value after the physical permutation.
        for d in degrees:
            assert {f(q) for q in d["inputs"]} == set(d["inputs"]), (x, y, d["guard"])
        degree_preservation.append([x, y, len(degrees)])
        for c in support_clauses:
            assert tuple(f(q) if abs(q) <= A.P else q for q in c) == c

    result = {
        "status": "PASS: complete row auxiliary classification and tail-symmetry premises",
        "python_sat": importlib.metadata.version("python-sat"),
        "physical_clause_set_size": len(physical),
        "auxiliary_clause_set_size": len(auxiliary),
        "degree_guard_blocks": degrees,
        "degree_clause_count": len(degree_clauses),
        "support_clause_count": len(support_clauses),
        "support_physical_vertices": sorted(support_vertices),
        "global_guard_clause_count": len(global_clauses),
        "adjacent_tail_swaps": swaps,
        "physical_clause_images_checked": clause_images,
        "degree_input_preservation": degree_preservation,
        "semantic_transfer": "Physical clauses permute within the row; every degree block is an exact at-least encoder on an invariant input set; support clauses and guard variables are fixed; the final at-least-four counter is fixed.",
        "R_3_3_two_colours_of_K6_exhaustively_checked": ramsey_3_3_finite_check(),
        "scope": "Establishes model-preserving S9 x S9 tail symmetry of row satisfiability, and stabilised symmetry for parent/near counters as argued in REPORT.md. It does not settle the separate F18/F19/F20 vertex-18/19/20 swap and is not a proof assembly."
    }
    out = Path(__file__).resolve().parent / "evidence" / "symmetry.json"
    out.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("degree_guard_blocks", "degree_input_preservation")}, indent=2))


if __name__ == "__main__":
    main()
