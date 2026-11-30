"""Exact placement census of the 1,024 shape-555 hard cases.

Usage: python3 -u placements_run.py LO HI   (case indices, inclusive LO, exclusive HI)

For each case: enumerate ALL good 3-colourings of K16 on N1(17) agreeing with the row's pinned
edges (k16.enumerate_colourings, exhaustive, no pruning), record raw count, twin-orbit count, the
number of search nodes, and whether every placement is a valid good 3-colouring.  Output: jsonl.
"""
import json
import sys
import time
import hashlib

import lib
import placements as P
from lib import check_good


def run(lo, hi, out_path):
    pos = lib.load_pos()
    allc = list(lib.cases(pos))
    recs = []
    t0 = time.time()
    for k in range(lo, hi):
        shape, a, c, d = allc[k]
        t = time.time()
        v17, pls, stats = P.placements(shape, a, c, d, pos)
        dt = time.time() - t
        norb, nraw = P.twinswap_orbits(shape, a, c, d, pls) if pls else (0, 0)
        loc = {v: j for j, v in enumerate(v17)}
        bad = []
        for i, pl in enumerate(pls):
            msg = check_good(16, {(loc[u], loc[v]): cc for (u, v), cc in pl.items()})
            if msg:
                bad.append(f"{i}:{msg}")
        # every placement must agree with every pinned inside edge (by construction, re-checked)
        for (u, v), g in pos.items():
            if u in loc and v in loc:
                for i, pl in enumerate(pls):
                    if pl[(min(u, v), max(u, v))] != g:
                        bad.append(f"{i}:pin {u},{v}")
        rec = {"case": k, "shape": shape, "A": list(a), "C": list(c), "D": list(d),
               "n17": len(v17), "raw": nraw, "orbits": norb, "nodes": stats.get("nodes"),
               "aborted": bool(stats.get("aborted", False)), "impossible": stats.get("impossible", ""),
               "seconds": round(dt, 3), "invalid": bad[:4], "nbad": len(bad)}
        recs.append(rec)
        if (k - lo) % 32 == 0 or dt > 20:
            print(f"{k} raw={nraw} orbits={norb} nodes={stats.get('nodes')} {dt:.2f}s "
                  f"elapsed={time.time()-t0:.1f}s", flush=True)
    with open(out_path, "a") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    print(f"wrote {len(recs)} records to {out_path}", flush=True)
    print("zeros:", [r["case"] for r in recs if r["raw"] == 0], flush=True)
    print("aborted:", [r["case"] for r in recs if r["aborted"]], flush=True)
    print("invalid placements:", [r["case"] for r in recs if r["nbad"]], flush=True)
    print("sum raw", sum(r["raw"] for r in recs), "sum orbits", sum(r["orbits"] for r in recs), flush=True)
    print("max seconds", max(r["seconds"] for r in recs), "total seconds", round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "shape555.jsonl")
