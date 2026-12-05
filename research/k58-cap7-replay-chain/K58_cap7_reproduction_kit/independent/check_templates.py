"""Independent re-derivation of the chart facts used in the cap-seven case.
Uses only the two K16 templates (RULE, TRADE) and the definitions; shares no code with the packages.
Run:  python3 check_templates.py            (about a minute)
      python3 check_templates.py --triples  (adds the 982 forbidden chart triples; about 1-2 h on 2 cores)
"""
import sys, os, itertools as it, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tri_check as tc

RULE, TRADE = tc.RULE, tc.TRADE

def k16(kind):
    M = [[-1] * 16 for _ in range(16)]
    for i, j in it.combinations(range(16), 2):
        c = RULE[i ^ j]
        if kind == 'T' and 16 * i + j in TRADE and c in (1, 2): c = 3 - c
        M[i][j] = M[j][i] = c
    return M

def completed(ch):
    """chart (labels to u,v; 13x13 colours) -> 16x16 colour matrix, u=0, v=1, positions 2..14, completion point 15"""
    lab, E = ch; n = 15
    C = [[-1] * n for _ in range(n)]; C[0][1] = C[1][0] = 0
    for p in range(13):
        C[0][2 + p] = C[2 + p][0] = lab[p][0]; C[1][2 + p] = C[2 + p][1] = lab[p][1]
        for q in range(13):
            if p != q: C[2 + p][2 + q] = E[p][q]
    deg = [collections.Counter(C[i][j] for j in range(n) if j != i) for i in range(n)]
    assert all(sorted(d.values()) == [4, 5, 5] for d in deg)
    z = [min(range(3), key=lambda c: deg[i][c]) for i in range(n)]
    D = [row[:] + [z[i]] for i, row in enumerate(C)] + [z + [-1]]
    assert not any(D[a][b] == D[a][c] == D[b][c] for a, b, c in it.combinations(range(16), 3))
    return D

def sig(D):
    x = [i for i in range(2, 16) if (D[0][i], D[1][i]) == (1, 2)]; y = [i for i in range(2, 16) if (D[0][i], D[1][i]) == (2, 1)]
    assert len(x) == 1 and len(y) == 1
    return D[x[0]][y[0]]

def max_common(A, B, n):
    best = [0]; img = {}; used = set(); ext = list(range(2, n))
    def go(k, cnt):
        if cnt + (len(ext) - k) <= best[0]: return
        if k == len(ext): best[0] = cnt; return
        x = ext[k]
        for y in ext:
            if y in used or A[0][x] != B[0][y] or A[1][x] != B[1][y]: continue
            if all(A[x][w] == B[y][img[w]] for w in img):
                img[x] = y; used.add(y); go(k + 1, cnt + 1); del img[x]; used.discard(y)
        go(k + 1, cnt)
    go(0, 0); return best[0]

def main():
    ok = lambda b, msg: print(('PASS ' if b else 'FAIL ') + msg)
    for kind in 'UT':
        M = k16(kind)
        ok(not any(M[a][b] == M[a][c] == M[b][c] for a, b, c in it.combinations(range(16), 3)), f'{kind}16 has no monochromatic triangle')
    cls = tc.all_types()                         # [(chart, multiplicity, kind)] from the templates
    charts = [c[0] for c in cls]; kinds = [c[2] for c in cls]
    ok(len(cls) == 44 and kinds.count('U') == 8 and sum(c[1] for c in cls) == 840, '44 rooted chart types (8 U, 36 T) from 840 records')
    ok(sorted(c[1] for c in cls) == sorted([60] * 6 + [30] * 2 + [12] * 34 + [6] * 2), 'multiplicities 60 x6, 30 x2, 12 x34, 6 x2')
    D = [completed(c) for c in charts]
    print('PASS every chart completes uniquely to a good K16')
    S = [sig(d) for d in D]
    ok(all(S[k] == 0 for k in range(44) if kinds[k] == 'U'), 'every U chart has signature 0')
    ok(sorted(collections.Counter(S[k] for k in range(44) if kinds[k] == 'T').values()) == [8, 14, 14], 'T signatures split 14 / 14 / 8')
    rep = {}
    for k in range(44): rep.setdefault((kinds[k], S[k]), k)
    for a, b in it.combinations(sorted(rep), 2):
        m = max_common(D[rep[a]], D[rep[b]], 16)
        want = 10 if 'U' in (a[0], b[0]) else 7
        ok(m == want, f'completed {a} vs {b}: largest common rooted subset {m}+2 roots (expected {want}+2)')
    for kind in 'UT':
        M = k16(kind); eq = 0
        for x, y in it.combinations(range(16), 2):
            c = M[x][y]; o = [d for d in range(3) if d != c]
            P = [z for z in range(16) if z not in (x, y) and M[x][z] == o[0] and M[y][z] == o[1]]
            Q = [z for z in range(16) if z not in (x, y) and M[x][z] == o[1] and M[y][z] == o[0]]
            eq += M[P[0]][Q[0]] == c
        ok(eq == (120 if kind == 'U' else 24), f'{kind}16: {eq} of 120 edges have signature equal to their own colour')
    tot = sum(len(tc.pair_maps(charts[a], charts[b])) for a in range(44) for b in range(a, 44))
    ok(tot == 479644, f'five-site identifications over 990 type pairs: {tot}')
    if '--triples' in sys.argv:
        MC = {}
        def MAPS(a, b):
            if (a, b) not in MC: MC[(a, b)] = tc.pair_maps(charts[a], charts[b])
            return MC[(a, b)]
        bad = [t for t in it.combinations_with_replacement(range(44), 3) if not tc.test_triple(charts, MAPS, *t)[0]]
        ok(len(bad) == 982 and all(kinds[i] == 'T' for t in bad for i in t), f'forbidden chart triples: {len(bad)}, all pure T')

if __name__ == '__main__':
    main()
