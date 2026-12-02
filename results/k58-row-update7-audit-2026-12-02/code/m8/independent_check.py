#!/usr/bin/env python3
"""Separately coded verifier for near_core_arithmetic.json (stdlib only)."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

Z16 = {0, 1, 3, 6, 7, 12, *range(30, 35), *range(44, 49)}
Z17 = {0, 1, 3, 6, 7, 12, 32, 34, 35, 36, 37, 44, 45, 47, 48, 49}


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def cap_model_exists(total, caps):
    # Deliberately exhaustive, rather than using near_core_audit.allocate.
    return any(sum(ds) == total and max(ds) <= 14
               for ds in itertools.product(*(range(c + 1) for c in caps)))


def verify_witness(rec, w):
    z18 = {0, *rec["A"], *rec["C"], *rec["D"]}
    o16, o17 = Z16 - z18, Z17 - z18
    outside = (Z16 | Z17) - z18
    colours = {int(v): c for v, c in w["colours"].items()}
    assert set(colours) == outside and set(colours.values()) <= {0, 1, 2}
    relation = w["relation"]
    q16 = {v for v in o16 if colours[v] == 0}
    active17 = 1 if relation == "distinct" else 0
    q17 = {v for v in o17 if colours[v] == active17}
    assert q16 == set(w["Q16"]) and q17 == set(w["Q17"])
    if relation == "distinct":
        assert q16.isdisjoint(q17)
    for q, bins in ((q16, w["B16"]), (q17, w["B17"])):
        assert len(bins) == 2 and all(type(b) is int and 0 <= b <= 5 for b in bins)
    n16 = 1 + len(q16) + sum(w["B16"])
    n17 = 1 + len(q17) + sum(w["B17"])
    degrees = w["degrees"]
    assert sum(degrees) == 57 - len(z18) and max(degrees) <= 14 and min(degrees) >= 0
    if relation == "same":
        assert degrees[0] == n16 == n17
    else:
        assert degrees == [n16, n17, 57 - len(z18) - n16 - n17]
        assert n16 + n17 <= 22 + len(outside)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("records", type=Path)
    ap.add_argument("results", type=Path)
    ap.add_argument("--row", type=Path)
    args = ap.parse_args()
    records = json.loads(args.records.read_text())
    results = json.loads(args.results.read_text())["records"]
    assert len(records) == len(results) == 154
    for rec, saved in zip(records, results):
        assert rec["key"] == saved["key"]
        z18 = {0, *rec["A"], *rec["C"], *rec["D"]}
        total = 57 - len(z18)
        s16, s17 = len(z18 & Z16), len(z18 & Z17)
        same = cap_model_exists(total, [min(16, 27 - s16, 27 - s17), 16, 16])
        distinct = cap_model_exists(total, [min(16, 27 - s16), min(16, 27 - s17), 16])
        assert saved["forced_by_degree_caps"] == (not same and not distinct)
        assert saved["same_cap_witness"] is not None if same else saved["same_cap_witness"] is None
        assert saved["distinct_cap_witness"] is not None if distinct else saved["distinct_cap_witness"] is None
        for relation in ("same", "distinct"):
            key = relation + "_endpoint_witness"
            if key in saved:
                assert rec["shared_with_17"] >= 10
                verify_witness(rec, saved[key])
    near = [x for x in results if x["family"] == "near"]
    assert len(near) == 144
    assert sum(x["subset"] for x in near) == 49
    assert sum(x["forced_by_degree_caps"] for x in near) == 108
    exceptions = [x for x in near if not x["forced_by_degree_caps"]]
    assert len(exceptions) == 36
    assert all("same_endpoint_witness" in x and "distinct_endpoint_witness" in x for x in exceptions)
    assert sha256(args.records) == "b11e0ebfd9a402aa7e37e735a7e41ab20310d27f00fa96cbabe3d9c5e0bb9e31"
    if args.row:
        assert sha256(args.row) == "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
    print("PASS: independently exhaustive cap feasibility for all 154 records")
    print("PASS: all 72 saved no-large-class endpoint witnesses (36 near x 2 relations)")
    print("PASS: counts 144 near / 10 far / 49 subset-W / 108 cap-forced / 36 exceptions")
    print("PASS: input record hash" + (" and frozen-row hash" if args.row else ""))


if __name__ == "__main__":
    main()
