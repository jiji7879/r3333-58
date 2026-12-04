"""Verify Lemma 2 (spectral cap lemma) numerically.

Lemma 2: G triangle-free d-regular on n vertices, all codegrees <= c.  R = c(n-d-1)-d(d-1).
Then every eigenvalue lambda != d satisfies |lambda^2 + c lambda + c - d| <= R.
For n=58, d=15:  R = 42c - 210,  lambda_2 <= (-c+sqrt(c^2+164c-780))/2.
"""
import json, math
import numpy as np


def bound_hi(c):
    return (-c + math.sqrt(c * c + 164 * c - 780)) / 2


def bound_lo(c):
    return (-c - math.sqrt(c * c + 164 * c - 780)) / 2


def check(A, c=None, name='', quiet=False):
    n = A.shape[0]
    d = int(A.sum(1)[0])
    assert (A.sum(1) == d).all()
    C = A.astype(np.int64) @ A.astype(np.int64)
    iu = np.triu_indices(n, 1)
    q = C[iu][A[iu] == 0]
    cmax = int(q.max()) if len(q) else 0
    c = cmax if c is None else min(c, cmax)
    lam = np.linalg.eigvalsh(A.astype(float))
    R = c * (n - d - 1) - d * (d - 1)
    ok = True
    for l in lam[:-1]:
        if abs(l * l + c * l + c - d) > R + 1e-6:
            ok = False
    if not quiet:
        print('%-28s n=%d d=%d maxq=%d c=%d lambdas in [%.4f,%.4f] bound hi=%.4f lo=%.4f OK=%s'
              % (name, n, d, cmax, c, lam[0], lam[-2], bound_hi(c), bound_lo(c), ok))
    return ok


def from_adjlists(L):
    n = len(L)
    A = np.zeros((n, n), dtype=np.int8)
    for i, nb in enumerate(L):
        for j in nb:
            A[i, j] = 1
    return A


if __name__ == '__main__':
    # 1. the project's certified alpha = 16 red graph
    check(from_adjlists(json.load(open('cert/graph.json'))), name='alpha=16 certificate graph')

    # 2. all 5042 triangle-free circulants on Z_58 (Theorem 1 census)
    res = json.load(open('sumfree_circ.json'))
    bad = 0
    worst = None
    for S in res:
        Sm = sorted(set([29]) | set(S) | set([(58 - x) % 58 for x in S]))
        A = np.zeros((58, 58), dtype=np.int8)
        for s in Sm:
            for x in range(58):
                A[x, (x + s) % 58] = 1
        if not check(A, name='circ', quiet=True):
            bad += 1
    print('circulants checked:', len(res), 'violations:', bad)

    # 3. the srg(58,15,0,5) consistency test at c = 5
    r = (-5 + math.sqrt(65)) / 2
    s = (-5 - math.sqrt(65)) / 2
    f = (15 + 57 * s) / (s - r) if False else None
    # multiplicities: 15 + r f + s g = 0, f+g = 57
    g = (15 + 57 * r) / (r - s)
    print('c=5 forces eigenvalues %.4f, %.4f with multiplicities f=%.4f g=%.4f (not integers)'
          % (r, s, 57 - g, g))
