#!/usr/bin/env python3
"""Explicit order-58 pair-level witness, and an independent checker of the
pair-level predicate.

Model (pair level, as stated in the task):
  * X = B u C u D, |B| = |C| = |D| = 14 (colour-1,-2,-3 arms of the root r);
    A = the 15 arm positions, with the fixed T^- 3-colouring of K15 on it.
  * every x in X carries a word  w_x : A -> {0,1,2,3}  with |M_0| = 5 and each
    M_f (f = 1,2,3) f-independent inside the template;
  * every pair {x,y} carries a colour f with M_f(x) n M_f(y) = empty, and
    f is not the root colour of the arm when x,y lie in the same arm;
  * coverage: every a in A lies in exactly 14 of the M_0 parts
    (equivalently d_0(a) = 1 + 14 = 15 for every arm vertex).
Nothing about triangles inside X is required.

The construction uses only extremal words (one ordinary part empty):
arm B carries one word missing colour f_B != 1, arm C one missing f_C != 2,
arm D one missing f_D != 3, the three M_0 parts partitioning A, and every pair
is coloured by the missing colour of one of its endpoints.
"""
import sys, itertools
from collections import Counter

def load(path):
    toks = open(path).read().split()
    n, k = int(toks[0]), int(toks[1])
    vals = list(map(int, toks[2:2 + n * n]))
    return n, k, [vals[i * n:(i + 1) * n] for i in range(n)]

def words_of(template_path):
    n, k, M = load(template_path)
    col = [[M[i][j] + 1 for j in range(n)] for i in range(n)]   # campaign colours 1,2,3
    adj = {f: [[j for j in range(n) if j != i and col[i][j] == f] for i in range(n)]
           for f in (1, 2, 3)}
    out = []
    for Z in itertools.combinations(range(n), 5):
        Zs = set(Z)
        rest = [v for v in range(n) if v not in Zs]
        assign = {}
        def rec(idx):
            if idx == len(rest):
                w = [0] * n
                for v in Z:
                    w[v] = 0
                for v, f in assign.items():
                    w[v] = f
                out.append(tuple(w))
                return
            v = rest[idx]
            for f in (1, 2, 3):
                if not any(assign.get(u) == f for u in adj[f][v]):
                    assign[v] = f
                    rec(idx + 1)
                    del assign[v]
        rec(0)
    return n, col, out

def mset(w, f):
    return frozenset(a for a in range(len(w)) if w[a] == f)

def missing(w):
    """the ordinary colour absent from w, or None"""
    m = [f for f in (1, 2, 3) if mset(w, f) == frozenset()]
    return m[0] if len(m) == 1 else None

def build(template_path="../../../artifacts/k15_template_Tminus_aut2_m4.col"):
    n, col, ws = words_of(template_path)
    ext = [w for w in ws if missing(w) is not None]
    # arms: index 0 -> B (root colour 1), 1 -> C (root colour 2), 2 -> D (root colour 3)
    root_colour = [1, 2, 3]
    cand = [[w for w in ext if missing(w) != root_colour[i]] for i in range(3)]
    sol = None
    for wB in cand[0]:
        for wC in cand[1]:
            if mset(wB, 0) & mset(wC, 0):
                continue
            for wD in cand[2]:
                if (mset(wB, 0) & mset(wD, 0)) or (mset(wC, 0) & mset(wD, 0)):
                    continue
                sol = (wB, wC, wD)
                break
            if sol:
                break
        if sol:
            break
    return n, col, sol

def check(n, col, words, paircolour, arms, verbose=True):
    """arms: list of three lists of vertex labels; words: dict label -> word;
    paircolour: dict frozenset({x,y}) -> colour."""
    ok = True
    # 1. every word is admissible
    for x, w in words.items():
        assert w.count(0) == 5, (x, "m(x) != 5")
        for f in (1, 2, 3):
            S = [a for a in range(n) if w[a] == f]
            for u, v in itertools.combinations(S, 2):
                if col[u][v] == f:
                    ok = False
                    print("FAIL word independence", x, f, u, v)
    # 2. coverage / d_0
    for a in range(n):
        cnt = sum(1 for w in words.values() if w[a] == 0)
        if cnt != 14:
            ok = False
            print("FAIL coverage at arm position", a, "count", cnt)
    # 3. pairs
    armof = {}
    for i, arm in enumerate(arms):
        for x in arm:
            armof[x] = i
    seen = 0
    for x, y in itertools.combinations(sorted(words), 2):
        f = paircolour[frozenset((x, y))]
        seen += 1
        if armof[x] == armof[y] and f == [1, 2, 3][armof[x]]:
            ok = False
            print("FAIL root colour inside arm", x, y, f)
        if mset(words[x], f) & mset(words[y], f):
            ok = False
            print("FAIL pair disjointness", x, y, "colour", f, mset(words[x], f) & mset(words[y], f))
    if verbose:
        print("checked", seen, "pairs")
    return ok

def main():
    n, col, sol = build()
    if sol is None:
        print("no disjoint extremal triple found")
        return 1
    wB, wC, wD = sol
    print("words chosen:")
    for name, w in (("B", wB), ("C", wC), ("D", wD)):
        print("  %s: %s  M_0=%s missing=%d" % (name, "".join(map(str, w)),
              sorted(mset(w, 0)), missing(w)))
    print("  M_0 parts partition A:", sorted(mset(wB,0) | mset(wC,0) | mset(wD,0)) == list(range(n)),
          " pairwise disjoint:", not (mset(wB,0) & mset(wC,0)) and not (mset(wB,0) & mset(wD,0)) and not (mset(wC,0) & mset(wD,0)))
    # labels: B = 0..13, C = 14..27, D = 28..41 (outside vertices; r=42, A = 43..57 conceptually)
    arms = [list(range(14)), list(range(14, 28)), list(range(28, 42))]
    words = {}
    for arm, w in zip(arms, sol):
        for x in arm:
            words[x] = w
    paircolour = {}
    fmiss = [missing(wB), missing(wC), missing(wD)]
    for x, y in itertools.combinations(range(42), 2):
        i = 0 if x < 14 else (1 if x < 28 else 2)
        j = 0 if y < 14 else (1 if y < 28 else 2)
        f = fmiss[i]
        paircolour[frozenset((x, y))] = f
    ok = check(n, col, words, paircolour, arms)
    print("PAIR LEVEL WITNESS VALID:", ok)
    # diagnostics: what the witness does NOT satisfy
    mono = 0
    for x, y, z in itertools.combinations(range(42), 3):
        c = paircolour[frozenset((x, y))]
        if c == paircolour[frozenset((x, z))] == paircolour[frozenset((y, z))]:
            mono += 1
    print("monochromatic triangles inside X:", mono, "of", 42*41*40//6)
    # triangles with two vertices in A and one in X, and with one in A and two in X
    bad2 = bad1 = badA = 0
    for x in range(42):
        w = words[x]
        for u, v in itertools.combinations(range(n), 2):
            if w[u] == w[v] == col[u][v]:
                bad2 += 1
    for x, y in itertools.combinations(range(42), 2):
        c = paircolour[frozenset((x, y))]
        for a in range(n):
            if words[x][a] == words[y][a] == c:
                bad1 += 1
    print("mono triangles A-A-x:", bad2, " A-x-y:", bad1)
    print("distinct words among the 42:", len(set(map(tuple, words.values()))))
    print("extremal vertices among the 42:", sum(1 for w in words.values() if missing(w) is not None))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
