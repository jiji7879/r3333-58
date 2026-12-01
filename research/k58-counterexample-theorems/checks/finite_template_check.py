#!/usr/bin/env python3
"""Independent finite checks for the counterexample-guided theorem report.

Uses the frozen encoder's named templates, not member-generated matrices.
Checks: the R3 finite H lemma in all 24 arm/colour cases, the 15/16 support
catalogues, order restriction, and the order-15 Lean catalogue content.
"""
from ast import literal_eval
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents
            if (p / "tools/color-resolved-wallcc/frozen/gluing.py").exists())
HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("frozen_gluing", ROOT / "tools/color-resolved-wallcc/frozen/gluing.py")
g = module_from_spec(spec)
spec.loader.exec_module(g)


def independent_pool(M, colour, size=5):
    return [S for S in combinations(range(len(M)), size)
            if all(M[i][j] != colour for i, j in combinations(S, 2))]


def physical_catalogue(n, kind):
    M = g.template(n, kind)
    answer = set()
    for size, degrees in ((4, [1, 1, 2, 2]), (5, [2] * 5)):
        for S in combinations(range(n), size):
            if any(M[a][b] == 0 for a, b in combinations(S, 2)):
                continue
            deg = sorted(sum(M[v][w] == 1 for w in S if w != v) for v in S)
            if deg == degrees:
                answer.add(S)
    return answer


c5_hits = []
for kind in ("T", "U"):
    for arm in range(4):
        M = g.named_template(15, kind, arm)
        for colour in (x for x in range(4) if x != arm):
            edges = [(i, j) for i, j in combinations(range(15), 2) if M[i][j] == colour]
            pool = independent_pool(M, colour)
            assert len(edges) == 35
            assert len(pool) == 11
            assert not independent_pool(M, colour, 6)
            frequencies = Counter(x for S in pool for x in S)
            hits = [H for H in combinations(range(15), 5)
                    if all(len(set(H) & set(S)) >= 2 for S in pool)]
            assert len(hits) == 1
            H = hits[0]
            assert all(frequencies[x] == 5 for x in H)
            assert all(frequencies[x] == 3 for x in set(range(15)) - set(H))
            assert min(len(set(H) & set(S)) for S in pool) == 2
            c5_hits.append({"kind": kind, "arm": arm, "colour": colour, "H": list(H)})
assert len(c5_hits) == 24

catalogues = {}
for n in (15, 16):
    for kind in ("T", "U"):
        split = physical_catalogue(n, kind)
        catalogues[f"{n}{kind}"] = sorted(map(list, split))

assert {k: len(v) for k, v in catalogues.items()} == {
    "15T": 83, "15U": 71, "16T": 112, "16U": 96}
c15t = {tuple(x) for x in catalogues["15T"]}
c15u = {tuple(x) for x in catalogues["15U"]}
c16t = {tuple(x) for x in catalogues["16T"]}
c16u = {tuple(x) for x in catalogues["16U"]}
assert c15t == {S for S in c16t if max(S) <= 14}
assert c15u == {S for S in c16u if max(S) <= 14}
assert c15u < c15t and c16u < c16t

# Compare the exact list in the delivered Lean source.
source = (ROOT / "research/k58-counterexample-theorems/SupportTransport15.lean").read_text()
expr = source.split("def supports15 : List (List Nat) :=", 1)[1].split("/-- The named mask", 1)[0].strip()
assert {tuple(x) for x in literal_eval(expr)} == c15t

# T15's new non-path exclusions: 9 C4 and 9 two-matchings.
M = g.template(15, "T")
f4 = {S for S in c15t if len(S) == 4}
f5 = {S for S in c15t if len(S) == 5}
nonpath = []
for S in combinations(range(15), 4):
    if any(M[a][b] == 0 for a, b in combinations(S, 2)) or S in f4:
        continue
    deg = tuple(sorted(sum(M[v][w] == 1 for w in S if w != v) for v in S))
    nonpath.append((S, deg))
assert Counter(deg for _, deg in nonpath) == Counter({(2, 2, 2, 2): 9, (1, 1, 1, 1): 9})
assert all(S4 in f4 for S5 in f5 for S4 in combinations(S5, 4))

receipt = {
    "r3_cases": c5_hits,
    "catalogue_totals": {k: len(v) for k, v in catalogues.items()},
    "lean_supports15_exact": True,
    "order15_is_coordinate_restriction": True,
    "u_subset_t": True,
    "t15_nonpath_degree_profiles": {str(k): v for k, v in Counter(deg for _, deg in nonpath).items()},
    "all_c5_four_subsets_listed": True,
    "status": "PASS",
}
(HERE / "finite_template_check.json").write_text(json.dumps(receipt, indent=2) + "\n")
print(json.dumps({k: v for k, v in receipt.items() if k != "r3_cases"}, indent=2))
print(f"R3 finite H lemma: {len(c5_hits)}/24 cases PASS")
