#!/usr/bin/env python3
"""Finite arithmetic audit of UPDATE 7 section 4.

This script does NOT solve the CNF and its witnesses are NOT global colourings.
It checks exact set cardinalities, endpoint partitions, refined disjointness and
colour-degree budgets for the shipped open-record supports.
"""
import argparse
import collections
import itertools
import json
from pathlib import Path

Z16 = {0, 1, 3, 6, 7, 12, *range(30, 35), *range(44, 49)}
Z17 = {0, 1, 3, 6, 7, 12, 32, 34, 35, 36, 37, 44, 45, 47, 48, 49}


def support(rec):
    return {0, *rec["A"], *rec["C"], *rec["D"]}


def allocate(total, caps):
    """Return one nonnegative integer vector with this sum, or None."""
    if total > sum(caps):
        return None
    out = []
    left = total
    for i, cap in enumerate(caps):
        # Keep enough room neither to underflow nor to exceed later caps.
        value = min(cap, left)
        value = max(0, value)
        out.append(value)
        left -= value
    assert left == 0
    assert all(0 <= x <= cap for x, cap in zip(out, caps))
    return out


def bin_pair(total):
    """u+v=total with 0<=u,v<=5."""
    for u in range(max(0, total - 5), min(5, total) + 1):
        return [u, total - u]
    raise AssertionError(total)


def support_data(rec):
    z18 = support(rec)
    z = len(z18)
    s16, s17 = len(z18 & Z16), len(z18 & Z17)
    nonc = 57 - z
    outside = sorted((Z16 | Z17) - z18)
    o16, o17 = sorted(Z16 - z18), sorted(Z17 - z18)
    same_caps = [min(14, 27 - s16, 27 - s17), 14, 14]
    distinct_caps = [min(14, 27 - s16), min(14, 27 - s17), 14]
    same_degrees = allocate(nonc, same_caps)
    distinct_degrees = allocate(nonc, distinct_caps)
    return dict(z18=z18, z=z, s16=s16, s17=s17, nonc=nonc,
                outside=outside, o16=o16, o17=o17,
                r=len(z18 - (Z16 | Z17)), union=len(Z16 | Z17 | z18),
                same_degrees=same_degrees, distinct_degrees=distinct_degrees,
                forced_by_degree_caps=(same_degrees is None and distinct_degrees is None))


def endpoint_witness(data, relation):
    """Find a no-large-class local model of ALL endpoint partitions.

    relation='distinct': columns 0,1 are the two active colours and 2 passive.
    relation='same': column 0 is the common active colour and 1,2 passive.
    The colours assigned to `outside` completely determine each refined Q part.
    """
    assert relation in ("same", "distinct")
    outside, o16, o17 = data["outside"], data["o16"], data["o17"]
    if len(outside) > 8:
        return None  # this audit only needs the one-extra-point near records
    o16s, o17s = set(o16), set(o17)
    nonc = data["nonc"]
    for assigned in itertools.product(range(3), repeat=len(outside)):
        colour = dict(zip(outside, assigned))
        q16 = [v for v in o16 if colour[v] == 0]
        if relation == "distinct":
            q17 = [v for v in o17 if colour[v] == 1]
            # Q16 and Q17 must be disjoint. This is automatic: a point cannot
            # simultaneously have colours 0 and 1 at the centre.
            assert not set(q16) & set(q17)
            for t16 in range(11):
                n16 = 1 + len(q16) + t16
                if n16 > 14:
                    continue
                for t17 in range(11):
                    n17 = 1 + len(q17) + t17
                    n2 = nonc - n16 - n17
                    if max(n16, n17, n2) > 14 or min(n16, n17, n2) < 0:
                        continue
                    w = dict(relation=relation, colours=colour,
                             Q16=q16, Q17=q17,
                             B16=bin_pair(t16), B17=bin_pair(t17),
                             degrees=[n16, n17, n2])
                    check_witness(data, w)
                    return w
        else:
            # Both partners belong to the same active class. Their endpoint
            # decompositions describe the SAME class size, but the Q parts may
            # overlap and need not be disjoint.
            q17 = [v for v in o17 if colour[v] == 0]
            for t16 in range(11):
                n0 = 1 + len(q16) + t16
                if n0 > 14:
                    continue
                t17 = n0 - 1 - len(q17)
                if not 0 <= t17 <= 10:
                    continue
                rest = allocate(nonc - n0, [14, 14])
                if rest is None:
                    continue
                w = dict(relation=relation, colours=colour,
                         Q16=q16, Q17=q17,
                         B16=bin_pair(t16), B17=bin_pair(t17),
                         degrees=[n0, *rest])
                check_witness(data, w)
                return w
    return None


def check_witness(data, w):
    """Independent consistency checks on a proposed local witness."""
    outside = data["outside"]
    assert set(w["colours"]) == set(outside)
    assert set(w["colours"].values()) <= {0, 1, 2}
    q16 = set(w["Q16"])
    q17 = set(w["Q17"])
    expected16 = {v for v in data["o16"] if w["colours"][v] == 0}
    expected17 = {v for v in data["o17"] if w["colours"][v] == (1 if w["relation"] == "distinct" else 0)}
    assert q16 == expected16 and q17 == expected17
    if w["relation"] == "distinct":
        assert not q16 & q17
    n16 = 1 + len(q16) + sum(w["B16"])
    n17 = 1 + len(q17) + sum(w["B17"])
    if w["relation"] == "distinct":
        assert w["degrees"] == [n16, n17, data["nonc"] - n16 - n17]
        assert sum(w["degrees"]) == data["nonc"]
        # The sharp two-active refined outside bound.
        assert n16 + n17 <= 22 + len(outside)
    else:
        assert n16 == n17 == w["degrees"][0]
        assert sum(w["degrees"]) == data["nonc"]
    assert all(0 <= d <= 14 for d in w["degrees"])
    for q, bins in ((q16, w["B16"]), (q17, w["B17"])):
        assert len(bins) == 2 and all(0 <= b <= 5 for b in bins)
        assert 1 + len(q) + sum(bins) <= 11 + len(q)


def distinct_profiles_199_62(rec):
    """Exhaustively enumerate endpoint models and collect (passive, t, deficit)."""
    data = support_data(rec)
    assert rec["key"] == "199.62" and len(data["outside"]) == 5
    outside, o16s, o17s = data["outside"], set(data["o16"]), set(data["o17"])
    profiles = collections.Counter()
    examples = {}
    for assigned in itertools.product(range(3), repeat=5):
        colour = dict(zip(outside, assigned))
        q16 = {v for v in o16s if colour[v] == 0}
        q17 = {v for v in o17s if colour[v] == 1}
        assert not q16 & q17
        for t16 in range(11):
            n16 = 1 + len(q16) + t16
            if n16 > 16:
                continue
            for t17 in range(11):
                n17 = 1 + len(q17) + t17
                passive = data["nonc"] - n16 - n17
                if passive not in (15, 16) or n17 > 16:
                    continue
                qsum = len(q16) + len(q17)
                deficit = (10 - t16) + (10 - t17)
                assert n16 + n17 == 22 + qsum - deficit
                assert passive == 20 - qsum + deficit
                key = (passive, qsum, deficit)
                profiles[key] += 1
                examples.setdefault(str(key), dict(colours=colour,
                    Q16=sorted(q16), Q17=sorted(q17), B16=bin_pair(t16),
                    B17=bin_pair(t17), degrees=[n16, n17, passive]))
    assert set(profiles) == {(15, 5, 0), (16, 4, 0), (16, 5, 1)}, profiles
    return profiles, examples


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("records", type=Path)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    records = json.loads(args.records.read_text())
    results = []
    for rec in records:
        d = support_data(rec)
        near = rec["shared_with_17"] >= 10
        item = dict(key=rec["key"], family="near" if near else "far",
                    Z=d["z"], shared16=d["s16"], shared17=d["s17"],
                    extra=d["r"], union=d["union"], subset=d["r"] == 0,
                    forced_by_degree_caps=d["forced_by_degree_caps"],
                    same_cap_witness=d["same_degrees"],
                    distinct_cap_witness=d["distinct_degrees"])
        if near and not d["forced_by_degree_caps"]:
            same = endpoint_witness(d, "same")
            distinct = endpoint_witness(d, "distinct")
            assert same is not None and distinct is not None, rec["key"]
            item["same_endpoint_witness"] = same
            item["distinct_endpoint_witness"] = distinct
        results.append(item)
    near = [r for r in results if r["family"] == "near"]
    far = [r for r in results if r["family"] == "far"]
    assert len(records) == 154 and len(near) == 144 and len(far) == 10
    assert sum(r["subset"] for r in near) == 49
    assert sum(r["forced_by_degree_caps"] for r in near) == 108
    unresolved = [r for r in near if not r["forced_by_degree_caps"]]
    assert len(unresolved) == 36 and all("same_endpoint_witness" in r for r in unresolved)
    rec199 = next(r for r in records if r["key"] == "199.62")
    profiles, examples = distinct_profiles_199_62(rec199)
    d199 = support_data(rec199)
    assert (d199["z"], d199["s16"], d199["s17"], d199["union"]) == (15, 12, 14, 20)
    output = dict(records=results, distinct_199_62_profile_counts={str(k): v for k, v in profiles.items()},
                  distinct_199_62_profile_examples=examples)
    if args.json:
        args.json.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print("records=154 near=144 far=10; near subset-W=49")
    print("near forced by exact degree-cap arithmetic=108; refined local no-large-class witnesses=36")
    print("199.62 distinct-sender endpoint profiles (passive degree, |Q16|+|Q17|, total bin deficit):")
    for key, count in sorted(profiles.items()):
        print(" ", key, "models", count)
    print("All proposed no-large-class endpoint witnesses passed independent checks.")
    print("These local witnesses are arithmetic obstructions, not SAT/global-colouring certificates.")


if __name__ == "__main__":
    main()
