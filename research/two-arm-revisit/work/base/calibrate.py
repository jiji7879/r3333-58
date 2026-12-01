"""Calibration: check the two derived caps on genuine triangle-free 4-colourings.

For every artefact colouring and every vertex v with a large colour-0 class A:
  * for every a in A and every other colour c: |N_0(a) cap N_c(v)| <= 5
    (mixture with x = a, u = v, f = 0, g = c) -- the per-arm cap of family C1;
  * for every x in N_c(v) and every other colour d: |N_0(x) cap N_d(v)| <= 5
    -- the slot-level cap of family C2;
  * mixture itself: |N_f(x) cap N_g(u)| <= 5 for all x, u and f != g.
A violation would mean one of my clause families is NOT true of genuine objects.
"""
import itertools
import os
import sys

from tpl import load_col

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../")
art = os.path.join(R, "artifacts")


def main():
    worst = {}
    fails = []
    files = sorted(f for f in os.listdir(art) if f.endswith(".col"))
    for fn in files:
        if "NOT_a_valid" in fn:
            continue
        M = load_col(os.path.join(art, fn))
        n = len(M)
        K = max(max(r) for r in M) + 1           # file colours 0..K-1
        # campaign colour of edge = M+1, root colour = K+1 (absent)
        N0 = [[w for w in range(n) if w != u and M[u][w] == 0] for u in range(n)]
        # triangle-free check
        tf = True
        for a, b, c in itertools.combinations(range(n), 3):
            if M[a][b] == M[a][c] == M[b][c]:
                tf = False
                break
        # mixture
        mx = 0
        for x, u in itertools.permutations(range(n), 2):
            for f in range(K):
                if f == 0:
                    S = [w for w in range(n) if w != x and M[x][w] == f]
                else:
                    S = [w for w in range(n) if w != x and M[x][w] == f]
                for g in range(K):
                    if g == f:
                        continue
                    T = [w for w in range(n) if w != u and M[u][w] == g]
                    v = len(set(S) & set(T))
                    if v > mx:
                        mx = v
                    if v > 5:
                        fails.append((fn, "mixture", x, u, f, g, v))
        # per-arm cap: a in A = N_0(v), c != 0
        armcap = 0
        slotcap = 0
        for v in range(n):
            A = [a for a in N0[v]]
            if len(A) < 3:
                continue
            for a in A:
                for c in range(1, K):
                    s = len([w for w in N0[a] if M[v][w] == c])
                    armcap = max(armcap, s)
                    if s > 5:
                        fails.append((fn, "armcap", v, a, c, s))
            for c in range(1, K):
                Bv = [x for x in range(n) if x != v and M[v][x] == c]
                for x in Bv:
                    for d in range(1, K):
                        if d == c:
                            continue
                        s = len([w for w in N0[x] if M[v][w] == d])
                        slotcap = max(slotcap, s)
                        if s > 5:
                            fails.append((fn, "slotcap", v, x, c, d, s))
        print(f"{fn}: n={n}, triangle_free={tf}, max mixture cap {mx}, "
              f"max per-arm cap {armcap}, max slot cap {slotcap}")
    print("violations:", len(fails), fails[:5])


if __name__ == "__main__":
    main()
