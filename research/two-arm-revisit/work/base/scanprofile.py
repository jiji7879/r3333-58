"""Scan a .col file for vertices whose colour-degree profile looks like
(15,14,14,*) -- candidate sources of a two-arm model of the branch.
Usage: python3 scanprofile.py file.col ...
"""
import itertools
import sys

from tpl import load_col


def main(paths):
    for p in paths:
        try:
            M = load_col(p)
        except Exception as e:
            print("skip", p, e)
            continue
        n = len(M)
        # file colours 0..k-1 -> campaign colours 1..k ; root colour = k
        K = max(max(row) for row in M) + 1
        degs = [[0] * (K + 1) for _ in range(n)]
        for u in range(n):
            for v in range(n):
                if u != v:
                    degs[u][M[u][v] + 1] += 1
        hits = []
        for u in range(n):
            prof = sorted(degs[u][1:], reverse=True)
            if prof[:3] == [15, 14, 14] or prof[:2] == [15, 14]:
                hits.append((u, prof))
        if hits:
            print(f"== {p}: n={n}, K+1={K+1}")
            for u, prof in hits[:5]:
                print(f"   vertex {u}: profile {prof} (colour 0 degree {degs[u][1]})")
        else:
            best = max(degs, key=lambda d: (sorted(d[1:], reverse=True)))
            print(f"   {p}: n={n}, no (15,14,14,*) vertex; best profile "
                  f"{sorted(best[1:], reverse=True)}")


if __name__ == "__main__":
    main(sys.argv[1:])
