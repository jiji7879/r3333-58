"""Common induced patterns of U15 and T15, and the trade-free census.

(1) Explicit agreement: S12 = (8 non-trade vertices) u (4 trade-support vertices, pairwise
    non-trade-paired); check U|S12 == T|S12 literally.
(2) k* = largest k for which an induced k-vertex colouring of U15 is isomorphic to one of T15.
(3) trade-free subsets of T15 (those containing no trade 4-set).
"""
import itertools as it
import sys

sys.setrecursionlimit(100000)

RULE = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = {21, 22, 28, 31, 37, 38, 44, 47, 88, 91, 104, 107, 140, 143, 188, 191}


def k15(kind):
    M = [[None] * 16 for _ in range(16)]
    for i, j in it.combinations(range(16), 2):
        c = RULE[i ^ j]
        if kind == 'T' and 16 * i + j in TRADE:
            c = {0: 0, 1: 2, 2: 1}[c]
        M[i][j] = M[j][i] = c
    return [[M[i][j] for j in range(15)] for i in range(15)]


U, T = k15('U'), k15('T')
diff = {tuple(sorted((i, j))) for i, j in it.combinations(range(15), 2) if U[i][j] != T[i][j]}
Vt = sorted({v for p in diff for v in p})
nont = [v for v in range(15) if v not in Vt]


def induce(M, S):
    k = len(S)
    return [[M[S[i]][S[j]] for j in range(k)] for i in range(k)]


indep4 = None
for S4 in it.combinations(Vt, 4):
    if all(tuple(sorted(p)) not in diff for p in it.combinations(S4, 2)):
        indep4 = S4
        break
S12 = tuple(sorted(nont + list(indep4)))
print('trade support V_t =', Vt, '#trade pairs =', len(diff))
print('trade graph independence number 4, witness', indep4)
print('S12 =', S12, 'size', len(S12),
      ' U|S12 == T|S12 :', all(U[a][b] == T[a][b] for a, b in it.combinations(S12, 2)))
for k in (13, 14):
    cnt = sum(1 for S in it.combinations(range(15), k)
              if all(U[a][b] == T[a][b] for a, b in it.combinations(S, 2)))
    print(f'identity-agreement at k={k}: {cnt} subsets of the common vertex set')


def refine(C, part):
    k = len(C)
    while True:
        cellof = {}
        for idx, cell in enumerate(part):
            for v in cell:
                cellof[v] = idx
        sig = {}
        for v in range(k):
            cnt = [[0] * len(part) for _ in range(3)]
            for w in range(k):
                if w != v:
                    cnt[C[v][w]][cellof[w]] += 1
            sig[v] = (cellof[v],) + tuple(tuple(cnt[c]) for c in range(3))
        order = sorted(range(k), key=lambda v: sig[v])
        newpart, cur, curkey = [], [], None
        for v in order:
            if sig[v] != curkey:
                if cur:
                    newpart.append(tuple(sorted(cur)))
                cur, curkey = [v], sig[v]
            else:
                cur.append(v)
        if cur:
            newpart.append(tuple(sorted(cur)))
        if newpart == part:
            return part
        part = newpart


def canon(C):
    k = len(C)
    best = [None]

    def rec(part):
        part = refine(C, part)
        split = next((i for i, c in enumerate(part) if len(c) > 1), None)
        if split is None:
            perm = [v for cell in part for v in cell]
            key = tuple(C[perm[i]][perm[j]] for i in range(k) for j in range(i + 1, k))
            if best[0] is None or key < best[0]:
                best[0] = key
            return
        cell = part[split]
        for v in cell:
            rest = tuple(u for u in cell if u != v)
            rec(part[:split] + [(v,), rest] + part[split + 1:])

    rec([tuple(range(k))])
    return best[0]


def classes(M, k):
    out = {}
    for S in it.combinations(range(len(M)), k):
        out.setdefault(canon(induce(M, list(S))), S)
    return out


print('\n k : #classes(U15) #classes(T15) #common')
common = {}
for k in range(15, 5, -1):
    cU, cT = classes(U, k), classes(T, k)
    common[k] = set(cU) & set(cT)
    print(f'{k:2d} : {len(cU):7d} {len(cT):7d} {len(common[k]):7d}')
kstar = max(k for k in common if common[k])
print('k* =', kstar, '=> two good K15 links agreeing on', kstar + 1,
      'vertices must have the same type')
for k in sorted(common, reverse=True)[:3]:
    if common[k]:
        key = next(iter(common[k]))
        Su = next(S for S in it.combinations(range(15), k) if canon(induce(U, list(S))) == key)
        St = next(S for S in it.combinations(range(15), k) if canon(induce(T, list(S))) == key)
        print(f'  k={k}: example U-subset {Su}, T-subset {St}')


def trades_of(M):
    n, sets = len(M), []
    for a, b, c, d in it.combinations(range(n), 4):
        for p, q, r, s in ((a, b, c, d), (a, b, d, c), (a, c, b, d)):
            hit = False
            for beta in range(3):
                if all(M[x][y] == beta for x, y in ((p, q), (q, r), (r, s), (s, p))):
                    if len({M[p][r], M[q][s], beta}) == 3:
                        sets.append((a, b, c, d))
                        hit = True
                        break
            if hit:
                break
    return sets


trT, trU = trades_of(T), trades_of(U)
print('\nT15 trade 4-sets:', len(trT), ' U15 trade 4-sets:', len(trU))
for k in range(4, 16):
    cnt = sum(1 for S in it.combinations(range(15), k)
              if not any(set(t) <= set(S) for t in trT))
    print(f'  k={k:2d}: trade-free k-subsets of T15 = {cnt}')
