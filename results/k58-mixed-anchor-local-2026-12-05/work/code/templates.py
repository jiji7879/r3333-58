"""Rebuild U15,T15 from the F2 rule (independently of the kit) and compute invariants."""
import itertools as it, collections, json
RULE = (0,0,1,1,2,2,2,1,0,2,0,1,0,1,2,0)
TRADE = {21,22,28,31,37,38,44,47,88,91,104,107,140,143,188,191}

def k15(kind):
    n = 15
    M = [[None]*n for _ in range(n)]
    for i, j in it.combinations(range(n), 2):
        c = RULE[i ^ j]
        if kind == 'T' and 16*i + j in TRADE:
            c = {0: 0, 1: 2, 2: 1}[c]
        M[i][j] = M[j][i] = c
    return M

def check_good(M):
    n = len(M); bad = 0
    for i, j, k in it.combinations(range(n), 3):
        if M[i][j] == M[i][k] == M[j][k]: bad += 1
    return bad

def colour_counts(M):
    n = len(M)
    cnt = collections.Counter(M[i][j] for i, j in it.combinations(range(n), 2))
    return dict(sorted(cnt.items()))

def degvec(M):
    n = len(M)
    return [tuple(sum(M[i][j] == c for j in range(n) if j != i) for c in range(3)) for i in range(n)]

def trades(M):
    """monochromatic 4-cycle {a,b,c,d} (order a-b-c-d-a) whose two diagonals have different colours."""
    n = len(M); out = []
    for S in it.combinations(range(n), 4):
        a, b, c, d = S
        # three cyclic orders: (a,b,c,d),(a,b,d,c),(a,c,b,d)
        for (p, q, r, s) in ((a,b,c,d),(a,b,d,c),(a,c,b,d)):
            col = M[p][q]
            if M[q][r] == col and M[r][s] == col and M[s][p] == col:
                if M[p][r] != M[q][s]:
                    out.append((S, (p,q,r,s), col, M[p][r], M[q][s]))
                    break
    return out

def canon(M, S):
    """canonical form of the induced colouring on S up to colour permutation."""
    S = list(S); k = len(S)
    best = None
    for perm in it.permutations(range(3)):
        word = tuple(min(perm[M[S[i]][S[j]]], perm[M[S[j]][S[i]]]) for i, j in it.combinations(range(k), 2))
        if best is None or word < best: best = word
    return best

if __name__ == '__main__':
    res = {}
    for kind in 'UT':
        M = k15(kind)
        tr = trades(M)
        dv = collections.Counter(degvec(M))
        sub = {}
        for k in (5, 6, 7, 8, 9, 10, 11, 12):
            classes = collections.Counter(canon(M, S) for S in it.combinations(range(15), k))
            sub[k] = classes
        res[kind] = dict(good=check_good(M), counts=colour_counts(M), degvec=dict(dv),
                         ntrades=len(tr), trade_sets=sorted({t[0] for t in tr}), sub=sub)
        print(kind, 'mono triangles', check_good(M), 'colour counts', colour_counts(M))
        print('  colour-degree vectors:', dict(dv))
        print('  trades:', len(tr))
    for k in (5,6,7,8,9,10,11,12):
        A, B = res['U']['sub'][k], res['T']['sub'][k]
        shared = set(A) & set(B)
        print(f'k={k}: U classes {len(A)}, T classes {len(B)}, shared {len(shared)}, U-only {len(set(A)-set(B))}, T-only {len(set(B)-set(A))}')
    # trade-free 7-sets
    for kind in 'UT':
        M = k15(kind); tset = {t[0] for t in trades(M)}
        free = [S for S in it.combinations(range(15), 7) if not any(set(F) <= set(S) for F in tset)]
        print(kind, 'trade-free 7-sets:', len(free))
    json.dump({'summary': {k: dict(good=v['good'], counts=v['counts'], ntrades=v['ntrades']) for k, v in res.items()}},
              open('results/templates.json','w'), indent=1)
