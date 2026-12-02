#!/usr/bin/env python3
"""Independent arithmetic receipt for the codegree-12 pair-overlap filter."""
import collections
import itertools
import json

import root_support_bank as bank

SHAPES = [(4, 5, 5), (5, 4, 5), (5, 5, 4)]
shape_counts = collections.Counter()
for k in "UT":
    for pi in range(6):
        for root in range(15):
            margins = tuple(sum(bank.pb58w.PERMS[pi][bank.pb58w.T15[k][root][j]] == c
                                for j in range(15) if j != root) for c in range(3))
            assert margins in SHAPES
            shape_counts[margins] += 1
assert len(shape_counts) == 3 and set(shape_counts.values()) == {60}
by_shape = {}
for a in SHAPES:
    for b in SHAPES:
        raw = list(itertools.product(*(range(min(x, y) + 1) for x, y in zip(a, b))))
        kept14 = [q for q in raw if sum(q) != 13]
        kept12 = [q for q in raw if sum(q) <= 11]
        by_shape[f"{a}:{b}"] = {
            "raw": len(raw), "codegree14_only": len(kept14),
            "codegree12": len(kept12),
            "removed_totals": {str(s): sum(sum(q) == s for q in raw)
                               for s in (12, 13, 14)},
        }

physical = {str(a): sum(by_shape[f"{a}:{b}"]["codegree12"] for b in SHAPES)
            for a in SHAPES}
assert set(physical.values()) == {462}
# Over the 180 child (kind,palette,root) triples, each support shape occurs 60
# times in the downstream enumeration; this is a count conversion, not a quotient.
out = {
    "schema": "pb58-codegree12-pair-overlap-correction-v1",
    "proof": "BalancedGlobal.lean:nonred_edge_red_codegree_le_twelve",
    "scope": "centres 1 and 2 lie in root red arm A, whose internal root template has only colours 1,2,3; their connecting edge is therefore nonred",
    "identity": "red_codegree(1,2) = 1 + sum_c q_c",
    "consequence": "sum_c q_c <= 11; every branch with sum_c q_c >= 12 is impossible under attached caps",
    "supersedes": "the codegree-14-only filter sum_c q_c != 13",
    "by_parent_and_child_shape": by_shape,
    "child_shape_counts_over_180": {str(k): v for k, v in sorted(shape_counts.items())},
    "raw_physical_branches_per_parent": 480,
    "codegree14_only_branches_per_parent": 475,
    "codegree12_branches_per_parent": 462,
    "raw_full_branches_per_parent": 28800,
    "codegree14_only_full_branches_per_parent": 28500,
    "codegree12_full_branches_per_parent": 27720,
    "codegree12_physical_branches_over_144": 66528,
    "codegree12_full_branches_over_144": 3991680,
    "additional_full_branches_removed_relative_to_codegree14_only": 112320,
    "warning": "m8 one_branch.json uses q=(4,4,4), outer sum 12 and red codegree 13; it is an impossible negative control, not a representative live branch",
    "solver_used": False,
}
assert out["codegree12_full_branches_per_parent"] == 60 * 462
assert out["codegree12_full_branches_over_144"] == 144 * 60 * 462
assert out["additional_full_branches_removed_relative_to_codegree14_only"] == 144 * (28500 - 27720)
with open("pair_overlap_bound.json", "w") as h:
    json.dump(out, h, indent=2, sort_keys=True)
    h.write("\n")
print(json.dumps({k: out[k] for k in (
    "codegree12_branches_per_parent", "codegree12_full_branches_per_parent",
    "codegree12_full_branches_over_144")}, sort_keys=True))
