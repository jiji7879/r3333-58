"""Regression tests for the coloured-graph isomorphism machinery.

Checks `iso`, `classes` and `key` against a brute-force search over all
n! x 6 images for n = 5,6,7, on random 3-coloured complete graphs (good or not:
the isomorphism code must be exact for arbitrary coloured graphs).
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lib'))
import cgraph
from cgraph import CG, COLOUR_PERMS


def random_cg(n, rng):
    adj = [[0] * n, [0] * n, [0] * n]
    for j in range(1, n):
        for i in range(j):
            c = rng.randrange(3)
            adj[c][i] |= 1 << j
            adj[c][j] |= 1 << i
    return CG(n, adj)


def check_iso_sound(A, B):
    """iso must return a genuine isomorphism when it returns one."""
    r = cgraph.iso(A, B)
    if r is None:
        return False
    sigma, pi = r
    n = A.n
    for i in range(n):
        for j in range(i + 1, n):
            if pi[A.colour(i, j)] != B.colour(sigma[i], sigma[j]):
                raise AssertionError(('iso returned a non-isomorphism', A.string(), B.string()))
    return True


def main():
    rng = random.Random(20261130)
    fails = 0
    trials = 0
    for n in (5, 6, 7):
        for _ in range(30):
            A = random_cg(n, rng)
            sigma = list(range(n))
            rng.shuffle(sigma)
            pi = rng.choice(COLOUR_PERMS)
            B = A.relabelled(sigma).permuted_colours(pi)
            assert cgraph.iso(A, B) is not None, 'image not found'
            assert check_iso_sound(A, B)
            C = random_cg(n, rng)
            ia = cgraph.iso(A, C) is not None
            ba = cgraph.brute_canonical(A) == cgraph.brute_canonical(C)
            trials += 1
            if ia != ba:
                fails += 1
                print('MISMATCH', n, A.string(), C.string(), ia, ba)
            if ia:
                assert check_iso_sound(A, C)
            assert A.key() == B.key(), 'key not invariant'
            pool = [A, B, C, random_cg(n, rng), A.relabelled(list(reversed(range(n))))]
            reps, k = cgraph.classes(pool)
            if k != len(cgraph.brute_classes(pool)):
                fails += 1
                print('CLASS COUNT MISMATCH', n, k, len(cgraph.brute_classes(pool)))
    print(f'trials={trials} fails={fails}')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
