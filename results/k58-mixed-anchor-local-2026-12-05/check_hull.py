#!/usr/bin/env python3
"""Check the complete 25-vertex mixed hull directly, not with a SAT claim."""
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = []
for line in (HERE / 'work/hull_witness.txt').read_text().splitlines():
    parts = line.split()
    if len(parts) == 27 and parts[1] == ':':
        rows.append([None if x == '.' else (3 if x == 'R' else int(x)) for x in parts[2:]])
assert len(rows) == 25
M = rows
assert all(M[i][i] is None and all(M[i][j] == M[j][i] and M[i][j] in range(4)
                                   for j in range(25) if i != j) for i in range(25))
red = lambda x, y: int(M[x][y] == 3)
R = [[y for y in range(25) if y != x and red(x, y)] for x in range(25)]
u, v = 0, 1
H, A, B = list(range(2, 9)), list(range(9, 17)), list(range(17, 25))
assert set(R[u]) == set(H + A) and set(R[v]) == set(H + B)
assert set(R[u]) & set(R[v]) == set(H) and M[u][v] != 3
assert not any(M[i][j] == M[i][k] == M[j][k]
               for i, j, k in combinations(range(25), 3))
qmax = max(sum(red(x, z) * red(y, z) for z in range(25))
           for x, y in combinations(range(25), 2))
assert qmax <= 7
assert all(0 <= 15 - len(R[x]) <= 33 for x in range(25))
assert all(0 <= 14 - sum(M[x][y] == c for y in range(25) if y != x) <= 33
           for x in range(25) for c in range(3))
for S in (H + A, H + B):
    assert [sum(M[i][j] == c for i, j in combinations(S, 2)) for c in range(3)] == [35, 35, 35]
    assert all(sum(M[i][j] == c for j in S if i != j) in (4, 5) for i in S for c in range(3))


def trades(S):
    """Distinct trade 4-sets, using each cycle's true complementary diagonals."""
    out = []
    for quad in combinations(S, 4):
        a, b, c, d = quad
        edges = list(combinations(quad, 2))
        for diag in (((a, b), (c, d)), ((a, c), (b, d)), ((a, d), (b, c))):
            cycle = [e for e in edges if e not in diag]
            colours = {M[x][y] for x, y in cycle}
            if len(colours) != 1:
                continue
            beta = next(iter(colours))
            if len({M[diag[0][0]][diag[0][1]], M[diag[1][0]][diag[1][1]], beta}) == 3:
                out.append(quad)
                break
    return out


counts = [len(trades(H + A)), len(trades(H + B))]
assert counts == [0, 36]
assert sum(red(a, b) for a in A for b in B) == 25
print('Complete symmetric K25: no monochromatic triangle')
print('Anchors nonred, two red stars, q(u,v)=7; maximum hull codegree', qmax)
print('25 red A-B cross edges; every residual degree demand lies in [0,33]')
print('Complementary-diagonal trade counts in the two links:', counts)
print('MIXED HULL VERIFIED. This does not check a full K58 or the 33-vertex exterior.')
