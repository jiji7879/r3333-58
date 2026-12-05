"""Correct colour-isomorphism canonical form: invariant under vertex AND palette permutations."""
import itertools as it

def _best(C, k, best):
    def rec(i, used, w, order):
        nonlocal best
        if best is not None and w > best[:len(w)]:
            return
        if i == k:
            if best is None or w < best:
                best = w
            return
        for v in range(k):
            if used >> v & 1:
                continue
            add = tuple(C[order[j]][v] for j in range(i))
            rec(i + 1, used | (1 << v), w + add, order + [v])
    rec(0, 0, tuple(), [])
    return best

def canon(M, S):
    S = list(S); k = len(S)
    C0 = [[(M[S[i]][S[j]] if i != j else 0) for j in range(k)] for i in range(k)]
    best = None
    for pi in it.permutations(range(3)):
        C = [[pi[C0[i][j]] for j in range(k)] for i in range(k)]
        best = _best(C, k, best)
    return best

if __name__ == '__main__':
    from templates import k15
    import collections, time
    t0 = time.time()
    for kind in 'UT':
        M = k15(kind)
        for k in (5, 6, 7):
            cls = collections.Counter(canon(M, S) for S in it.combinations(range(15), k))
            print(kind, 'k=', k, 'iso-classes:', len(cls), 'elapsed %.1fs' % (time.time() - t0))
