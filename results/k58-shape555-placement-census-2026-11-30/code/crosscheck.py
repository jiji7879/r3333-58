"""Cross-check: exact counting (certified K16 route) vs raw exhaustive DFS (no catalogue).

For each selected case the raw DFS enumerates every good 3-colouring of K16 on N1(17) that agrees
with the row pins.  If it finishes within its node budget the two numbers must agree exactly.
Runs on 4 processes.
"""
import json
import sys
import time
from multiprocessing import Pool

import lib
import count as C
import placements as P
from k16 import enumerate_colourings

POS = None
ALLC = None


def init():
    global POS, ALLC
    POS = lib.load_pos()
    ALLC = list(lib.cases(POS))


def check(k, cap=4_000_000):
    shape, a, c, d = ALLC[k]
    v17, forced, prob = P.pinned_inside(shape, a, c, d, POS)
    if prob:
        return {"case": k, "dfs": 0, "exact": None, "status": "impossible:" + prob}
    try:
        cols, stats = enumerate_colourings(16, forced, keep_max=None, node_cap=cap, count_only=True)
    except RuntimeError:
        return {"case": k, "dfs": None, "exact": None, "status": "cap", "nodes": cap}
    if stats.get("aborted"):
        return {"case": k, "dfs": None, "exact": None, "status": "cap", "nodes": stats["nodes"]}
    v17b, n, per, au = C.placements(shape, a, c, d, POS)
    return {"case": k, "dfs": len(cols), "exact": n, "status": "agree" if len(cols) == n else "MISMATCH",
            "nodes": stats["nodes"]}


def main():
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    ks = list(range(lo, hi))
    t0 = time.time()
    out = []
    with Pool(4, initializer=init) as pool:
        for r in pool.imap_unordered(check, ks):
            out.append(r)
            if len(out) % 20 == 0:
                print(len(out), r, f"{time.time()-t0:.0f}s", flush=True)
    bad = [r for r in out if r["status"] == "MISMATCH"]
    done = [r for r in out if r["status"] == "agree"]
    cap = [r for r in out if r["status"] == "cap"]
    print(f"checked {len(out)}: agree {len(done)}, cap {len(cap)}, mismatches {len(bad)}", flush=True)
    if bad:
        print("MISMATCHES:", bad[:10], flush=True)
    with open(f"crosscheck_{lo}_{hi}.jsonl", "w") as f:
        for r in out:
            f.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main()
