"""Check local 180->12 normal-form transfer and derive finite branch counts."""
import collections
import itertools
import json
import os
import time

from controls import valid_valuation, falsified  # also locates the read-only attachment
import pb58w
import compact_support as cs
import normal_forms as nf


def compact_valuation(f, meta, place):
    positive = set()
    a = meta["centre"]
    M = cs.T15[meta["kind"]]
    pi = cs.PERMS[meta["palette"]]
    for v in place:
        positive.add(f.e(a, v, 0))
    for i, j in itertools.combinations(range(15), 2):
        positive.add(f.e(place[i], place[j], pi[M[i][j]] + 1))
    for (v, i), lit in meta["y"].items():
        if place[i] == v:
            positive.add(lit)
    for ci, X in enumerate(meta["cells"]):
        for x in X:
            positive.add(f.e(0, x, ci))
    return positive


def margins(kind, root):
    counts = [0, 0, 0]
    for i in range(15):
        if i != root:
            counts[cs.T15[kind][root][i]] += 1
    return tuple(counts)


def overlap_count(a, b, exclude13):
    n = 0
    for q in itertools.product(*(range(min(x, y) + 1) for x, y in zip(a, b))):
        if not exclude13 or sum(q) != 13:
            n += 1
    return n


def overlap_count_total_cap(a, b, total_cap):
    return sum(1 for q in itertools.product(*(range(min(x, y) + 1)
                                               for x, y in zip(a, b)))
               if sum(q) <= total_cap)


def main():
    start = time.monotonic()
    cells = [list(range(1, 16)), list(range(16, 30)),
             list(range(30, 44)), list(range(44, 58))]
    distribution = collections.Counter()
    compact_cache = {}
    for kind in "UT":
        for palette in range(6):
            for root in range(15):
                old_f = pb58w.F(58)
                old_meta = cs.add_fixed_witness(old_f, 2, cells, kind, palette, root)
                old_place, old_positive = valid_valuation(old_f, old_meta)
                old_place = tuple(old_place[i] for i in range(15))
                assert not falsified(old_f.cl, old_positive)
                key, place, h = nf.normalize(kind, palette, old_place)
                assert nf.denormalize(kind, palette, place, h) == old_place
                assert set(place) == set(old_place)  # physical red support unchanged
                distribution[key] += 1
                if key not in compact_cache:
                    f = pb58w.F(58)
                    meta = cs.add_fixed_witness(f, 2, cells, *key)
                    compact_cache[key] = f, meta
                f, meta = compact_cache[key]
                positive = compact_valuation(f, meta, place)
                assert not falsified(f.cl, positive), (kind, palette, root, key)
                assert cs.decode(meta, positive) == place

    expected_keys = {(k, 0, r) for k in "UT" for r in nf.root_representatives(k)}
    assert set(distribution) == expected_keys and len(expected_keys) == 12
    assert sum(distribution.values()) == 180

    normal_margins = collections.Counter(margins(k, r) for k, _, r in sorted(expected_keys))
    # The old split had six palettes and all 15 roots per kind.
    old_template_parameters = 2 * 6 * 15
    new_template_parameters = len(expected_keys)
    shapes = ((4, 5, 5), (5, 4, 5), (5, 5, 4))
    overlap_totals = {}
    for exclude13 in (False, True):
        per_parent = []
        for a in shapes:
            per_parent.append(sum(overlap_count(a, b, exclude13) * multiplicity
                                  for b, multiplicity in normal_margins.items()))
        overlap_totals[str(exclude13)] = {
            "per_parent_by_fixed_parent_shape": dict(zip(map(str, shapes), per_parent)),
            "over_144_parents_min_max": [144 * min(per_parent), 144 * max(per_parent)],
        }
    assert overlap_totals["False"]["over_144_parents_min_max"] == [276480, 276480]
    assert overlap_totals["True"]["over_144_parents_min_max"] == [273600, 273600]

    # m4's kernel-checked nonred_edge_red_codegree_le_twelve strengthens the
    # earlier outer13-only exclusion to sum(q)<=11 for this nonred centre pair.
    same_shape_kept = overlap_count_total_cap((4, 5, 5), (4, 5, 5), 11)
    mixed_shape_kept = overlap_count_total_cap((4, 5, 5), (5, 4, 5), 11)
    assert (same_shape_kept, mixed_shape_kept) == (170, 146)
    codegree12_per_parent = 4 * same_shape_kept + 8 * mixed_shape_kept
    assert codegree12_per_parent == 1848
    codegree12 = {
        "same_shape_kept": same_shape_kept,
        "mixed_shape_kept": mixed_shape_kept,
        "normal_form_branches_per_parent": codegree12_per_parent,
        "old_180_parameter_branches_per_parent": 15 * codegree12_per_parent,
        "physical_support_only_branches_per_parent": codegree12_per_parent // 4,
        "normal_form_branches_over_144": 144 * codegree12_per_parent,
        "condition": "m4 BalancedGlobal.lean: centres 1/2 nonred, red codegree<=12, host0 adds one",
        "impossible_negative_control": "q=(4,4,4) has outer sum12 and is not a live representative",
    }

    result = {
        "status": "PASS",
        "old_parameter_keys_transferred": 180,
        "normal_form_keys": sorted(expected_keys),
        "normal_form_multiplier_distribution": {str(k): v for k, v in sorted(distribution.items())},
        "automorphism_orders": {k: len(nf.automorphisms(k)) for k in "UT"},
        "root_orbit_representatives": {k: nf.root_representatives(k) for k in "UT"},
        "physical_support_and_all_edge_colours_preserved": True,
        "inverse_old_placement_reconstructed_for_all_180": True,
        "compact_clauses_passed_after_every_transfer": True,
        "old_template_parameters": old_template_parameters,
        "new_template_parameters": new_template_parameters,
        "template_parameter_reduction_factor": old_template_parameters // new_template_parameters,
        "normal_margin_multiplicities": {str(k): v for k, v in normal_margins.items()},
        "overlap_branch_totals": overlap_totals,
        "balanced_nonred_codegree_le12_split": codegree12,
        "outer13_exclusion_conditional_on_balanced_nonred_codegree14": True,
        "outer13_only_counts_superseded_by_codegree12": True,
        "solver_called": False,
        "wall_seconds": round(time.monotonic() - start, 3),
    }
    with open(os.path.join(os.path.dirname(__file__), "normal-form-receipt.json"), "w") as fh:
        json.dump(result, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
