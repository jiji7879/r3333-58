#!/usr/bin/env python3
"""Exact finite checks for the selected-degree refinement of Lemma D.

Small colourings are consistency tests, not proofs at K58.  Abstract set
examples delimit only the set arithmetic; they are not K58 colourings.
"""
from itertools import combinations, product
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[3]
MODELS = ROOT / "results/k58-five-copies-2026-11-30/work"
OUT = Path(__file__).resolve().parent / "refined-rainbow-checks.json"
summary = {"small_models": {}}

for name in ("model_40p.json", "model_41d.json"):
    doc = json.loads((MODELS / name).read_text())
    n = doc["n"]
    edges = {tuple(sorted(e)): c for e, c in doc["colouring"]}
    assert len(edges) == n * (n - 1) // 2
    assert set(edges) == set(combinations(range(n), 2))
    assert set(edges.values()) <= set(range(4))
    for tri in combinations(range(n), 3):
        colours = [edges[e] for e in combinations(tri, 2)]
        assert not colours[0] == colours[1] == colours[2], (name, tri)
    N = {(v, c): frozenset(w for w in range(n) if w != v
                              and edges[tuple(sorted((v, w)))] == c)
         for v in range(n) for c in range(4)}
    checked = {1: 0, 2: 0, 3: 0}
    min_outside_slack = {1: None, 2: None, 3: None}
    min_full_slack = {1: None, 2: None, 3: None}
    min_overlap_slack = {1: None, 2: None, 3: None}
    max_gain_over_coarse = {1: None, 2: None, 3: None}
    strict_gain_examples = {1: None, 2: None, 3: None}
    for x in range(n):
        for c in range(4):
            base = N[x, c]
            for k in (1, 2, 3):
                for ds in combinations(tuple(d for d in range(4) if d != c), k):
                    for ps in product(*(sorted(N[x, d]) for d in ds)):
                        selected = sum(len(N[x, d]) for d in ds)
                        partner_union = frozenset().union(*(N[p, c] for p in ps))
                        outside = partner_union - base
                        overlaps = tuple(len(N[p, c] & base) for p in ps)
                        partner_degrees = tuple(len(N[p, c]) for p in ps)
                        # Three independently evaluated nontruncating forms.
                        outside_slack = 11 * k + len(outside) - selected
                        full_slack = 11 * k + len(base | partner_union) - selected - len(base)
                        overlap_slack = (11 * k + sum(partner_degrees)
                                         - selected - sum(overlaps))
                        assert outside_slack >= 0, (name, x, c, ds, ps, "outside")
                        assert full_slack >= 0, (name, x, c, ds, ps, "full")
                        assert overlap_slack >= 0, (name, x, c, ds, ps, "overlap")
                        assert full_slack == outside_slack
                        # The refinement always implies the old Lemma D bound.
                        refined_lower = selected + len(base) - 11 * k
                        coarse_lower = n - 49 + 5 * k
                        assert refined_lower >= coarse_lower
                        gain = refined_lower - coarse_lower
                        for store, value in ((min_outside_slack, outside_slack),
                                             (min_full_slack, full_slack),
                                             (min_overlap_slack, overlap_slack)):
                            if store[k] is None or value < store[k]:
                                store[k] = value
                        if max_gain_over_coarse[k] is None or gain > max_gain_over_coarse[k]:
                            max_gain_over_coarse[k] = gain
                        if gain > 0 and strict_gain_examples[k] is None:
                            strict_gain_examples[k] = {
                                "x": x, "c": c, "colours": ds, "partners": ps,
                                "base_size": len(base), "selected_degrees": [len(N[x, d]) for d in ds],
                                "outside_union": len(outside), "gain": gain,
                            }
                        checked[k] += 1
    entry = {"n": n, "checked_each_of_three_forms": checked,
             "minimum_outside_slack": min_outside_slack,
             "minimum_full_slack": min_full_slack,
             "minimum_overlap_slack": min_overlap_slack,
             "maximum_gain_over_coarse_lower_bound": max_gain_over_coarse,
             "first_strict_gain_example": strict_gain_examples}
    summary["small_models"][name] = entry
    print(name, json.dumps(entry, indent=2))

# All eleven degree profiles.  For c,d,e,f a permutation of the colours and
# partners in d,e, the refined pair bound is 35 <= |Z_x|+deg(f)+|O|.
# Hence full union |Z_x|+|O| >= 35-deg(f); old D2 gives only 19.
profiles = [
    (15, 14, 14, 14), (15, 15, 14, 13), (15, 15, 15, 12),
    (16, 14, 14, 13), (16, 15, 13, 13), (16, 15, 14, 12),
    (16, 15, 15, 11), (16, 16, 13, 12), (16, 16, 14, 11),
    (16, 16, 15, 10), (16, 16, 16, 9),
]
expected_best = {
    (15, 14, 14, 14): 21, (15, 15, 14, 13): 22,
    (15, 15, 15, 12): 23, (16, 14, 14, 13): 22,
    (16, 15, 13, 13): 22, (16, 15, 14, 12): 23,
    (16, 15, 15, 11): 24, (16, 16, 13, 12): 23,
    (16, 16, 14, 11): 24, (16, 16, 15, 10): 25,
    (16, 16, 16, 9): 26,
}
profile_rows = []
for profile in profiles:
    assert sum(profile) == 57 and max(profile) <= 16 and min(profile) >= 9
    choices = []
    for c in range(4):
        for f in range(4):
            if c == f:
                continue
            de = tuple(i for i in range(4) if i != c and i != f)
            assert len(de) == 2 and profile[de[0]] > 0 and profile[de[1]] > 0
            full_lower = 35 - profile[f]
            outside_lower = full_lower - profile[c]
            gain = full_lower - 19
            assert gain == 16 - profile[f]
            choices.append({"base_index": c, "passive_index": f,
                            "active_indices": de, "refined_full_lower": full_lower,
                            "old_D2_full_lower": 19, "gain": gain,
                            "outside_lower_at_this_base": outside_lower})
    best = max(row["refined_full_lower"] for row in choices)
    assert best == expected_best[profile]
    weak = sum(d >= 15 for d in profile) <= 2
    if weak:
        assert best >= 21
        # Choose two low colours as c,f: the two-low corollary gives |O| >= 7.
        low = [i for i, d in enumerate(profile) if d <= 14]
        assert len(low) >= 2
        c, f = low[:2]
        row = next(r for r in choices if r["base_index"] == c and r["passive_index"] == f)
        assert row["outside_lower_at_this_base"] >= 7
    profile_rows.append({"profile": profile, "weak": weak,
                         "best_refined_D2_full_lower": best,
                         "old_D2_full_lower": 19, "choices": choices})
summary["K58_profile_arithmetic"] = profile_rows

# Abstract equality examples for the pair set arithmetic, NOT colourings.
# First: base=15, active degrees 14,14, passive degree 14.  The new outside
# requirement is 6, attained with disjoint 3-point additions.
base = frozenset(range(15))
adds = [frozenset(range(15 + 3*i, 18 + 3*i)) for i in range(2)]
partners = [base - frozenset(range(2)) | adds[0],
            base - frozenset(range(2)) | adds[1]]
assert len(base) == 15
assert all(len(z) == 16 for z in partners)
assert [len(z & base) for z in partners] == [13, 13]
assert len(adds[0] | adds[1]) == 6
assert len(base.union(*partners)) == 21
# Second: low base/passive example, full union 21 and outside union 7.
base2 = frozenset(range(14))
adds2 = [frozenset(range(14, 18)), frozenset(range(18, 21))]
partners2 = [frozenset(range(12)) | adds2[0], base2 - {13} | adds2[1]]
assert all(len(z) == 16 for z in partners2)
assert [len(z & base2) for z in partners2] == [12, 13]
assert len(adds2[0] | adds2[1]) == 7 and len(base2.union(*partners2)) == 21
summary["abstract_set_boundaries_NOT_colourings"] = {
    "selected14_14_base15": {"base": 15, "partner_sizes": [16, 16],
        "overlaps": [13, 13], "outside_union": 6, "full_union": 21,
        "old_D2_lower": 19, "refined_full_lower_with_passive14": 21},
    "two_low_base14_passive14": {"base": 14, "partner_sizes": [16, 16],
        "overlaps": [12, 13], "outside_union": 7, "full_union": 21,
        "old_D2_lower": 19, "refined_full_lower": 21,
        "outside_six_is_excluded_by_arithmetic": True},
}

OUT.write_text(json.dumps(summary, indent=2) + "\n")
total = sum(sum(e["checked_each_of_three_forms"].values())
            for e in summary["small_models"].values())
assert total == 400100, total
print(f"PASS: {total} rainbow instances, each in outside/full/overlap form")
print("PASS: all 11 K58 profile tables, seven weak-profile gains >= 2")
print(f"Wrote {OUT}")
