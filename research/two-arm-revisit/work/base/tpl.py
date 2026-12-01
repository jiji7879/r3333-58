"""Template loading / inspection for the (15,14,14,14) branch, member m8.

A template file is a `n k` header followed by a row-major matrix of colours
0..k-1 (0 on the diagonal).  Per the campaign convention (m2's report):
the file colours 0,1,2 are the CAMPAIGN colours 1,2,3; the absent fourth
colour (0 = the root colour) is not in the file.

Nothing here decides anything; it only loads and inspects.
"""
import itertools
import sys


def load_col(path):
    with open(path) as fh:
        toks = [t for line in fh for t in line.split()]
    n, k = int(toks[0]), int(toks[1])
    vals = list(map(int, toks[2:]))
    assert len(vals) == n * n, (len(vals), n)
    M = [vals[i * n:(i + 1) * n] for i in range(n)]
    for i in range(n):
        assert M[i][i] == 0
        for j in range(n):
            assert M[i][j] == M[j][i]
            assert 0 <= M[i][j] < k
    return M


def campaign_edges(M):
    """fedges[f] = the f-edges of the template in CAMPAIGN colours 1,2,3."""
    n = len(M)
    return {f: [(a, b) for a in range(n) for b in range(a + 1, n) if M[a][b] == f - 1]
            for f in (1, 2, 3)}


def triangle_free(M):
    n = len(M)
    for a, b, c in itertools.combinations(range(n), 3):
        if M[a][b] == M[a][c] == M[b][c]:
            return False
    return True


def alpha(colour_edges, n):
    """Independence number of the graph with the given edge list (n small)."""
    adj = [0] * n
    for a, b in colour_edges:
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    best = 0
    for mask in range(1 << n):
        if bin(mask).count("1") <= best:
            continue
        ok = True
        m = mask
        while m:
            v = (m & -m).bit_length() - 1
            if adj[v] & mask:
                ok = False
                break
            m &= m - 1
        if ok:
            best = bin(mask).count("1")
    return best


def max_indep_sets(colour_edges, n):
    """All maximum independent sets and their size."""
    adj = [0] * n
    for a, b in colour_edges:
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    best, sets = 0, []
    for mask in range(1 << n):
        k = bin(mask).count("1")
        if k < best:
            continue
        ok = True
        m = mask
        while m:
            v = (m & -m).bit_length() - 1
            if adj[v] & mask:
                ok = False
                break
            m &= m - 1
        if ok:
            if k > best:
                best, sets = k, [mask]
            elif k == best:
                sets.append(mask)
    return best, sets


def iso_coloured(M1, M2):
    """Is there a vertex permutation + colour permutation taking M1 to M2?"""
    n = len(M1)
    assert len(M2) == n
    for perm in itertools.permutations(range(n)):
        for sigma in itertools.permutations((0, 1, 2)):
            if all(M2[perm[a]][perm[b]] == sigma[M1[a][b]]
                   for a in range(n) for b in range(a + 1, n)):
                return perm, sigma
    return None


if __name__ == "__main__":
    for p in sys.argv[1:]:
        M = load_col(p)
        n = len(M)
        fe = campaign_edges(M)
        print(f"== {p}: n={n} triangle_free={triangle_free(M)} "
              f"edge counts={[len(fe[f]) for f in (1,2,3)]}")
        for f in (1, 2, 3):
            al, sets = max_indep_sets(fe[f], n)
            print(f"   colour {f}: alpha={al} #max-indep={len(sets)}")
            if al <= 5:
                degs = {}
                for a, b in fe[f]:
                    degs[a] = degs.get(a, 0) + 1
                    degs[b] = degs.get(b, 0) + 1
                print("      degrees:", [degs.get(v, 0) for v in range(n)])
