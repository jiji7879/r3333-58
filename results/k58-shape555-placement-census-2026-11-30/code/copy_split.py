"""Structure of the shape-555 placement sets.

1. For every case: how many placements are isomorphic (as colourings of K16 in colours {0,2,3}) to
   the pinned colouring of N1(16) -- the "copy" class -- and how many lie in the other K16 class.
2. Unit propagation closure ("agreement lemma") on the row's pinned data plus a case's placement,
   counted over the whole 58-vertex instance.
"""
import json
from itertools import combinations

import lib
import count as C
import placements as P

E = lib.EDGES
NING16 = [0] + sorted(lib.MARKED) + sorted(lib.SC) + sorted(lib.SD)     # N1(16): 16 vertices


def n16_colouring(pos):
    """The pinned inside colouring of N1(16) as a dict (u,v)->global colour."""
    out = {}
    for u, v in combinations(NING16, 2):
        out[(u, v)] = pos[(u, v)]
    return out


def copy_split():
    pos = lib.load_pos()
    allc = list(lib.cases(pos))
    ents = C.load_entries()
    C._ENTRIES = ents
    C._AUT = [C.aut_joint(phi) for phi in ents]
    n16 = n16_colouring(pos)
    # which entry is the copy class: count embeddings of the N1(16) pattern into each entry
    pat16 = {(a, b): {0: 0, 2: 1, 3: 2}[c] for (a, b), c in n16.items()}
    which = [C.count_embeddings(pat16, phi) for phi in ents]
    print("N1(16) pattern embeddings into entry 0/1:", which, "aut", C._AUT, flush=True)
    from math import factorial
    recs = []
    for k in range(1024, 2048):
        shape, a, c, d = allc[k]
        v17, pat, twc, twd = C.core_pattern(shape, a, c, d, pos)
        per = []
        for phi in ents:
            s = 0
            for pi in C.PALETTES:
                s += C.count_embeddings({e: pi[cc] for e, cc in pat.items()}, phi)
            per.append(s * factorial(twc) * factorial(twd) / C._AUT[len(per)])
        recs.append({"case": k, "per_entry": [int(x) for x in per], "total": int(sum(per))})
    with open("copy_split.jsonl", "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    only_copy = [r["case"] for r in recs if r["per_entry"][1] and not r["per_entry"][0]]
    mixed = [r["case"] for r in recs if r["per_entry"][1] and r["per_entry"][0]]
    only_other = [r["case"] for r in recs if r["per_entry"][0] and not r["per_entry"][1]]
    print(f"cases whose placements are all copies of N1(16): {len(only_copy)}", flush=True)
    print(f"cases mixing both K16 classes: {len(mixed)}", flush=True)
    print(f"cases with only the other class: {len(only_other)}", flush=True)
    print("mixed count from entry 0 (non-copy placements):", sum(r["per_entry"][0] for r in recs), flush=True)
    print("total copy placements:", sum(r["per_entry"][1] for r in recs), flush=True)
    json.dump({"only_copy": len(only_copy), "mixed": len(mixed), "only_other": len(only_other)},
              open("copy_summary.json", "w"))


if __name__ == "__main__":
    copy_split()
