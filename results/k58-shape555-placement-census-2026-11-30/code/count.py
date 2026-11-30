"""Exact count of placements for a shape-555 case, via the certified K16 catalogue.

Every good 3-colouring of K16 (colours {0,2,3}) is a vertex relabelling of one of the two
catalogue entries up to a colour permutation -- that is the *certified* K16 completeness result
(results/k58-placement-census-2026-11-30: 388 triangle-free 5-regular graphs, exactly 1 admits a
complement split, 72 splits, exactly 2 vertex+colour classes).  This module uses that classification
to count placements exactly with a small embedding count instead of a raw search, and the raw search
in k16.py / placements.py is used to cross-check the counts on the cases it can finish.

Counting identity.  Let phi be a catalogue colouring on 16 labelled vertices and let pi be a colour
permutation.  Restricting the pins of a case to the "core" vertices (0, the five class-0 vertices,
and the specials of classes 2 and 3 -- the only vertices incident with pinned inside edges) gives a
coloured pattern P.  The twins of classes 2 and 3 carry no pinned inside edge at all, so a placement
is exactly (an embedding of P into phi with palette pi) + (a bijection of the class-2 twins onto the
remaining colour-2 neighbours of the image of 0) + (the same for class 3).  Hence

    count_i(case) = (sum over palettes pi of emb(P, phi_i, pi)) * (5-|SC cap C|)! * (5-|SD cap D|)!

and the number of *placements* (distinct complete inside colourings) is

    |placements| = sum_i count_i(case) / |Aut_joint(phi_i)|,

because the map (sigma, pi) -> pi o phi_i o sigma^-1 is |Aut_joint(phi_i)|-to-one onto its image and
the images of the two non-isomorphic classes are disjoint.
"""
import itertools
import json
import sys

import lib

PALETTES = list(itertools.permutations(range(3)))       # local colour permutations


def load_entries():
    ents = lib.decode_mc(lib.CAT / "r333_16.mc", 16)
    out = []
    for n, col in ents:
        assert n == 16
        # file colours 0,1,2 -> local colours 0,1,2 (local 0,1,2 = row colours 0,2,3)
        out.append({(min(a, b), max(a, b)): c for (a, b), c in col.items()})
    return out


def good(phi):
    return lib.check_good(16, {(i, j): c for (i, j), c in phi.items()})


def count_embeddings(pat, phi, order=None, cap=None):
    """Number of injective maps mu: V(pat) -> V(phi) with phi[mu(u),mu(v)] == pat[u,v] for all pat edges."""
    vs = sorted({v for e in pat for v in e})
    deg = {v: sum(1 for e in pat if v in e) for v in vs}
    if order is None:
        order = sorted(vs, key=lambda v: -deg[v])
    adj = {v: [] for v in vs}
    for (u, v), c in pat.items():
        adj[u].append((v, c))
        adj[v].append((u, c))
    img = {}
    used = set()
    total = 0
    n = 16

    def rec(t):
        nonlocal total
        if t == len(order):
            total += 1
            return
        u = order[t]
        for x in range(n):
            if x in used:
                continue
            ok = True
            for v, c in adj[u]:
                if v in img and phi[(min(x, img[v]), max(x, img[v]))] != c:
                    ok = False
                    break
            if ok:
                img[u] = x
                used.add(x)
                rec(t + 1)
                del img[u]
                used.discard(x)

    rec(0)
    return total


def aut_joint(phi):
    """#{(tau, pi) in S16 x S3 : pi o phi o tau^-1 == phi}."""
    tot = 0
    for pi in PALETTES:
        pat = {e: pi[c] for e, c in phi.items()}
        pat = {e: c for e, c in pat.items()}
        # tau with phi o tau^-1 = pi o phi  <=>  phi[tau.u, tau.v] = pi[phi[u,v]]
        # i.e. tau is an embedding of (phi with colours pi o phi) into phi: relabel pattern colours
        pat2 = {e: c for e, c in phi.items()}
        # we need phi[tau u, tau v] = PALETTE[c] definition above; use direct: count tau with
        # for all e: phi[tau e] == pi[phi[e]]  -> pattern colour of e is pi[phi[e]]
        pat2 = {e: pi[c] for e, c in phi.items()}
        tot += count_embeddings(pat2, phi)
    return tot


def core_pattern(shape, a, c, d, pos):
    v17 = [0] + list(a) + list(c) + list(d)
    loc = {v: i for i, v in enumerate(v17)}
    core = {0} | {loc[v] for v in a} | {loc[v] for v in c if v in lib.SC} | {loc[v] for v in d if v in lib.SD}
    pat = {}
    for (u, v), g in pos.items():
        if u in loc and v in loc:
            lu, lv = loc[u], loc[v]
            if lu in core and lv in core:
                assert g in (0, 2, 3), g
                pat[(min(lu, lv), max(lu, lv))] = {0: 0, 2: 1, 3: 2}[g]
            else:
                # a pinned inside edge touches a twin.  The only such pins in this row are the
                # root edges (0, twin), and all twins of one class carry the same colour to the
                # root, so the constraint is exactly "the twins occupy the remaining colour-c
                # neighbours of the image of 0", which the factorial factor below encodes.
                c_other = lu if lu in core else lv
                tw = lv if lu in core else lu
                want = 2 if v17[tw] in lib.C2 else 3
                assert v17[c_other] == 0 and g == want, f"unexpected twin pin {(u, v)} = {g}"
    twc = 5 - sum(1 for v in c if v in lib.SC)
    twd = 5 - sum(1 for v in d if v in lib.SD)
    return v17, pat, twc, twd


import math

_ENTRIES = None
_AUT = None


def placements(shape, a, c, d, pos):
    global _ENTRIES, _AUT
    if _ENTRIES is None:
        _ENTRIES = load_entries()
        _AUT = [aut_joint(phi) for phi in _ENTRIES]
    v17, pat, twc, twd = core_pattern(shape, a, c, d, pos)
    tot = 0
    per = []
    for phi, au in zip(_ENTRIES, _AUT):
        s = 0
        for pi in PALETTES:
            pp = {e: pi[cc] for e, cc in pat.items()}
            s += count_embeddings(pp, phi)
        per.append(s)
        tot += s * math.factorial(twc) * math.factorial(twd) / au
    if abs(tot - round(tot)) > 1e-9:
        raise SystemExit(f"non-integer count {tot} for case {a},{c},{d}")
    return v17, int(round(tot)), per, _AUT


def main():
    pos = lib.load_pos()
    allc = list(lib.cases(pos))
    print("aut_joint of the two K16 entries:", [aut_joint(phi) for phi in load_entries()], flush=True)
    for k in [1500, 1531, 1900, 1100, 2047, 1024]:
        shape, a, c, d = allc[k]
        v17, n, per, au = placements(shape, a, c, d, pos)
        print(f"case {k} shape {shape} C={c} D={d}: exact placements {n}  per-entry {per} aut {au}", flush=True)


if __name__ == "__main__":
    main()
