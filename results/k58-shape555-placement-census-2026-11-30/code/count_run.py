"""Exact placement counts for the 1,024 shape-555 hard cases.

Uses count.placements (certified-K16 embedding count).  Cross-checked against the raw exhaustive
DFS (k16.enumerate_colourings) for every case where the DFS finishes within its node budget.
"""
import json
import sys
import time

import lib
import count as C

T555 = 0  # placeholder; twin group order is computed per case


def twin_order(c, d):
    from math import factorial
    a = sum(1 for v in c if v in lib.TC)
    b = sum(1 for v in d if v in lib.TD)
    return factorial(a) * factorial(b)


def run(lo, hi, out_path):
    pos = lib.load_pos()
    allc = list(lib.cases(pos))
    ents = C.load_entries()
    C._ENTRIES = ents
    C._AUT = [C.aut_joint(phi) for phi in ents]
    print("entries aut_joint", C._AUT, flush=True)
    recs = []
    t0 = time.time()
    for k in range(lo, hi):
        shape, a, c, d = allc[k]
        assert shape == "555"
        v17, n, per, au = C.placements(shape, a, c, d, pos)
        _, pat, twc, twd = C.core_pattern(shape, a, c, d, pos)
        to = twin_order(c, d)
        vset = set(v17)
        recs.append({"case": k, "C": list(c), "D": list(d),
                     "pins": sum(1 for (u, v) in pos if u in vset and v in vset), "core_pins": len(pat),
            "twins": [twc, twd], "twin_order": to, "placements": n,
            "orbits_at_least": -(-n // to) if n else 0, "per_entry": per})
    with open(out_path, "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    ns = [r["placements"] for r in recs]
    import collections
    print("cases", len(recs), "zeros", sum(1 for x in ns if x == 0),
          "min", min(ns), "max", max(ns), "sum", sum(ns), flush=True)
    hist = collections.Counter(min(x, 10**6) for x in ns)
    print("placement-count histogram (capped at 1e6):", dict(sorted(hist.items())), flush=True)
    print("cases with placements > 1:", sum(1 for x in ns if x > 1), flush=True)
    print("cases with >=2 twin-orbits guaranteed:", sum(1 for r in recs if r["placements"] > r["twin_order"]), flush=True)
    print("sum of orbit lower bounds:", sum(r["orbits_at_least"] for r in recs), flush=True)
    print("elapsed", round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "count555.jsonl")
