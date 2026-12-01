#!/usr/bin/env python3
"""Exact finite checks for the parametric D_k outside-set consequences.

This is an abstract finite-set audit, not a search for good colourings and not a
SAT/case closure.  It checks cardinal arithmetic and exhaustively enumerates the
outside-set configurations used in the lemmas.
"""
from itertools import combinations, product
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent


def d_bound(n: int, k: int) -> int:
    return n - 49 + 5 * k


def triple_bound(n: int) -> int:
    return n - 39


def outside_required(n: int, m: int, k: int) -> int:
    return d_bound(n, k) - m


def pair_outside_required(n: int, m: int) -> int:
    return triple_bound(n) - m


def subsets_at_most(universe, cap: int):
    universe = tuple(universe)
    out = []
    for r in range(cap + 1):
        out.extend(map(frozenset, combinations(universe, r)))
    return out


results = {
    "scope": "abstract finite sets only; no colouring/model/case-closure claim",
    "d_bounds_at_58": {str(k): d_bound(58, k) for k in range(4)},
    "outside_thresholds_at_58": {},
    "small_n_thresholds": {},
    "containment_examples": {},
    "pair_examples": {},
}

assert results["d_bounds_at_58"] == {"0": 9, "1": 14, "2": 19, "3": 24}
assert triple_bound(58) == 19
for m in (15, 16):
    results["outside_thresholds_at_58"][str(m)] = {
        "pair_triple_corollary": pair_outside_required(58, m),
        **{f"D_{k}": outside_required(58, m, k) for k in range(1, 4)},
    }
assert pair_outside_required(58, 16) == 3
assert outside_required(58, 16, 3) == 8
assert pair_outside_required(58, 15) == 4
assert outside_required(58, 15, 3) == 9

# Why K40/K41 exact-copy examples cannot falsify the K58 exclusions.
for n in (40, 41):
    results["small_n_thresholds"][str(n)] = {
        "D2": d_bound(n, 2),
        "D3": d_bound(n, 3),
        "triple": triple_bound(n),
        "pair_outside_required_if_m16": pair_outside_required(n, 16),
        "outside_union_2_is_contradictory_if_m16": pair_outside_required(n, 16) > 2,
    }
assert not results["small_n_thresholds"]["40"]["outside_union_2_is_contradictory_if_m16"]
assert not results["small_n_thresholds"]["41"]["outside_union_2_is_contradictory_if_m16"]
# First n for which an outside union of at most two is impossible.
assert min(n for n in range(17, 59) if pair_outside_required(n, 16) > 2) == 58
assert min(n for n in range(16, 59) if pair_outside_required(n, 15) > 2) == 57

# Exact containment: M=Z_base, M subset of each partner Z, |Z_partner|<=16.
for m in (15, 16):
    M = frozenset(range(m))
    b1 = frozenset(range(m, m + (16 - m)))
    b2 = frozenset(range(m + (16 - m), m + 2 * (16 - m)))
    z1, z2 = M | b1, M | b2
    union = M | z1 | z2
    assert len(z1) == len(z2) == 16
    expected_upper = m + 2 * (16 - m)
    assert len(union) == expected_upper
    assert len(union) < triple_bound(58)
    results["containment_examples"][str(m)] = {
        "base": m,
        "outside_each": 16 - m,
        "union_size": len(union),
        "triple_lower": triple_bound(58),
        "contradiction": True,
    }
assert results["containment_examples"]["15"]["union_size"] == 17
assert results["containment_examples"]["16"]["union_size"] == 16

# General pair test: every B_x,B_y contained in one two-point set is excluded.
T = frozenset({16, 17})
pair_sets = list(subsets_at_most(T, 2))
checked_pairs = 0
for bx, by in product(pair_sets, repeat=2):
    checked_pairs += 1
    assert len(bx | by) <= 2 < pair_outside_required(58, 16)
results["pair_examples"]["outside_union_at_most_2"] = {
    "ordered_pairs_enumerated": checked_pairs,
    "all_contradict_required_3": True,
}

# Three concrete near-copy geometries.  Keep 14/15/16 points of A and add B.
A = frozenset(range(16))
keep14 = frozenset(range(14))
keep15 = frozenset(range(15))
def near(keep, B):
    Z = keep | frozenset(B)
    assert len(Z) <= 16
    assert Z - A == frozenset(B)
    return Z

def pair_record(name, zx, zy):
    bx, by = zx - A, zy - A
    u = A | zx | zy
    return {
        "name": name,
        "outside_x": sorted(bx),
        "outside_y": sorted(by),
        "outside_union": len(bx | by),
        "A_union_Zx_Zy": len(u),
        "required_union": triple_bound(58),
        "set_cardinality_excludes": len(u) < triple_bound(58),
    }

records = [
    pair_record("two overlap-15 (distinct one-point additions)",
                near(keep15, {16}), near(keep15, {17})),
    pair_record("exact copy plus overlap-14",
                A, near(keep14, {16, 17})),
    pair_record("two overlap-14 with the same two additions",
                near(keep14, {16, 17}), near(keep14, {16, 17})),
    pair_record("two overlap-14 with disjoint additions (not excluded by pair bound)",
                near(keep14, {16, 17}), near(keep14, {18, 19})),
]
for rec in records:
    results["pair_examples"][rec["name"]] = rec
assert all(rec["set_cardinality_excludes"] for rec in records[:3])
assert records[2]["A_union_Zx_Zy"] == 18
assert not records[3]["set_cardinality_excludes"]
assert records[3]["A_union_Zx_Zy"] == 20

# Rainbow triple with overlap>=14: every |B_i|<=2. Enumerate all such abstract
# triples on a six-point outside universe (any larger union only helps the bound).
outside6 = tuple(range(16, 22))
cap2 = subsets_at_most(outside6, 2)
triple_count = 0
triple_pair_survivors = 0
max_union = -1
for b0, b1, b2 in product(cap2, repeat=3):
    triple_count += 1
    bs = (b0, b1, b2)
    u = b0 | b1 | b2
    max_union = max(max_union, len(u))
    assert len(u) <= 6 < outside_required(58, 16, 3)
    if all(len(bs[i] | bs[j]) >= pair_outside_required(58, 16)
           for i, j in combinations(range(3), 2)):
        triple_pair_survivors += 1
        # Even imposing all pair corollaries cannot rescue the rainbow triple.
        assert len(u) < outside_required(58, 16, 3)
results["rainbow_triple_overlap_at_least_14"] = {
    "ordered_outside_set_triples_enumerated": triple_count,
    "also_satisfying_all_three_pair_lower_bounds": triple_pair_survivors,
    "maximum_outside_union": max_union,
    "D3_required_outside_union": outside_required(58, 16, 3),
    "all_contradict_D3": True,
}
assert triple_count == 22**3
assert max_union == 6

# Fixed Z16,Z17: |U|+|Zz\U|=|U∪Zz|>=19, U=Z16∪Z17.
fixed = []
for ucard in (16, 17, 18):
    lower = triple_bound(58) - ucard
    fixed.append({"card_U": ucard, "min_outside_U": lower})
    assert lower == 19 - ucard
results["fixed_16_17"] = {
    "U": "Z16 union Z17",
    "bounds": fixed,
    "if_card_U_at_most_16_then_at_least_3_outside_Z17": True,
    "exact_18_needed_for_card_arithmetic": False,
}
assert [r["min_outside_U"] for r in fixed] == [3, 2, 1]

# F18/F19 logic, represented only as checked integer/set facts, not parent runs.
results["F20_logic"] = {
    "if_two_partners_have_overlap_at_least_15_then_each_outside_at_most": 1,
    "their_outside_union_at_most": 2,
    "required_outside_union": 3,
    "two_guards_suffice_given_pairwise_non_c": True,
    "third_guard_needed": False,
    "existing_direct_parent_proofs_changed": False,
}

path = OUT / "parametric-check.json"
path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
print("PASS: all parametric D_k and outside-set finite checks")
print(f"D_k(58), k=0..3: {[d_bound(58, k) for k in range(4)]}; triple(58)={triple_bound(58)}")
print(f"ordered pair configurations with outside union<=2 checked: {checked_pairs}")
print(f"ordered cap-2 outside triples checked: {triple_count}; max union {max_union}; required 8")
print(f"of those, all pair lower bounds also hold in {triple_pair_survivors}; D3 still excludes all")
print("full-containment union sizes: m=16 -> 16; m=15 -> 17; lower bound 19")
print("fixed-U outside lower bounds for |U|=16,17,18: 3,2,1")
print(f"wrote {path.name}")
