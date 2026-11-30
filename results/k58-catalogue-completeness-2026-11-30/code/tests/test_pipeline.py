"""End-to-end round-trip test plus an independent second implementation.

Part 1: every catalogue entry of r333_n.mc must be reproduced by the enumerator
from its own colour-0 class, in the same labelling.  This exercises
decode -> graph6 -> parse -> split search for all 119 catalogue entries.

The independent second-engine comparison of the split search is in
tests/run_sat_crosscheck.py (cadical on a hand-written CNF).
"""
import random
import subprocess
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE / 'lib'))
import cgraph
import mc

CAT = REPO / 'research/k58-row-00457a253b04/K58-row-handoff' / 'catalogue'
THREE = HERE / 'src' / 'threecolour'


def graph6_of(adj0, n):
    bits = []
    for j in range(1, n):
        for i in range(j):
            bits.append((adj0[i] >> j) & 1)
    out = [chr(63 + n)]
    for s in range(0, len(bits), 6):
        ch = 0
        for k in range(6):
            b = bits[s + k] if s + k < len(bits) else 0
            ch |= b << (5 - k)
        out.append(chr(63 + ch))
    return ''.join(out)


def parse_g6(s, n):
    bits = []
    for ch in s[1:]:
        v = ord(ch) - 63
        bits.extend((v >> (5 - k)) & 1 for k in range(6))
    A = [0] * n
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                A[i] |= 1 << j
                A[j] |= 1 << i
            k += 1
    return A


def colouring_of_zero_class(m, n):
    return ''.join(str(m[i][j]) for j in range(1, n) for i in range(j))


def run_three(graph6_lines):
    p = subprocess.run([str(THREE)], input='\n'.join(graph6_lines) + '\n',
                       capture_output=True, text=True, check=True)
    return p.stdout.split()


def python_splits(adj0, n, cap=20_000_000):
    """Independent edge-based DFS: colour the complement's edges 1/2 so that no
    triangle is monochromatic and every colour degree is in [n-11, 5]."""
    need = max(0, (n - 1) - 10)
    H = [(i, j) for j in range(1, n) for i in range(j)
         if not ((adj0[i] >> j) & 1)]
    # number of triangles of H through each edge, to order edges (closing first)
    tri = {}
    for (a, b) in H:
        t = 0
        for c in range(n):
            if c == a or c == b:
                continue
            if not ((adj0[min(a, c)] >> max(a, c)) & 1) and \
               not ((adj0[min(b, c)] >> max(b, c)) & 1):
                t += 1
        tri[(a, b)] = t
    H.sort(key=lambda e: (-tri[e], e))
    m = len(H)
    inc = [[] for _ in range(n)]           # edge indices incident to v
    for k, (a, b) in enumerate(H):
        inc[a].append(k)
        inc[b].append(k)
    succ = [[0] * n for _ in range(m + 1)]  # succ[k][v] = incident edges with index >= k
    for k in range(m - 1, -1, -1):
        for v in range(n):
            succ[k][v] = succ[k + 1][v]
        a, b = H[k]
        succ[k][a] += 1
        succ[k][b] += 1
    # pairs of edges that close a triangle: for edge k=(a,b), the other two edges
    # of a triangle with a third vertex c
    tri_pairs = [[] for _ in range(m)]
    eidx = {e: k for k, e in enumerate(H)}
    for k, (a, b) in enumerate(H):
        for c in range(n):
            if c == a or c == b:
                continue
            e1 = (min(a, c), max(a, c))
            e2 = (min(b, c), max(b, c))
            if e1 in eidx and e2 in eidx:
                tri_pairs[k].append((eidx[e1], eidx[e2]))
    colour = [-1] * m
    deg = [[0] * n, [0] * n]
    out = []
    nodes = [0]

    def rec(k):
        nodes[0] += 1
        if nodes[0] > cap:
            raise RuntimeError('node cap exceeded')
        if k == m:
            s = ['0'] * (n * (n - 1) // 2)
            pos = 0
            for j in range(1, n):
                for i in range(j):
                    if not ((adj0[i] >> j) & 1):
                        s[pos] = str(colour[eidx[(i, j)]])
                    pos += 1
            out.append(''.join(s))
            return
        a, b = H[k]
        for c in (1, 2):
            ci = c - 1
            if deg[ci][a] >= 5 or deg[ci][b] >= 5:
                continue
            bad = False
            for (k1, k2) in tri_pairs[k]:
                if k1 < k and k2 < k and colour[k1] == c and colour[k2] == c:
                    bad = True
                    break
            if bad:
                continue
            if deg[ci][a] + succ[k + 1][a] < need or deg[1 - ci][a] + succ[k + 1][a] < need:
                continue
            if deg[ci][b] + succ[k + 1][b] < need or deg[1 - ci][b] + succ[k + 1][b] < need:
                continue
            colour[k] = c
            deg[ci][a] += 1
            deg[ci][b] += 1
            rec(k + 1)
            deg[ci][a] -= 1
            deg[ci][b] -= 1
            colour[k] = -1

    rec(0)
    return sorted(out)


def main():
    fails = 0
    total = 0
    for n in (14, 15, 16):
        mats = mc.load(CAT / f'r333_{n}.mc', n)
        lines, expected = [], []
        for m in mats:
            adj0 = [0] * n
            for i in range(n):
                for j in range(i + 1, n):
                    if m[i][j] == 0:
                        adj0[i] |= 1 << j
                        adj0[j] |= 1 << i
            lines.append(graph6_of(adj0, n))
            expected.append(colouring_of_zero_class(m, n))
        gotset = set(run_three(lines))
        bad = sum(1 for exp in expected if exp not in gotset)
        total += len(expected)
        fails += bad
        print(f'part1 n={n}: {len(expected)} catalogue entries, '
              f'{len(expected)-bad} reproduced by the enumerator', flush=True)

    print(f'entries_checked={total} fails={fails}')
    print('part 2 (C vs a second engine) is tests/run_sat_crosscheck.py')
    return 1 if fails else 0

def parse_g6(s, n):
    bits = []
    for ch in s[1:]:
        v = ord(ch) - 63
        bits.extend((v >> (5 - k)) & 1 for k in range(6))
    A = [0] * n
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                A[i] |= 1 << j
                A[j] |= 1 << i
            k += 1
    return A


def colouring_of_zero_class(m, n):
    return ''.join(str(m[i][j]) for j in range(1, n) for i in range(j))


def run_three(graph6_lines):
    p = subprocess.run([str(THREE)], input='\n'.join(graph6_lines) + '\n',
                       capture_output=True, text=True, check=True)
    return p.stdout.split()


def python_splits(adj0, n, cap=20_000_000):
    """Independent edge-based DFS: colour the complement's edges 1/2 so that no
    triangle is monochromatic and every colour degree is in [n-11, 5]."""
    need = max(0, (n - 1) - 10)
    H = [(i, j) for j in range(1, n) for i in range(j)
         if not ((adj0[i] >> j) & 1)]
    # number of triangles of H through each edge, to order edges (closing first)
    tri = {}
    for (a, b) in H:
        t = 0
        for c in range(n):
            if c == a or c == b:
                continue
            if not ((adj0[min(a, c)] >> max(a, c)) & 1) and \
               not ((adj0[min(b, c)] >> max(b, c)) & 1):
                t += 1
        tri[(a, b)] = t
    H.sort(key=lambda e: (-tri[e], e))
    m = len(H)
    inc = [[] for _ in range(n)]           # edge indices incident to v
    for k, (a, b) in enumerate(H):
        inc[a].append(k)
        inc[b].append(k)
    succ = [[0] * n for _ in range(m + 1)]  # succ[k][v] = incident edges with index >= k
    for k in range(m - 1, -1, -1):
        for v in range(n):
            succ[k][v] = succ[k + 1][v]
        a, b = H[k]
        succ[k][a] += 1
        succ[k][b] += 1
    # pairs of edges that close a triangle: for edge k=(a,b), the other two edges
    # of a triangle with a third vertex c
    tri_pairs = [[] for _ in range(m)]
    eidx = {e: k for k, e in enumerate(H)}
    for k, (a, b) in enumerate(H):
        for c in range(n):
            if c == a or c == b:
                continue
            e1 = (min(a, c), max(a, c))
            e2 = (min(b, c), max(b, c))
            if e1 in eidx and e2 in eidx:
                tri_pairs[k].append((eidx[e1], eidx[e2]))
    colour = [-1] * m
    deg = [[0] * n, [0] * n]
    out = []
    nodes = [0]

    def rec(k):
        nodes[0] += 1
        if nodes[0] > cap:
            raise RuntimeError('node cap exceeded')
        if k == m:
            s = ['0'] * (n * (n - 1) // 2)
            pos = 0
            for j in range(1, n):
                for i in range(j):
                    if not ((adj0[i] >> j) & 1):
                        s[pos] = str(colour[eidx[(i, j)]])
                    pos += 1
            out.append(''.join(s))
            return
        a, b = H[k]
        for c in (1, 2):
            ci = c - 1
            if deg[ci][a] >= 5 or deg[ci][b] >= 5:
                continue
            bad = False
            for (k1, k2) in tri_pairs[k]:
                if k1 < k and k2 < k and colour[k1] == c and colour[k2] == c:
                    bad = True
                    break
            if bad:
                continue
            if deg[ci][a] + succ[k + 1][a] < need or deg[1 - ci][a] + succ[k + 1][a] < need:
                continue
            if deg[ci][b] + succ[k + 1][b] < need or deg[1 - ci][b] + succ[k + 1][b] < need:
                continue
            colour[k] = c
            deg[ci][a] += 1
            deg[ci][b] += 1
            rec(k + 1)
            deg[ci][a] -= 1
            deg[ci][b] -= 1
            colour[k] = -1

    rec(0)
    return sorted(out)


def main():
    fails = 0
    total = 0
    for n in (14, 15, 16):
        mats = mc.load(CAT / f'r333_{n}.mc', n)
        lines, expected = [], []
        for m in mats:
            adj0 = [0] * n
            for i in range(n):
                for j in range(i + 1, n):
                    if m[i][j] == 0:
                        adj0[i] |= 1 << j
                        adj0[j] |= 1 << i
            lines.append(graph6_of(adj0, n))
            expected.append(colouring_of_zero_class(m, n))
        gotset = set(run_three(lines))
        bad = sum(1 for exp in expected if exp not in gotset)
        total += len(expected)
        fails += bad
        print(f'part1 n={n}: {len(expected)} catalogue entries, '
              f'{len(expected)-bad} reproduced by the enumerator', flush=True)
    print(f'entries_checked={total} fails={fails}')
    print('the independent second-engine split check is tests/run_sat_crosscheck.py')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
