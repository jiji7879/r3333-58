#!/usr/bin/env python3
"""Verification script for the SITE LEMMA (m1, swarm smx9keh5x).

Setting (cap-7 world = uniform branch of the K58 project):
  G = red graph of a good 4-colouring of K_58, red degree 15 everywhere,
  degree 14 in each of the three nonred colours, and every red codegree
  q(x,y) = |R(x) & R(y)| <= 7  (q(u,v)=0 automatically when uv is red).

The site lemma.  Let q(u,v) = 7, H = R(u) & R(v) (|H| = 7), let
x be a vertex outside R(u) U R(v) U {u,v}, and put S = R(x) & H, h = |S|.
Then, with N = {y : y red to none of u,v,x, y not in {u,v,x}} and
a_y = |R(y) & S|:

   (I1)  sum_{y in N} a_y            = 12 h
   (I2)  sum_{y in N} C(a_y,2)       = sum_{{s,s'} subset S} (q(s,s') - 3)
   (I3)  |N|                         = 17 + q(u,x) + q(v,x) - h
   (I4)  f(|N|, 12h) <= sum_{{s,s'} subset S} (q(s,s') - 3)

where f(n,m) = min { sum_i C(a_i,2) : a_i >= 0 integers, sum a_i = m }.

I1-I3 are exact double-counting identities valid in *every* triangle-free
graph (they are checked below on explicit graphs).  I4 is convexity.
The cap q <= 7 then gives h <= 4 and, for h = 4, the trade-off

   (T)   D + 3 <= alpha + beta <= 6 ,  D = sum_{{s,s'} subset S} (7 - q(s,s'))

with alpha = q(u,x) - 4, beta = q(v,x) - 4 in [0,3]; in particular
q(u,x) + q(v,x) >= 11 and D <= 3.

Run:  python3 verify_site_lemma.py
"""
import itertools as it
import random
from math import comb


# ---------------------------------------------------------------- part A ----
def f(n, m):
    """min sum C(a_i,2) over n nonnegative integers with sum m (convexity)."""
    if n <= 0:
        return 0 if m == 0 else float('inf')
    q, r = divmod(m, n)
    return (n - r) * comb(q, 2) + r * comb(q + 1, 2)


def f_brute(n, m):
    """brute force f for tiny n (sanity check of the closed form)."""
    best = None
    def rec(i, left, acc):
        nonlocal best
        if i == n - 1:
            v = acc + comb(left, 2)
            best = v if best is None else min(best, v)
            return
        for a in range(left + 1):
            rec(i + 1, left - a, acc + comb(a, 2))
    rec(0, m, 0)
    return best


def part_A():
    print("== A1. closed form for f, against brute force ==")
    bad = 0
    for n in range(1, 7):
        for m in range(0, 13):
            if f(n, m) != f_brute(n, m):
                bad += 1
                print("  MISMATCH", n, m, f(n, m), f_brute(n, m))
    print("  closed form agrees with brute force on n<=6, m<=12:", bad == 0)

    print("== A2. the lemma reproduces the C1 triple bound (h <= 4) ==")
    print("  for a red-independent triple with h common neighbours: |N| <= 31-h,")
    print("  12h incidences, upper bound 4*C(h,2) on sum C(a_y,2).")
    ok = True
    for h in range(1, 8):
        n_max = 31 - h
        lhs = f(n_max, 12 * h)
        rhs = 4 * comb(h, 2)
        verdict = "OK " if lhs <= rhs else "FAIL"
        if h >= 5 and lhs <= rhs:
            ok = False
        print(f"  h={h}: f({n_max},{12*h}) = {lhs:4d}  vs 4*C({h},2) = {rhs:4d}   {verdict}")
    print("  h=5,6,7 all fail (so h<=4):", ok)

    print("== A3. h = 4 (a site red to four marks): the trade-off table ==")
    print("  n = 21+alpha+beta, 24-D = sum(q-3), need f(n,48) <= 24-D")
    print("  alpha+beta  n   f(n,48)    D-bound   (D = sum of (7-q) over the 6 pairs)")
    for s in range(0, 7):
        n = 21 + s
        fs = f(n, 48)
        print(f"     {s:2d}      {n:2d}    {fs:4d}      D <= {24-fs}")
    print("  => D + 3 <= alpha+beta <= 6, hence q(u,x)+q(v,x) >= 11 and D <= 3")

    print("== A4. h = 3 (a site red to three marks) -- CORRECTED ==")
    for s in range(0, 9):
        n = 20 + s
        fs = f(n, 36)
        print(f"     alpha+beta={s:2d}  n={n:2d}  f(n,36)={fs:3d}   sum_3 q >= 9+f = {9+fs:2d}"
              f"  (max 21)  {'ok' if fs <= 12 else 'IMPOSSIBLE since sum_3 q <= 21'}")
    print("  => alpha+beta >= 4, i.e. q(u,x)+q(v,x) = 6+(alpha+beta) >= 10 (NOT 14).")
    print("  => at least one of q(u,x),q(v,x) is >= 5; and sum over the 3 mark pairs is >= 17.")
    print("  => if alpha+beta = 4 then all three mark pairs are seven-paired (sum = 21).")

    print("== A5. h = 2 ==")
    for s in range(0, 5):
        n = 19 + s
        fs = f(n, 24)
        print(f"     alpha+beta={s:2d}  n={n:2d}  f(n,24)={fs:2d}   need <= 8"
              f"   {'ok' if fs <= 8 else 'IMPOSSIBLE'}")

    print("== A6. uniqueness of the extremal distributions ==")
    def partitions(total, maxpart):
        """all integer partitions of `total` with parts <= maxpart, descending"""
        if total == 0:
            yield ()
            return
        for p in range(min(total, maxpart), 0, -1):
            for rest in partitions(total - p, p):
                yield (p,) + rest
    # exact statement: sum a = 48 and sum C(a,2) = 24 force sum (a-1)(a-2) = 2n-48,
    # so for n = 24 every a_y is 1 or 2, hence all are 2.
    for n in (24, 25, 26, 27):
        parts = [p for p in partitions(48, 48)
                 if len(p) <= n and sum(comb(a, 2) for a in p) == 24]
        check = all(sum((a - 1) * (a - 2) for a in p) + 2 * (n - len(p)) == 2 * n - 48
                    for p in parts)
        only_twos = parts == [(2,) * 24]
        print(f"  n={n}: partitions of 48 with sum C(a,2)=24 and <= n parts: {len(parts)};"
              f" all satisfy sum (a-1)(a-2) = {2*n-48}: {check};"
              f" n=24 case is exactly 24 twos (a_y in {{1,2}} and sum 48): {only_twos if n == 24 else '-'}")

    print("== A8. the diamond coupling table (free diagonal vs centre codegrees) ==")
    print("  D = 7-q(c,d); need f(21+alpha+beta,48) <= 24-D")
    for q_cd in range(4, 8):
        D = 7 - q_cd
        amin = D + 3
        tight = f(21 + amin, 48) == 24 - D
        print(f"  q(c,d)={q_cd}: D={D}, min alpha+beta={amin}, "
              f"q(u,x)+q(v,x) >= {8+amin}, boundary tight: {tight}")
    print("  (q(c,d)<=3 forces D>=4 > 3, impossible => no common exterior site)")

    print("== A7. the C7 count |R(x) & P| (independent re-derivation) ==")
    print("  gamma = 15 - h - alpha - beta with alpha = q(u,x)-h, beta = q(v,x)-h")
    print("        = 15 + h - q(u,x) - q(v,x) ;  C7 states 1 + h + (7-q(u,x)) + (7-q(v,x))")
    ok = all(15 + h - qu - qv == 1 + h + (7 - qu) + (7 - qv)
             for h in range(7) for qu in range(h, 8) for qv in range(h, 8))
    print("  the two expressions agree identically:", ok)
    return


# ---------------------------------------------------------------- part B ----
def build_control():
    """Z29 control graph from kit/tools/basics.py: triangle-free, 15-regular."""
    sq = {(x * x) % 29 for x in range(29)}
    n = 58
    A = [[0] * n for _ in range(n)]
    for i in range(29):
        for j in range(29):
            if (j - i) % 29 in sq:
                A[i][29 + j] = A[29 + j][i] = 1
    return A


def build_cayley58(tries=4000, seed=7):
    """random triangle-free 15-regular Cayley graph on Z_58 (must contain 29)."""
    rnd = random.Random(seed)
    pairs = list(range(1, 29))
    for _ in range(tries):
        D = {29}
        for d in rnd.sample(pairs, 7):
            D.add(d)
            D.add((58 - d) % 58)
        Ds = sorted(D)
        ok = True
        for a in Ds:
            for b in Ds:
                if a < b and (a + b) % 58 in D:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            n = 58
            A = [[0] * n for _ in range(n)]
            for i in range(n):
                for d in Ds:
                    A[i][(i + d) % n] = 1
            return A, Ds
    return None, None


def check_identities(A, tag, sample=None, seed=1):
    """Check I1, I2, I3 and the convexity inequality I4 on every (or sampled) triple."""
    n = len(A)
    R = [[j for j in range(n) if A[i][j]] for i in range(n)]
    deg = [len(r) for r in R]
    tri = 0
    for i in range(n):
        for j in R[i]:
            if j > i:
                for k in R[i]:
                    if k > j and A[j][k]:
                        tri += 1
    if tri:
        print(f"  [{tag}] NOT triangle-free ({tri} triangles) -- skipped")
        return False
    qq = {}
    for i in range(n):
        for j in range(i + 1, n):
            qq[(i, j)] = len(set(R[i]) & set(R[j]))
    triples = [(u, v, x) for u in range(n) for v in range(u + 1, n)
               for x in range(n) if x not in (u, v) and not A[u][x] and not A[v][x]]
    if sample:
        random.Random(seed).shuffle(triples)
        triples = triples[:sample]
    nchecked = 0
    for u, v, x in triples:
        S = sorted(set(R[x]) & set(R[u]) & set(R[v]))
        h = len(S)
        if h == 0:
            continue
        Nset = [y for y in range(n) if y not in (u, v, x)
                and not A[u][y] and not A[v][y] and not A[x][y]]
        a = {y: sum(1 for s in S if A[s][y]) for y in Nset}
        lhs1 = sum(a.values())
        rhs1 = sum(deg[s] - 3 for s in S)
        lhs2 = sum(comb(a[y], 2) for y in Nset)
        rhs2 = sum(qq[(min(s, s2), max(s, s2))] - 3
                   for s, s2 in it.combinations(S, 2))
        rhs3 = n - 3 - len(set(R[u]) | set(R[v]) | set(R[x]))
        i4 = f(len(Nset), 12 * h) <= rhs2
        if not (lhs1 == rhs1 and lhs2 == rhs2 and len(Nset) == rhs3 and i4):
            print(f"  [{tag}] FAIL at u,v,x={u},{v},{x}: h={h} "
                  f"({lhs1},{rhs1}) ({lhs2},{rhs2}) ({len(Nset)},{rhs3}) {i4}")
            return False
        nchecked += 1
    print(f"  [{tag}] identities I1,I2,I3 and inequality I4 hold on {nchecked} triples with h>=1")
    return nchecked > 0


def build_cayley_deg5(seed=3):
    """random triangle-free 5-regular Cayley graph on Z_58 (different degree, same identities).
    (Z_58 Cayley degrees are odd because 29 is the unique involution.)"""
    rnd = random.Random(seed)
    pairs = list(range(1, 29))
    for _ in range(4000):
        D = {29}
        for d in rnd.sample(pairs, 2):
            D.add(d)
            D.add((58 - d) % 58)
        Ds = sorted(D)
        ok = all(not (a < b and (a + b) % 58 in D) for a in Ds for b in Ds)
        if ok:
            n = 58
            A = [[0] * n for _ in range(n)]
            for i in range(n):
                for d in Ds:
                    A[i][(i + d) % n] = 1
            return A, Ds
    return None, None


def part_B():
    print("== B. the identities hold on explicit triangle-free graphs ==")
    check_identities(build_control(), "Z29 control 15-regular triangle-free")
    A2, D = build_cayley58()
    if A2 is None:
        print("  no Cayley graph found")
    else:
        print("   random Cayley connection set:", D)
        check_identities(A2, "random Cayley Z58 triangle-free 15-regular")
    A3, D3 = build_cayley_deg5()
    if A3 is not None:
        print("   degree-5 Cayley connection set:", D3)
        check_identities(A3, "random Cayley Z58 triangle-free 5-regular", sample=4000)


# ---------------------------------------------------------------- part C ----
def part_C():
    print("== C. arithmetic cross-checks of the global seven-pair counts ==")
    n, d = 58, 15
    print("  sum over non-neighbours of q(x,.) = 15*14 =", d * (d - 1))
    print("  sites of a seven-pair: 58 - 2 - (15+15-7) =", n - 2 - (15 + 15 - 7))
    print("  sum_{y in P} r(y) = 7*13 =", 7 * 13)
    print("  sum over the 21 mark pairs of q = sum_y C(r(y),2) <= 21*7 =", 21 * 7)
    print("  convexity lower bound with r<=4 on 33 sites: f(33,91) =", f(33, 91),
          " (handoff section 6.4 quotes >= 83)")
    return


if __name__ == "__main__":
    part_A()
    part_B()
    part_C()
    print("\nAll checks completed.")
