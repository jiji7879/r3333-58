#!/usr/bin/env python3
"""Root-normalized, pinned-anchor support encoding for the supplied K58 cases.

Physical edge variables and all auxiliary IDs are identical to pb58w.F.witness.
Root and pinned-link pairwise clauses are replaced by active-neighbour support
clauses.  The root role is normalized modulo the selected template's
colour-preserving automorphism group.  No solver is called here.
"""
from __future__ import annotations
import argparse, collections, hashlib, itertools, json, os, sys, time

ATTACH = os.environ.get("K58_PB_ATTACHMENTS", os.path.abspath(os.path.join(
    os.path.dirname(__file__), "../../../attachments/see-what-you-can-qcx4")))
if ATTACH not in sys.path: sys.path.insert(0, ATTACH)
import pb58c, pb58w
from pb58w import PERMS, T15
PAIRS15 = list(itertools.combinations(range(15), 2))
REPS = {k: tuple(pb58c.orbit_reps(k)) for k in "UT"}
AUT = pb58c.AUT

def ordered_pair(a, b): return (a, b) if a < b else (b, a)

def allocate_witness(f, a, cands, red=0):
    """Exactly pb58w.F.witness's allocation order: 12,315,|cands|*15."""
    sel = {(k, pi): f.new() for k in "UT" for pi in range(6)}
    tc = {(i, j, c): f.new() for i, j in PAIRS15 for c in range(3)}
    y = {(v, i): f.new() for v in cands for i in range(15)}
    return sel, tc, y

def emit_shared_witness(f, a, cands, sel, tc, y, red=0, others=(1, 2, 3),
                        skip_pair=None):
    """Original clauses except physical pairs for which skip_pair is true."""
    if skip_pair is None: skip_pair = lambda v, w: False
    f.cl.append(list(sel.values()))
    f.cl += [[-x, -z] for x, z in itertools.combinations(sel.values(), 2)]
    for (k, pi), s in sel.items():
        for i, j in PAIRS15:
            f.cl.append([-s, tc[i, j, PERMS[pi][T15[k][i][j]]]])
    for i, j in PAIRS15:
        f.cl += [[-tc[i, j, c1], -tc[i, j, c2]]
                 for c1, c2 in itertools.combinations(range(3), 2)]
    for v in cands:
        r = f.e(a, v, red)
        for i in range(15): f.cl.append([-y[v, i], r])
        f.cl.append([-r] + [y[v, i] for i in range(15)])
        f.cl += [[-y[v, i], -y[v, j]] for i, j in PAIRS15]
    for i in range(15):
        f.cl.append([y[v, i] for v in cands])
        f.cl += [[-y[v, i], -y[w, i]] for v, w in itertools.combinations(cands, 2)]
    for i, j in PAIRS15:
        for v in cands:
            for w in cands:
                if v == w or skip_pair(v, w): continue
                for c in range(3):
                    f.cl.append([-y[v, i], -y[w, j], -tc[i, j, c],
                                 f.e(v, w, others[c])])

def compact_witness(f, a, cands, pinned_link, pinned_color, red=0,
                    others=(1, 2, 3), return_metadata=False):
    """Red-link chart with root-orbit normalization and anchor support.

    pinned_link is centre 1's 14 outer laid-out vertices.  pinned_color[u,v]
    gives every fixed actual colour incident to 0 or inside pinned_link.
    """
    assert cands[0] == 0 and len(cands) == 43 and len(set(cands)) == 43
    assert len(pinned_link) == 14 and 0 not in pinned_link
    assert all(v in cands for v in pinned_link)
    assert red == 0 and tuple(others) == (1, 2, 3)
    before, old_top = len(f.cl), f.top
    sel, tc, y = allocate_witness(f, a, cands, red)
    replaced = lambda v, w: v == 0 or w == 0 or (v in pinned_link and w in pinned_link)
    emit_shared_witness(f, a, cands, sel, tc, y, red, others, replaced)
    shared_end = len(f.cl)
    orbit_guards = 0
    for (k, pi), s in sel.items():
        for i in range(15):
            if i not in REPS[k]:
                f.cl.append([-s, -y[0, i]])
                orbit_guards += 1
    root_support = 0
    for x in cands[1:]:
        q = pinned_color[ordered_pair(0, x)]
        assert q in others
        for k in "UT":
            for pi in range(6):
                s = sel[k, pi]
                for i in REPS[k]:
                    support = [y[x, j] for j in range(15) if j != i and
                               PERMS[pi][T15[k][i][j]] + 1 == q]
                    assert len(support) in (4, 5)
                    f.cl.append([-y[0, i], -f.e(a, x, red), -s] + support)
                    root_support += 1
    pinned_support = 0
    for v in pinned_link:
        for w in pinned_link:
            if v == w: continue
            q = pinned_color[ordered_pair(v, w)]
            assert q in others
            for i in range(15):
                for k in "UT":
                    for pi in range(6):
                        support = [y[w, j] for j in range(15) if j != i and
                                   PERMS[pi][T15[k][i][j]] + 1 == q]
                        assert len(support) in (4, 5)
                        f.cl.append([-y[v, i], -f.e(a, w, red),
                                     -sel[k, pi]] + support)
                        pinned_support += 1
    if return_metadata:
        counts = collections.Counter(map(len, f.cl[before:]))
        return sel, tc, y, {
            "clauses": len(f.cl) - before, "variables": f.top - old_top,
            "aux_interval": [old_top + 1, f.top],
            "shared_before_guards": shared_end - before,
            "orbit_guards": orbit_guards, "root_support": root_support,
            "pinned_support": pinned_support,
            "clause_lengths": dict(sorted(counts.items()))}
    return sel

def case_data(rootkind, case):
    k, pi, i0 = case
    A = list(range(1, 16))
    cells = [A, list(range(16, 30)), list(range(30, 44)), list(range(44, 58))]
    m, nxt, place = T15[k], {1: 0, 2: 0, 3: 0}, {i0: 0}
    for j in range(15):
        if j == i0: continue
        c = PERMS[pi][m[i0][j]] + 1
        place[j] = cells[c][nxt[c]]; nxt[c] += 1
    assert sorted(nxt.values()) == [4, 5, 5]
    pinned_link = {place[j] for j in range(15) if j != i0}
    assert len(pinned_link) == 14
    outside = [0] + [w for X in cells[1:] for w in X]
    pinned_color = {}
    for x in outside[1:]:
        ci = next(ci for ci, X in enumerate(cells) if x in X)
        pinned_color[ordered_pair(0, x)] = ci
    for i, j in PAIRS15:
        if i0 not in (i, j):
            pinned_color[ordered_pair(place[i], place[j])] = PERMS[pi][m[i][j]] + 1
    return A, cells, outside, pinned_link, pinned_color

def build_compact(rootkind, case, nwit):
    """Build a supplied case, changing only its requested witness blocks."""
    assert 0 <= nwit <= 14
    k, pi, i0 = case
    f = pb58w.F(58); f.base()
    A, cells, outside, pinned_link, pinned_color = case_data(rootkind, case)
    for ci, X in enumerate(cells):
        for x in X: f.cl.append([f.e(0, x, ci)])
    t = T15[rootkind]
    for i, j in PAIRS15: f.cl.append([f.e(1 + i, 1 + j, t[i][j] + 1)])
    for x in range(58):
        for c in range(4):
            f.card([f.e(x, u, c) for u in range(58) if u != x], hi=15 if c == 0 else 14)
    for p in A:
        for X in cells[1:]: f.card([f.e(p, w, 0) for w in X], lo=4, hi=5)
    for X in cells[1:]:
        for p in X:
            f.card([f.e(p, w, 0) for w in X if w != p], lo=3, hi=5)
            for Y in cells[1:]:
                if Y is not X: f.card([f.e(p, w, 0) for w in Y], hi=5)
    for X in cells[1:]:
        for w in X:
            f.cl.append([f.e(1, w, 0)] if w in pinned_link else [-f.e(1, w, 0)])
    m, nxt, place = T15[k], {1: 0, 2: 0, 3: 0}, {i0: 0}
    for j in range(15):
        if j == i0: continue
        c = PERMS[pi][m[i0][j]] + 1
        place[j] = cells[c][nxt[c]]; nxt[c] += 1
    assert pinned_link == {place[j] for j in range(15) if j != i0}
    for i, j in PAIRS15:
        if i0 not in (i, j):
            f.cl.append([f.e(place[i], place[j], PERMS[pi][m[i][j]] + 1)])
    base_clauses, base_top = len(f.cl), f.top
    metadata = [compact_witness(f, a, outside, pinned_link, pinned_color,
                                return_metadata=True)[-1]
                for a in A[1:1 + nwit]]
    f.case_metadata = {"rootkind": rootkind, "case": list(case), "nwit": nwit,
        "base_clauses": base_clauses, "base_top": base_top, "witnesses": metadata,
        "clauses": len(f.cl), "variables": f.top}
    return f

def cnf_bytes(f):
    out = [f"p cnf {f.top} {len(f.cl)}\n".encode()]
    out.extend((" ".join(map(str, cl)) + " 0\n").encode() for cl in f.cl)
    return b"".join(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rootkind", choices=list("UT"), default="U")
    ap.add_argument("--kind", choices=list("UT"), default="U")
    ap.add_argument("--palette", type=int, default=0)
    ap.add_argument("--position", type=int, default=0)
    ap.add_argument("--nwit", type=int, default=1)
    ap.add_argument("--write")
    args = ap.parse_args()
    case = (args.kind, args.palette, args.position)
    assert case in pb58c.cases()
    t0 = time.monotonic(); f = build_compact(args.rootkind, case, args.nwit)
    print(json.dumps(f.case_metadata, sort_keys=True))
    print(json.dumps({"build_seconds": time.monotonic() - t0}))
    if args.write:
        payload = cnf_bytes(f)
        with open(args.write, "wb") as h: h.write(payload)
        print(json.dumps({"path": args.write, "bytes": len(payload),
                          "sha256": hashlib.sha256(payload).hexdigest()}))
if __name__ == "__main__": main()
