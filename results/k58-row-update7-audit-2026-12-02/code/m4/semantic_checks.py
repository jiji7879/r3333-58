#!/usr/bin/env python3
"""Read-only semantic checks for UPDATE 7's Lemma-D applications.

Run from .ultramath/smx5jyx8o/m4. All generated JSON stays in this directory.
No SAT call touches the frozen row as a whole.
"""
import importlib.util
import itertools
import json
import os
import pathlib
import sys
from pysat.solvers import Solver

ROOT = pathlib.Path(os.environ.get("K58_REPO_ROOT", pathlib.Path(__file__).resolve().parents[3])).resolve()
ATT = ROOT / ".scratch/k58-row-update-7/K58-row-update-7"
SENDERS = ROOT / "research/k58-row-00457a253b04/K58-row-update-2/sender_cases"
ROW = ROOT / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
sys.path.insert(0, str(ATT))
sys.path.insert(1, str(SENDERS))
import near_copy as N
import near_d3_lib as L

EDGES = list(itertools.combinations(range(58), 2))
EI = {e: i for i, e in enumerate(EDGES)}
def var(a, b, c):
    return 4 * EI[min(a, b), max(a, b)] + 1 + c

clauses = []
with ROW.open() as stream:
    header = next(stream).split()
    for line in stream:
        values = [int(x) for x in line.split() if x != "0"]
        if values:
            clauses.append(values)
units = {c[0] for c in clauses if len(c) == 1}
clause_set = {frozenset(c) for c in clauses}
root_pairs = {}
for a, b in itertools.combinations(range(16, 30), 2):
    required = frozenset((-var(0, a, 1), -var(0, b, 1), -var(a, b, 1)))
    root_pairs[f"{a}-{b}"] = {
        "root_units": var(0, a, 1) in units and var(0, b, 1) in units,
        "triangle_clause": required in clause_set,
    }

# Projective semantics of the exact at_most encoder: every small primary
# assignment is tested in both the expected-SAT and expected-UNSAT direction.
def counter_projection(n, k):
    xs = list(range(1, n + 1))
    cnf, top = N.at_most(xs, k, n)
    result = {}
    with Solver(bootstrap_with=cnf) as solver:
        for bits in itertools.product((False, True), repeat=n):
            assumptions = [x if bit else -x for x, bit in zip(xs, bits)]
            sat = solver.solve(assumptions=assumptions)
            expected = sum(bits) <= k
            if sat != expected:
                raise AssertionError((n, k, bits, sat, expected))
            result[sum(bits)] = result.get(sum(bits), 0) + 1
    return {"variables": top, "clauses": len(cnf), "assignments_by_weight": result}

counter_cases = {}
for n in range(1, 9):
    for k in range(1, n + 2):
        counter_cases[f"n{n}-k{k}"] = counter_projection(n, k)

P, R = L.pentagon_reps()
triangle_free = 0
rainbow_cases = 0
for values in itertools.product(L.COLS, repeat=len(L.EDG)):
    c = dict(zip(L.EDG, values))
    def colour(a, b):
        return c[tuple(sorted((a, b)))]
    if any(colour(a, b) == colour(a, d) == colour(b, d)
           for a, b, d in itertools.combinations(L.SEND, 3)):
        continue
    triangle_free += 1
    if any(len({colour(x, y) for y in L.SEND if y != x}) == 3
           for x in L.SEND):
        rainbow_cases += 1

def pattern_key(c):
    return tuple(c[e] for e in L.EDG)
rep_keys = {pattern_key(c) for c in R}
assert all(pattern_key(c) in rep_keys or pattern_key(L.swap(c)) in rep_keys for c in P)
assert len(P) == triangle_free - rainbow_cases

records = json.loads((ATT / "1500_x18.open.json").read_text())
record = {r["key"]: r for r in records}["199.62"]
Z16 = {0, 1, 3, 6, 7, 12, 30, 31, 32, 33, 34, 44, 45, 46, 47, 48}
Z17 = {0, 1, 3, 6, 7, 12, 32, 34, 35, 36, 37, 44, 45, 47, 48, 49}
Z18 = {0} | set(record["A"]) | set(record["C"]) | set(record["D"])
W = Z16 | Z17 | Z18
candidates = [w for w in range(58) if w not in W and not 16 <= w <= 29]
need = 24 - len(W)
selector_top = int(header[2]) + 14 * 13
outside, final_top = L.outside_clauses(W, need, selector_top)
selectors = list(range(selector_top + 1, selector_top + 1 + len(candidates)))
counter_aux = list(range(selector_top + 1 + len(candidates), final_top + 1))
assert len(set(selectors) & set(counter_aux)) == 0
assert min(selectors + counter_aux) > int(header[2]) + 14 * 13

import sender_cases as S
_, _, pos = S.load(str(ROW))
parent = list(S.cases(pos))[1500]
Zparts = set(parent[1]) | set(parent[2]) | set(parent[3])
base_counter, base_top = N.at_most([var(18, z, 1) for z in sorted(Zparts)], 13, int(header[2]))

result = {
    "row": {"header": header,
            "root_pins_make_class1_non_c": all(v["root_units"] and v["triangle_clause"]
                                                   for v in root_pairs.values()),
            "class1_pairs_checked": len(root_pairs)},
    "at_most_projection": counter_cases,
    "d3": {"triangle_free_patterns": triangle_free,
           "with_rainbow_centre": rainbow_cases,
           "without_rainbow_centre": len(P),
           "swap_representatives": len(R),
           "representative_cover_relies_on_19_20_symmetry": True,
           "pentagon_count_matches_update": triangle_free == 17136 and len(P) == 36 and len(R) == 18},
    "near_199_62": {"W_size": len(W), "need": need, "outside_candidates": len(candidates),
                     "outside_clauses": len(outside), "final_top": final_top,
                     "selector_range": [min(selectors), max(selectors)],
                     "counter_aux_range": [min(counter_aux), max(counter_aux)],
                     "aux_disjoint": not bool(set(selectors) & set(counter_aux))},
    "parent_1500": {"shape": parent[0], "A": parent[1], "C": parent[2], "D": parent[3],
                    "Zparts_size": len(Zparts), "root_colour1_unit": var(17, 0, 1) in units,
                    "at_most_13_clauses": len(base_counter), "final_variable": base_top,
                    "two_Fx_overlap_argument": "UNSAT excludes <=13 in nonroot Z17; common root gives >=15 overlap"},
}
pathlib.Path(__file__).with_name("semantic_checks.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({k: v for k, v in result.items() if k != "at_most_projection"}, indent=2))
print("counter projection cases:", len(counter_cases), "all passed both SAT and UNSAT directions")
