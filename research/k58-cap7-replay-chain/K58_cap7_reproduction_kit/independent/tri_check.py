"""Independent re-derivation: chart types, pair maps, forbidden chart triples (cap-7 diamond).
Written from the definitions only; shares no code with the package."""
import sys, itertools, json, time
from collections import defaultdict
import numpy as np

RULE = (0,0,1,1,2,2,2,1,0,2,0,1,0,1,2,0)
TRADE = {21,22,28,31,37,38,44,47,88,91,104,107,140,143,188,191}

def k15(kind):
    M = [[0]*15 for _ in range(15)]
    for i in range(15):
        for j in range(i+1, 15):
            c = RULE[i ^ j]
            if kind == 'T' and (16*i + j) in TRADE and c in (1, 2):
                c = 3 - c
            M[i][j] = M[j][i] = c
    for i, j, k in itertools.combinations(range(15), 3):
        assert not (M[i][j] == M[i][k] == M[j][k])
    return M

def record(kind, i, j, pal):
    M = k15(kind) if not isinstance(kind, list) else kind
    vs = [x for x in range(15) if x != i and x != j]
    lab = [(pal[M[i][x]], pal[M[j][x]]) for x in vs]
    E = [[pal[M[x][y]] if x != y else -1 for y in vs] for x in vs]
    return lab, E

def iso(A, B):
    la, Ea = A; lb, Eb = B
    if sorted(la) != sorted(lb): return False
    n = len(la); img = [-1]*n; used = [False]*n
    def go(k):
        if k == n: return True
        for y in range(n):
            if used[y] or lb[y] != la[k]: continue
            if all(Eb[img[t]][y] == Ea[t][k] for t in range(k)):
                img[k] = y; used[y] = True
                if go(k+1): return True
                used[y] = False
        return False
    return go(0)

def all_types():
    classes = []   # (rep record, count, kind)
    for kind in 'UT':
        M = k15(kind)
        for i, j in itertools.permutations(range(15), 2):
            for pal in itertools.permutations(range(3)):
                if pal[M[i][j]] != 0: continue
                r = record(M, i, j, pal)
                for cl in classes:
                    if cl[2] == kind and iso(r, cl[0]):
                        cl[1] += 1; break
                else:
                    classes.append([r, 1, kind])
    return classes

def load_pkg(path):
    L = open(path).read().split('\n')
    n = int(L[0]); out = []
    for t in range(n):
        v = list(map(int, L[1+t].split()))
        lab = [(x // 3, x % 3) for x in v[:13]]
        E = [v[13+13*r:13+13*r+13] for r in range(13)]
        for r in range(13): E[r][r] = -1
        out.append((lab, E))
    return out

def pair_maps(A, B):
    """all colour- and label-preserving bijections between 5-subsets"""
    la, Ea = A; lb, Eb = B
    res = []
    dom = []; img = []
    def go(start):
        if len(dom) == 5:
            res.append((tuple(dom), tuple(img))); return
        for x in range(start, 13):
            for y in range(13):
                if y in img or lb[y] != la[x]: continue
                if all(Eb[img[t]][y] == Ea[dom[t]][x] for t in range(len(dom))):
                    dom.append(x); img.append(y)
                    go(x+1)
                    dom.pop(); img.pop()
    go(0)
    return res

def propagate(n, D):
    """D: n x n list of 4-bit domains. Returns False on conflict."""
    single = (1, 2, 4, 8)
    q = [(i, j) for i in range(n) for j in range(i+1, n) if D[i][j] in single]
    while q:
        i, j = q.pop()
        c = D[i][j]
        Di = D[i]; Dj = D[j]
        for w in range(n):
            if w == i or w == j: continue
            if Di[w] == c:
                d = Dj[w]
                if d & c:
                    d &= ~c
                    if d == 0: return False
                    Dj[w] = d; D[w][j] = d
                    if d in single: q.append((min(j, w), max(j, w)))
            elif Dj[w] == c:
                d = Di[w]
                if d & c:
                    d &= ~c
                    if d == 0: return False
                    Di[w] = d; D[w][i] = d
                    if d in single: q.append((min(i, w), max(i, w)))
    return True

def test_triple(ch, MAPS, a, b, c, want_witness_only=False):
    """returns (survives, n_tested).  survives = some placement passes screens + propagation"""
    A, B, C = ch[a], ch[b], ch[c]
    mab = MAPS(a, b); mac = MAPS(a, c); mbc = MAPS(b, c)
    # arrays for bc
    nb = len(mbc)
    bdom = np.zeros(nb, dtype=np.int64); cran = np.zeros(nb, dtype=np.int64)
    bmap = -np.ones((nb, 13), dtype=np.int64)
    for k, (d, im) in enumerate(mbc):
        for x, y in zip(d, im):
            bdom[k] |= 1 << x; cran[k] |= 1 << y; bmap[k, x] = y
    tested = 0
    ac_info = []
    for d, im in mac:
        ac_info.append((set(d), dict(zip(d, im)), sum(1 << y for y in im)))
    for d1, im1 in mab:
        m1 = dict(zip(d1, im1)); imgab = sum(1 << y for y in im1)
        for sd2, m2, imgac in ac_info:
            T = [x for x in d1 if x in sd2]
            if len(T) > 2: continue
            Fb = 0; Fc = 0
            for x in T:
                Fb |= 1 << m1[x]; Fc |= 1 << m2[x]
            sel = np.nonzero(((bdom & imgab) == Fb) & ((cran & imgac) == Fc))[0]
            for k in sel:
                if any(bmap[k, m1[x]] != m2[x] for x in T): continue
                tested += 1
                if placement_ok(A, B, C, m1, m2, mbc[k]):
                    return True, tested
    return False, tested

def placement_ok(A, B, C, m1, m2, m3):
    # vertices: 0=u 1=v 2,3,4 marks; positions from 5
    idA = {}; idB = {}; idC = {}
    n = 5
    for x in range(13):
        idA[x] = n; n += 1
    for y in range(13):
        idB[y] = None
    for x, y in m1.items(): idB[y] = idA[x]
    for y in range(13):
        if idB[y] is None:
            idB[y] = n; n += 1
    for z in range(13): idC[z] = None
    for x, z in m2.items(): idC[z] = idA[x]
    d3, im3 = m3
    for y, z in zip(d3, im3):
        if idC[z] is None: idC[z] = idB[y]
        elif idC[z] != idB[y]: return False
    for z in range(13):
        if idC[z] is None:
            idC[z] = n; n += 1
    ids = (idA, idB, idC)
    # injectivity inside each chart
    for I in ids:
        if len(set(I.values())) != 13: return False
    # pair intersections exactly 5, triple <= 2
    sa, sb, sc = (set(I.values()) for I in ids)
    if len(sa & sb) != 5 or len(sa & sc) != 5 or len(sb & sc) != 5: return False
    if len(sa & sb & sc) > 2: return False
    FULL = 15
    D = [[FULL]*n for _ in range(n)]
    def setd(i, j, m):
        d = D[i][j] & m
        if d == 0: return False
        D[i][j] = D[j][i] = d
        return True
    setd(0, 1, 1)
    for h in (2, 3, 4):
        setd(0, h, 8); setd(1, h, 8)
    for h, k in ((2, 3), (2, 4), (3, 4)): setd(h, k, 7)
    for p in range(5, n):
        setd(0, p, 7); setd(1, p, 7)
    lab_of = {}
    for h, (ch, I) in enumerate(zip((A, B, C), ids)):
        lab, E = ch
        S = set(I.values())
        for p in range(5, n):
            if not setd(2 + h, p, 8 if p in S else 7): return False
        for x in range(13):
            p = I[x]
            if lab_of.setdefault(p, lab[x]) != lab[x]: return False
            if not setd(0, p, 1 << lab[x][0]): return False
            if not setd(1, p, 1 << lab[x][1]): return False
            for y in range(x+1, 13):
                if not setd(p, I[y], 1 << E[x][y]): return False
    # capacity of classes with distinct spoke colours
    cnt = defaultdict(int)
    for p, l in lab_of.items():
        if l[0] != l[1]:
            cnt[l] += 1
            if cnt[l] > 5: return False
    return propagate(n, D)

if __name__ == '__main__':
    pass
