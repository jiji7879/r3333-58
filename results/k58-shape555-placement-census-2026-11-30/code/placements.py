"""Exact placement sets for the shape-555 hard cases (and any case of the split).

For a case the row pins the colouring of a subset of the 120 edges inside vertex 17's colour-1
neighbourhood N1(17) (16 vertices for shape 555).  Since every vertex of N1(17) is a colour-1
neighbour of 17, no inside edge has colour 1, so the inside colouring is a good 3-colouring of K16
in the colours {0,2,3}.  k16.enumerate_colourings enumerates *all* such completions of the pinned
data with no pruning, so the placement set it returns is exact whether or not any catalogue is used.

Colour map used locally: local 0 -> global 0, local 1 -> global 2, local 2 -> global 3.
"""
import itertools
import json
import sys
from pathlib import Path

import lib
from k16 import enumerate_colourings

CMAP = {0: 0, 2: 1, 3: 2}


def pinned_inside(shape, a, c, d, pos):
    """Return (V17, forced local colours, problem string or None)."""
    v17 = [0] + list(a) + list(c) + list(d)
    assert len(v17) == len(set(v17)), "case vertices not distinct"
    if shape == "555":
        assert len(v17) == 16, (shape, len(v17))
    loc = {v: i for i, v in enumerate(v17)}
    forced = {}
    for x, y in ((v17[i], v17[j]) for i in range(len(v17)) for j in range(i + 1, len(v17))):
        key = (min(x, y), max(x, y))
        if key in pos:
            g = pos[key]
            if g == 1:
                return v17, None, f"pinned colour 1 inside N1(17) on {key}"
            forced[(loc[x], loc[y])] = CMAP[g]
    return v17, forced, None


def placements(shape, a, c, d, pos, keep_max=None, node_cap=None):
    v17, forced, prob = pinned_inside(shape, a, c, d, pos)
    if prob:
        return v17, [], {"impossible": prob, "nodes": 0, "leaves": 0}
    cols, stats = enumerate_colourings(len(v17), forced, keep_max=keep_max, node_cap=node_cap)
    out = []
    for col in cols:
        out.append({(v17[i], v17[j]): (0, 2, 3)[cc] for (i, j), cc in col.items()})
    out.sort(key=lambda t: sorted(t.items()))
    return v17, out, stats


def twinswap_orbits(shape, a, c, d, pls):
    """Orbits of a placement list under the twin group T = S(class-2 twins) x S(class-3 twins).

    Twin groups of the row formula: class 1 {17..29} (not in N1(17)), class 2 {35..43}, class 3
    {49..57}.  Inside a case only the leading k-j twins of each class occur (canonical form), and
    those are interchangeable with each other in the row.  T is the *direct product* of the
    symmetric group on the class-2 twins present and the symmetric group on the class-3 twins
    present, so the orbit function must permute each group independently (an earlier version
    permuted the union of the two sets, which is not a group action of the row's symmetry).
    """
    tw2 = sorted(v for v in c if v in lib.TC)
    tw3 = sorted(v for v in d if v in lib.TD)
    perms2 = list(itertools.permutations(tw2))
    perms3 = list(itertools.permutations(tw3))
    maps = [dict(list(zip(tw2, p2)) + list(zip(tw3, p3))) for p2 in perms2 for p3 in perms3]
    best = {}
    for pl in pls:
        key = min(__key({(min(m.get(x, x), m.get(y, y)), max(m.get(x, x), m.get(y, y))): cc
                         for (x, y), cc in pl.items()}) for m in maps)
        best[key] = best.get(key, 0) + 1
    return len(best), len(pls)


def __key(pl):
    return json.dumps(sorted((f"{x},{y}", cc) for (x, y), cc in pl.items()))


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "check"
    pos = lib.load_pos()
    allc = list(lib.cases(pos))
    if which == "check":
        targets = [int(t) for t in sys.argv[2:]] or [1100, 1500, 1531, 1900]
        place = json.loads((lib.REPO / "research/k58-row-00457a253b04/K58-row-update-3/tools/placements.json").read_text())
        for k in targets:
            shape, a, c, d = allc[k]
            v17, pls, stats = placements(shape, a, c, d, pos)
            norb, nraw = twinswap_orbits(shape, a, c, d, pls)
            ref = place.get(str(k))
            cmp = ""
            if ref:
                given = [{tuple(sorted(map(int, e.split(",")))): cc for e, cc in p.items()} for p in ref["placements"]] \
                    if isinstance(ref["placements"][0], dict) else None
                cmp = f"  supplied: {len(ref['placements'])} placement(s)"
            print(f"case {k:5d} shape {shape} A={a} C={c} D={d}: raw {nraw}, twin-orbits {norb}, "
                  f"nodes {stats.get('nodes')}, aborted {stats.get('aborted', False)}{cmp}")
    elif which == "block555":
        lo = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
        hi = int(sys.argv[3]) if len(sys.argv) > 3 else 2048
        out = []
        for k in range(lo, hi):
            shape, a, c, d = allc[k]
            assert shape == "555", (k, shape)
            v17, pls, stats = placements(shape, a, c, d, pos)
            norb, nraw = twinswap_orbits(shape, a, c, d, pls)
            out.append({"case": k, "A": list(a), "C": list(c), "D": list(d),
                        "raw": nraw, "orbits": norb, "nodes": stats.get("nodes"),
                        "aborted": stats.get("aborted", False),
                        "impossible": stats.get("impossible", "")})
            if k % 16 == 0:
                print(k, nraw, norb, stats.get("nodes"), flush=True)
        Path("shape555_exact.json").write_text(json.dumps(out, indent=0))
        print("zeros:", sum(1 for r in out if r["raw"] == 0), "of", len(out))


if __name__ == "__main__":
    import io
    import contextlib
    buf = io.StringIO()
    main()
