"""Re-derivation and machine check of the coverage law and its truncation
caveat.  Member m4, direction D4, swarm smx4t4hl6.

The branch (uniform fully-sending child of the (15,14,14,14) wall at order 58):
a triangle-free 4-edge-colouring of K_58 with a root r whose colour class sizes
are (15,14,14,14);  A = N_0(r), B = N_1(r), C = N_2(r), D = N_3(r); every point
of A is 0-critical (s_0 = 15); and m(x) = |N_0(x) cap A| <= 5 for all x outside.

  L1 (mixture).  For f != g and any x,u: |N_f(x) cap N_g(u)| <= 5.
       Proof.  Put S = N_f(x) cap N_g(u).  No edge inside S has colour f (it
       would close a triangle with x) or g (with u), so S is 2-coloured with the
       two remaining colours; R(3,3) = 6 then gives a monochromatic triangle if
       |S| >= 6.  (This is checked below on every verified colouring in
       artifacts/, where the maximum is 5.)

  (1) no colour-0 edge inside A (r would close a triangle), so the internal
      3-colouring of K(A) uses colours {1,2,3} only, and for a in A the 14
      colour-0 partners of a lie in B u C u D: if d_0(a) = 15 then
          s_B(a) + s_C(a) + s_D(a) = 14,     s_P(a) := |N_0(a) cap P|.
  (2) s_P(a) <= 5 for each arm P: L1 with x = a, u = r, f = 0, g = colour(P).
  (3) d_0(a) = 15 for every a in A  <-- the branch hypothesis that the two-arm
      instance needs.  It is a *hypothesis*, not a consequence: it is what
      K58.uniform_child derives from "all of A 0-critical" + m <= 5 + |V| = 58
      (interface identity:  sum_{x outside} m(x) = sum_{a in A} (d_0(a) - 1)).
  Hence s_P(a) in {4,5} and s_B(a)+s_C(a) in {9,10} at 14+14.

Truncation.  An (nB,nC) instance models nB slots of B and nC slots of C and
projects D out.  If nC = k < 14 the modelled C-slots are C' c C with |C'| = k,
and
    s_B + s_C' = 14 - s_D - s_C\C' >= 14 - 5 - (14-k) = k - 5,
    so s_C'(a) = 14 - s_D - s_C\C' - s_B >= 14-5-(14-k)-5 = k - 10,
which at k = 14 is exactly the complete-arm law (sum >= 9, each >= 4) and for
k < 14 is strictly weaker.  In particular the bound 4 on a truncated column is
NOT implied once k < 14, and the exact sum law is arithmetic-UNSAT for
nB+nC < 27 (below).  So an (nB,nC) run with nC < 14 is not a relaxation of the
branch and no verdict on it says anything about the branch.
"""
import glob
import itertools
import os

REPO = os.path.abspath("../../../..")


def read_col(path):
    """'n colours' header, then n rows of the full n x n colour matrix"""
    lines = [l.split() for l in open(path) if l.strip()]
    n, ncol = int(lines[0][0]), int(lines[0][1])
    flat = [int(x) for row in lines[1:n + 1] for x in row]
    if len(flat) != n * n:
        return None
    return n, [r[:] for r in lines[1:n + 1]], flat


def mixture_max(n, adj, col):
    """max over f != g, x, u of |N_f(x) cap N_g(u)|"""
    N = [{f: set() for f in range(4)} for _ in range(n)]
    for x in range(n):
        for y in range(n):
            if x != y:
                N[x][col[x][y]] if isinstance(col[x], list) else N[x][col[x * n + y]].add(y)
    best = 0
    for x in range(n):
        for u in range(n):
            for f in range(4):
                for g in range(4):
                    if f != g:
                        best = max(best, len(N[x][f] & N[u][g]))
    return best


def main():
    print("== 1. the count identities ==")
    for nB, nC in ((14, 14), (14, 12), (14, 13), (13, 14)):
        tot = 5 * (nB + nC)
        ok9 = tot >= 15 * 9
        print("   (nB,nC)=(%2d,%2d): sum_a (s_B+s_C)(a) = 5*%d = %d over 15 points;"
              " demand >=9 needs >= %d -> %s"
              % (nB, nC, nB + nC, tot, 15 * 9, "feasible" if ok9 else "UNSAT BY COUNTING"))
    print("   at 14+14: 140 incidences over 15 points, each in {9,10}:"
          " 135 <= 140 <= 150, slack 5 = the record's ten 5s and five 4s per arm")
    print("   the two size-16 charge-15 rows: sum_a (d_0(a)-1) = 15 + 14*14 = %d"
          " > 42*5 = %d, so some m(x) >= 6" % (15 + 14 * 14, 42 * 5))
    print("   all fifteen critical: sum_a (d_0(a)-1) = 15*14 = %d = 42*5, so"
          " m(x) = 5 for all 42" % (15 * 14))

    print("== 2. truncation law ==")
    for k in (14, 13, 12, 10, 9, 8, 5, 4):
        print("   k=%2d: s_B+s_C' >= %2d ; s_C' >= %2d ; s_C' <= %d"
              % (k, k - 5, max(0, k - 10), min(5, k)))
    print("   the record's caveat says s_B+s_C >= 14 - min(5,k): that is %d at"
          " k=12, while the valid bound is %d" % (14 - 5, 12 - 5))

    print("== 3. mixture (L1) on every verified colouring in artifacts/ ==")
    files = sorted(glob.glob(os.path.join(REPO, "artifacts", "*.col")))
    tested = 0
    worst = 0
    for f in files:
        r = read_col(f)
        if r is None:
            continue
        n, adj, col = r
        flat = col
        N = [[set() for _ in range(4)] for _ in range(n)]
        for x in range(n):
            for y in range(n):
                if x != y:
                    N[x][flat[x * n + y]].add(y)
        # triangle-freeness of the object itself
        tri = 0
        for x in range(n):
            for y in range(x + 1, n):
                c = flat[x * n + y]
                for z in range(y + 1, n):
                    if flat[x * n + z] == c and flat[y * n + z] == c:
                        tri += 1
        if tri:
            continue
        best = 0
        for x in range(n):
            for u in range(n):
                for a in range(4):
                    for b in range(4):
                        if a != b:
                            best = max(best, len(N[x][a] & N[u][b]))
        tested += 1
        worst = max(worst, best)
        print("   %-40s n=%2d  max |N_f cap N_g| = %d" % (os.path.basename(f), n, best))
    print("   triangle-free objects tested: %d, worst mixture value: %d (bound 5)"
          % (tested, worst))


if __name__ == "__main__":
    main()
