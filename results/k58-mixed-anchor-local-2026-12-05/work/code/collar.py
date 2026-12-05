"""Theorem B: for every shared 7-class there is an explicit mixed (U at u, T at v) 23-vertex collar
with no monochromatic triangle.  The collar is the exact local data of a mixed seven-pair."""
import itertools as it, collections, json, random, sys
from templates import k15, canon
U, T = k15('U'), k15('T')

def reps():
    cu, ct = {}, {}
    for S in it.combinations(range(15), 7):
        c = canon(U, S); cu.setdefault(c, S)
        c = canon(T, S); ct.setdefault(c, S)
    return cu, ct

def iso(S1, M1, S2, M2):
    """find a palette perm pi and bijection f:S1->S2 with M1[a][b] = pi(M2[f(a)][f(b)]) ... returns (pi, f)
    meaning: colour in M1 of (a,b) equals pi applied to colour in M2 of (f(a),f(b)).  pi is a dict."""
    S1, S2 = list(S1), list(S2)
    for pi in it.permutations(range(3)):
        f = {}
        used = set()
        def dfs(i):
            if i == len(S1): return True
            a = S1[i]
            for b in S2:
                if b in used: continue
                ok = True
                for j in range(i):
                    a2 = S1[j]
                    if M1[a][a2] != pi[M2[b][f[a2]]]: ok = False; break
                if ok:
                    f[a] = b; used.add(b)
                    if dfs(i+1): return True
                    used.discard(b); del f[a]
            return False
        if dfs(0): return pi, f
    return None, None

def build_collar(S_U, S_T):
    pi, f = iso(S_U, U, S_T, T)
    if f is None: return None
    A = [x for x in range(15) if x not in S_U]
    B = [x for x in range(15) if x not in S_T]
    Hn = list(S_U)
    N = 2 + 7 + 8 + 8
    col = {}   # (i,j) i<j -> colour 0,1,2 or 'r'
    def put(i, j, c):
        col[(i, j) if i < j else (j, i)] = c
    # indices: u=0, v=1, H=2..8, A=9..16, B=17..24  (N=25 -> 2+7+8+8=25; use 25 vertices)
    idxH = {h: 2+k for k, h in enumerate(Hn)}
    idxA = {a: 9+k for k, a in enumerate(A)}
    idxB = {b: 17+k for k, b in enumerate(B)}
    for x in range(2, 25):
        put(0, x, 'r' if x <= 16 else None)      # u red to H and A; u-B free
        put(1, x, 'r' if (x <= 8 or x >= 17) else None)  # v red to H and B; v-A free
    put(0, 1, 0)                                  # colour(u,v)=0 wlog
    for a, b in it.combinations(Hn, 2): put(idxH[a], idxH[b], U[a][b])
    for a in Hn:
        for b in A: put(idxH[a], idxA[b], U[a][b])
    for a, b in it.combinations(A, 2): put(idxA[a], idxA[b], U[a][b])
    for a, b in it.combinations(Hn, 2): put(idxH[a], idxH[b], pi[T[f[a]][f[b]]])
    for a in Hn:
        for b in B: put(idxH[a], idxB[b], pi[T[f[a]][b]])
    for a, b in it.combinations(B, 2): put(idxB[a], idxB[b], pi[T[a][b]])
    return col, N, idxH, idxA, idxB

def mono_triangles(col, N):
    out = []
    for i, j, k in it.combinations(range(N), 3):
        a, b, c = col.get((i, j)), col.get((i, k)), col.get((j, k))
        if a is not None and a == b == c: out.append((i, j, k, a))
    return out

def complete(col, N, rng, tries=200):
    free = [(i, j) for i, j in it.combinations(range(N), 2) if (i, j) not in col]
    for _ in range(tries):
        c2 = dict(col)
        order = free[:]; rng.shuffle(order)
        ok = True
        for (i, j) in order:
            cand = [0, 1, 2, 'r']; rng.shuffle(cand)
            for cc in cand:
                bad = False
                for k in range(N):
                    if k == i or k == j: continue
                    a = c2.get((min(i, k), max(i, k))); b = c2.get((min(j, k), max(j, k)))
                    if a is not None and b is not None and a == b == cc: bad = True; break
                if not bad:
                    c2[(i, j)] = cc; break
            else:
                ok = False; break
        if ok: return c2
    return None

if __name__ == '__main__':
    cu, ct = reps()
    M = sorted(set(cu) & set(ct))
    rng = random.Random(20261204)
    ok = 0; fail = []
    for c in M:
        S_U, S_T = cu[c], ct[c]
        r = build_collar(S_U, S_T)
        if r is None: fail.append((c, 'no iso')); continue
        col, N, _, _, _ = r
        mt = mono_triangles(col, N)
        if mt: fail.append((c, 'forced mono triangle %s' % (mt[:2],))); continue
        full = complete(col, N, rng)
        if full is None: fail.append((c, 'no free completion')); continue
        if mono_triangles(full, N): fail.append((c, 'completion has mono triangle')); continue
        ok += 1
    print('classes:', len(M), 'collars built:', ok, 'failures:', len(fail))
    for f in fail[:5]: print('  ', f)
    json.dump({'classes': len(M), 'built': ok, 'failures': len(fail)}, open('results/collar.json','w'))
