#!/usr/bin/env python3
"""Independent exact check of the mixed order-12 link restriction."""
import itertools as it
import json

RULE = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = {21, 22, 28, 31, 37, 38, 44, 47, 88, 91, 104, 107, 140, 143, 188, 191}
SU = (0, 1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13)
ST = (0, 1, 2, 3, 4, 7, 8, 9, 10, 11, 13, 14)
MAP = {0: 0, 1: 10, 2: 7, 3: 13, 4: 14, 5: 4,
       6: 9, 7: 3, 10: 8, 11: 2, 12: 1, 13: 11}


def k15(traded):
    M = [[None] * 16 for _ in range(16)]
    for i, j in it.combinations(range(16), 2):
        c = RULE[i ^ j]
        if traded and 16 * i + j in TRADE and c in (1, 2):
            c = 3 - c
        M[i][j] = M[j][i] = c
    return [row[:15] for row in M[:15]]


def trade_occurrences(M, vertices):
    """All 4-cycles, taking each cycle's actual complementary diagonals."""
    out = []
    for quad in it.combinations(vertices, 4):
        a, b, c, d = quad
        for order in ((a, b, c, d), (a, b, d, c), (a, c, b, d)):
            cycle = {(min(x, y), max(x, y)) for x, y in zip(order, order[1:] + order[:1])}
            if len({M[x][y] for x, y in cycle}) != 1:
                continue
            diagonals = [p for p in it.combinations(quad, 2) if p not in cycle]
            assert len(diagonals) == 2
            if M[diagonals[0][0]][diagonals[0][1]] != M[diagonals[1][0]][diagonals[1][1]]:
                out.append((quad, order))
    return out


def main():
    U, T = k15(False), k15(True)
    for M in (U, T):
        assert not any(M[a][b] == M[a][c] == M[b][c]
                       for a, b, c in it.combinations(range(15), 3))
        assert [sum(M[a][b] == c for a, b in it.combinations(range(15), 2))
                for c in range(3)] == [35, 35, 35]
    occ_u = trade_occurrences(U, range(15))
    occ_t = trade_occurrences(T, range(15))
    bad_u = {q for q, _ in occ_u}
    bad_t = {q for q, _ in occ_t}
    assert (len(occ_u), len(bad_u)) == (0, 0)
    assert (len(occ_t), len(bad_t)) == (36, 36)
    assert set(MAP) == set(SU) and set(MAP.values()) == set(ST)
    assert all(U[i][j] == T[MAP[i]][MAP[j]] for i, j in it.combinations(SU, 2))
    free12 = [S for S in it.combinations(range(15), 12)
              if all(not set(q) <= set(S) for q in bad_t)]
    free13 = [S for S in it.combinations(range(15), 13)
              if all(not set(q) <= set(S) for q in bad_t)]
    assert free12 == [ST]
    assert not free13
    edges = [sum(U[i][j] == c for i, j in it.combinations(SU, 2)) for c in range(3)]
    print('Trade occurrences in U15/T15:', len(occ_u), len(occ_t))
    print('Distinct trade 4-sets in U15/T15:', len(bad_u), len(bad_t))
    print('Literal order-12 map: all 66 entries agree; colour edge counts:', edges)
    print('Unique trade-free T12:', free12[0])
    print('Trade-free T13 count:', len(free13))
    print('Every order-13 common type is excluded, because U15 contains no trade.')
    print('LOCAL ORDER-12 OVERLAP VERIFIED; this is not a K58 or cap-7 counterexample.')


if __name__ == '__main__':
    main()
