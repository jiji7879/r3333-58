"""Complete placement *lists* for a shape-555 case (certified-K16 route).

Useful for any closure argument that needs every placement of a case, not just the count.  The
enumeration is the explicit form of the counting identity in count.py: for each of the two K16
catalogue entries, each colour palette, each embedding of the case's pinned core pattern, and each
bijection of the class-2 / class-3 twins onto the remaining neighbours of the image of vertex 0.

    python3 enumset.py CASE        # prints the exact number of distinct placements and a hash

Feasible for every case of the block (the largest, case 1024, has 86,400 placements).
"""
import hashlib
import itertools
import json
import sys
from math import factorial

import lib
import count as C


def enumerate_placements(shape, a, c, d, pos):
    v17, pat0, twc, twd = C.core_pattern(shape, a, c, d, pos)
    loc = {v: i for i, v in enumerate(v17)}
    order = [(i, j) for i in range(16) for j in range(i + 1, 16)]
    tw2 = [loc[v] for v in c if v in lib.TC]
    tw3 = [loc[v] for v in d if v in lib.TD]
    vs = sorted({v for e in pat0 for v in e})
    deg0 = {v: sum(1 for e in pat0 if v in e) for v in vs}
    ordv = sorted(vs, key=lambda v: -deg0[v])
    seen = {}
    for phi in C.load_entries():
        for pi in C.PALETTES:
            inv = [0, 0, 0]
            for i, x in enumerate(pi):
                inv[x] = i
            pat = {e: inv[cc] for e, cc in pat0.items()}
            adj = {v: [] for v in vs}
            for (u, v), cc in pat.items():
                adj[u].append((v, cc))
                adj[v].append((u, cc))
            col2, col3 = inv[1], inv[2]
            def rec(t, img):
                if t == len(ordv):
                    x0 = img[0]
                    used = set(img.values())
                    free2 = [y for y in range(16) if y != x0 and y not in used
                             and phi[(min(x0, y), max(x0, y))] == col2]
                    free3 = [y for y in range(16) if y != x0 and y not in used
                             and phi[(min(x0, y), max(x0, y))] == col3]
                    assert len(free2) == twc and len(free3) == twd, (len(free2), twc, len(free3), twd)
                    for p2 in itertools.permutations(free2):
                        for p3 in itertools.permutations(free3):
                            full = dict(img)
                            for v, y in zip(tw2, p2):
                                full[v] = y
                            for v, y in zip(tw3, p3):
                                full[v] = y
                            col = tuple((0, 2, 3)[pi[phi[(min(full[i], full[j]), max(full[i], full[j]))]]]
                                        for (i, j) in order)
                            if col not in seen:
                                seen[col] = dict(zip([(v17[i], v17[j]) for (i, j) in order], col))
                    return
                u = ordv[t]
                for x in range(16):
                    if any(x == y for y in img.values()):
                        continue
                    ok = True
                    for v, cc in adj[u]:
                        if v in img and phi[(min(x, img[v]), max(x, img[v]))] != cc:
                            ok = False
                            break
                    if ok:
                        img[u] = x
                        rec(t + 1, img)
                        del img[u]
            rec(0, {})
    return list(seen.values())


def main():
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 1100
    pos = lib.load_pos()
    allc = list(lib.cases(pos))
    shape, a, c, d = allc[k]
    pls = enumerate_placements(shape, a, c, d, pos)
    exact = C.placements(shape, a, c, d, pos)[1]
    for pl in pls:
        for (u, v), g in pos.items():
            if u in (0, *a, *c, *d) and v in (0, *a, *c, *d) and (min(u, v), max(u, v)) in pl:
                assert pl[(min(u, v), max(u, v))] == g, "placement violates a pin"
    h = hashlib.sha256(json.dumps(sorted(hash((tuple(sorted(pl.items())))) for pl in pls)).encode()).hexdigest()[:16]
    print(json.dumps({"case": k, "enumerated": len(pls), "count_identity": exact,
                      "agree": len(pls) == exact, "set_hash": h}))


if __name__ == "__main__":
    main()
