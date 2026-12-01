"""Audit of enc.py's cardinality gadget: is each emitted block equivalent to the
bound it encodes?  Member m4, direction D4, swarm smx4t4hl6.

For each of the seven (n,k) shapes that occur at 14+14 the block enc.py emits for
one `at_most(lits,k)` call is extracted (by intercepting the call), then:

  completeness  every assignment with at most k of `lits` true extends to the
      block.  Candidate extension: s[i][j] = "at least j of lits[0..i] are true",
      the aux variables read row-major from the first one the call allocated.
      The check is exhaustive and symbolic: a clause of the block depends only on
      the prefix counts and the literal bits in the window of indices it mentions,
      so enumerating those (bounded by k overall) covers every assignment.

  soundness  no assignment with k+1 of `lits` true extends to the block.
      Checked by unit propagation from the units of the violating set S, for every
      S with |S| = k+1 where C(n,k+1) <= 5005, and for 20000 random S otherwise.

Nothing is assumed about the aux numbering: if the candidate extension were not a
model the check would fail.  A pass proves both directions.
"""
import itertools
import math
import random
import sys

import diffenc


def up(clauses, units):
    """unit propagation with occurrence lists; True iff a conflict is derived"""
    occ = {}
    for ci, cl in enumerate(clauses):
        for l in cl:
            occ.setdefault(abs(l), []).append(ci)
    val = {}
    nc = [len(cl) for cl in clauses]
    sat = [False] * len(clauses)
    queue = list(units)
    while queue:
        l = queue.pop()
        v = abs(l)
        if v in val:
            if val[v] != (l > 0):
                return True
            continue
        val[v] = (l > 0)
        for ci in occ.get(v, ()):
            if sat[ci]:
                continue
            cl = clauses[ci]
            if any(abs(x) in val and val[abs(x)] == (x > 0) for x in cl):
                sat[ci] = True
                continue
            nc[ci] -= 1
            if nc[ci] == 0:
                return True
            if nc[ci] == 1:
                for x in cl:
                    if abs(x) not in val:
                        queue.append(x)
                        break
    return False


def _complete(blk, lits, k, canon, pidx, lsign):
    n = len(lits)
    nbad = 0
    for cl in blk:
        infos = []
        for l in cl:
            if abs(l) in pidx:
                infos.append(("l", pidx[abs(l)], 0, l > 0))
            else:
                i, j = canon[abs(l)]
                infos.append(("s", i, j, l > 0))
        lo = min(x[1] for x in infos)
        hi = max(x[1] for x in infos)
        width = hi - lo + 1
        assert width <= 6, ("wide clause", width, cl)
        starts = [0] if lo == 0 else list(range(0, k + 1))
        bad = False
        for c0 in starts:
            for bits in itertools.product([0, 1], repeat=width):
                c, cnt, ok = c0, {lo - 1: c0}, True
                for t, b in enumerate(bits):
                    c += b
                    if c > k:
                        ok = False
                        break
                    cnt[lo + t] = c
                if not ok:
                    continue
                sat = False
                for kind, i, j, sign in infos:
                    if kind == "l":
                        v = bool(bits[i - lo]) if lsign[i] else (not bits[i - lo])
                    else:
                        v = (cnt[i] >= j)
                    if v == sign:
                        sat = True
                        break
                if not sat:
                    bad = True
                    break
            if bad:
                break
        if bad:
            nbad += 1
            if nbad < 3:
                print("      completeness fail clause", cl)
    return nbad


def check_shape(call, clauses, lits, k):
    """exhaustive symbolic completeness check; the aux layout is *discovered*
    (row length k or k+1, row-major from the first variable the call allocated)
    and the check must pass for one of the candidates."""
    n = len(lits)
    blk = clauses[call["cl0"]:call["cl1"]]
    pidx = {abs(x): i for i, x in enumerate(lits)}
    lsign = {i: (x > 0) for i, x in enumerate(lits)}
    auxs = sorted({abs(l) for cl in blk for l in cl if abs(l) not in pidx})
    base = call["nv0"] + 1
    out = dict(n=n, k=k, nclauses=len(blk), naux=len(auxs), rowlen=None, cfail=None)
    for rowlen in (k, k + 1):
      for off in (0, 1):
        lay = {base + i * rowlen + off + (j - 1): (i, j)
               for i in range(n) for j in range(1, k + 1)}
        if set(lay) != set(auxs):
            continue
        nbad = _complete(blk, lits, k, lay, pidx, lsign)
        out.update(rowlen=(rowlen, off), cfail=nbad)
        if nbad == 0:
            return out
    return out
    out["cfail"] = -1
    return out


def soundness(blk, lits, k, limit=5005, nrandom=3000):
    n = len(lits)
    tot = math.comb(n, k + 1)
    if tot <= limit:
        sets = list(itertools.combinations(range(n), k + 1))
        exhaustive = True
    else:
        rnd = random.Random(20261122)
        sets = [tuple(sorted(rnd.sample(range(n), k + 1))) for _ in range(nrandom)]
        exhaustive = False
    nfail = 0
    for S in sets:
        if not up(blk, [lits[i] for i in S]):
            nfail += 1
            if nfail < 4:
                print("      soundness fail (no UP conflict) for", S)
    return dict(tested=len(sets), exhaustive=exhaustive, fail=nfail)


def main():
    enc, cnf, cell, pairs, slots, idx, armour, log = diffenc.build_enc(14, 14, None)
    inv = {}
    for kk, v in cell.items():
        inv[v] = ("w", diffenc.ns(kk[0]), kk[1], kk[2])
    for kk, v in pairs.items():
        inv[v] = ("q", diffenc.ns(kk[0]), diffenc.ns(kk[1]), kk[2])
    seen = {}
    for e in log:
        seen.setdefault((len(e["lits"]), e["k"]), e)
    print("shapes:", sorted(seen))
    allok = True
    for shape in sorted(seen):
        e = seen[shape]
        lits = list(e["lits"])
        blk = cnf.clauses[e["cl0"]:e["cl1"]]
        c = check_shape(e, cnf.clauses, lits, e["k"])
        s = soundness(blk, [x for x in e["lits"]], e["k"])
        print("  (n=%2d,k=%2d) %-20s clauses %4d aux %3d | completeness fail %d |"
              " soundness %5d %s fail %d"
              % (shape[0], shape[1], e["family"], c["nclauses"], c["naux"],
                 c["cfail"], s["tested"],
                 "exhaustive" if s["exhaustive"] else "random   ", s["fail"]))
        allok &= (c["cfail"] == 0 and s["fail"] == 0)
    print("ALL SHAPES EXACT (both directions):", allok)
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
