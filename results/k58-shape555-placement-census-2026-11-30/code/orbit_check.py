"""Direct orbit count for selected cases: canonical form under the product twin group.

For a case with n placements and twin group T = S_a x S_b, compute the exact number of orbits by
brute-force canonicalisation (minimum over all |T| images of the placement, as a tuple of the 120
inside edge colours).  This bypasses Lemma B entirely and is feasible whenever n*|T| is small.
"""
import itertools
import json
import sys

import lib
import count as C
import enumset


def canonical_set(pls, tw2, tw3):
    maps = [dict(list(zip(tw2, p2)) + list(zip(tw3, p3)))
            for p2 in itertools.permutations(tw2) for p3 in itertools.permutations(tw3)]
    order = None
    seen = {}
    for pl in pls:
        keys = []
        for m in maps:
            mp = {(min(m.get(u, u), m.get(v, v)), max(m.get(u, u), m.get(v, v))): cc for (u, v), cc in pl.items()}
            if order is None:
                order = sorted(mp)
            keys.append(tuple(mp[e] for e in order))
        seen[min(keys)] = True
    return len(seen)


def run(k):
    pos = lib.load_pos()
    allc = list(lib.cases(pos))
    shape, a, c, d = allc[k]
    pls = enumset.enumerate_placements(shape, a, c, d, pos)
    tw2 = sorted(v for v in c if v in lib.TC)
    tw3 = sorted(v for v in d if v in lib.TD)
    from math import factorial
    expected = len(pls) // (factorial(len(tw2)) * factorial(len(tw3)))
    got = canonical_set(pls, tw2, tw3)
    return {"case": k, "placements": len(pls), "group_order": factorial(len(tw2)) * factorial(len(tw3)),
            "orbits_by_canonical_form": got, "placements_over_group": expected, "agree": got == expected}


if __name__ == "__main__":
    ks = [int(x) for x in sys.argv[1:]]
    out = [run(k) for k in ks]
    for r in out:
        print(json.dumps(r), flush=True)
    json.dump(out, open("orbit_check.json", "w"), indent=1)
    print("all agree:", all(r["agree"] for r in out))
