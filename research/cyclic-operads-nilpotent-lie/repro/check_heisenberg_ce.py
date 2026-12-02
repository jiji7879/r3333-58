"""Heisenberg Lie algebra over Q, F2, F3: independent CE sanity check.

Expected before running: H3 is 2-step nilpotent; the Chevalley--Eilenberg
cochain differentials on duals are dx^*=dy^*=0, dz^*=-x^* wedge y^*;
d^2=0 and Betti (b0,b1,b2,b3)=(1,2,2,1). These are elementary CE facts,
not a verification of any proposed generalized cyclic/operadic cohomology.
"""
from itertools import combinations, permutations
from fractions import Fraction
from pathlib import Path
import json


class Field:
    def __init__(self, a=0, char=None):
        self.char = char
        self.a = Fraction(a) if char is None else int(a) % char

    def coerce(self, b):
        b = b if isinstance(b, Field) else Field(b, self.char)
        assert self.char == b.char
        return b

    def __add__(self, b):
        b = self.coerce(b)
        return Field(self.a + b.a, self.char)

    def __neg__(self):
        return Field(-self.a, self.char)

    def __sub__(self, b):
        return self + (-self.coerce(b))

    def __mul__(self, b):
        b = self.coerce(b)
        return Field(self.a * b.a, self.char)

    def inverse(self):
        return Field(1 / self.a, None) if self.char is None else Field(pow(self.a, -1, self.char), self.char)

    def __bool__(self):
        return self.a != 0

    def __eq__(self, b):
        return isinstance(b, Field) and self.char == b.char and self.a == b.a

    def __repr__(self):
        return str(self.a)


def zeros(m, n, char):
    return [[Field(0, char) for _ in range(n)] for _ in range(m)]


def bracket(char):
    # [x,y]=z, other unordered pairs zero; indexed antisymmetrically.
    B = [[[Field(0, char) for _ in range(3)] for _ in range(3)] for _ in range(3)]
    B[0][1][2], B[1][0][2] = Field(1, char), Field(-1, char)
    return B


def test_bracket(char):
    B = bracket(char)
    assert all(B[i][j][k] == -B[j][i][k] for i in range(3) for j in range(3) for k in range(3))
    for i in range(3):
        for j in range(3):
            for k in range(3):
                for t in range(3):
                    total = Field(0, char)
                    for u in range(3):
                        total += B[i][j][u] * B[u][k][t]
                        total += B[j][k][u] * B[u][i][t]
                        total += B[k][i][u] * B[u][j][t]
                    assert total == Field(0, char)
    # The centre contains z, and every bracket involving z vanishes.
    assert all(B[i][2][k] == Field(0, char) for i in range(3) for k in range(3))
    assert B[0][1][2]
    return {'antisymmetric': True, 'jacobi': True, 'bracket_z_central': True,
            'nonzero_bracket_strength': str(B[0][1][2])}


def permutation_sign(p):
    inversions = sum(p[i] > p[j] for i in range(len(p)) for j in range(i + 1, len(p)))
    return -1 if inversions % 2 else 1


def form_eval(basis, coeff, args, char):
    """Evaluate the normalized exterior-form basis at an ordered tuple."""
    if len(set(args)) < len(args) or sorted(basis) != sorted(args):
        return Field(0, char)
    so = next(p for p in permutations(args) if tuple(sorted(p)) == basis)
    return Field(permutation_sign(so), char) * coeff


def differential(basis, B, args, char):
    """Cartan's CE cochain differential for scalar trivial coefficients.

    d omega(x_0,...,x_n) = sum_{r<s} (-1)^(r+s)
      omega([x_r,x_s],x_0,...,omit r,s,...,x_n).
    Assumes char=0 or odd; F2 remains a direct formula sanity control with signs=1.
    Each set of incoming arguments gets all permutations of its entries separately.
    """
    assert len(args) == len(basis) + 1 and basis, 'constants have zero differential'
    total = Field(0, char)
    n = len(args)
    for r in range(n - 1):
        for s in range(r + 1, n):
            rest = [args[i] for i in range(n) if i not in (r, s)]
            for z in range(3):
                bc = B[args[r]][args[s]][z]
                if not bc:
                    continue
                sign = -1 if (r + s) % 2 else 1
                # For degree zero this is the dual functional z^* applied
                # to the bracket; otherwise it is an exterior-form argument.
                term = bc if not basis else bc * form_eval(
                    basis, Field(1, char), [z] + rest, char)
                total += Field(sign, char) * term
    return total


def matrix_rank(A, char):
    if not A or not A[0]:
        return 0
    A = [row[:] for row in A]
    m, n, rank = len(A), len(A[0]), 0
    for col in range(n):
        pivot = next((i for i in range(rank, m) if A[i][col]), None)
        if pivot is None:
            continue
        A[rank], A[pivot] = A[pivot], A[rank]
        inv = A[rank][col].inverse()
        A[rank] = [a * inv for a in A[rank]]
        for i in range(m):
            if i != rank and A[i][col]:
                q = A[i][col]
                A[i] = [x - q * y for x, y in zip(A[i], A[rank])]
        rank += 1
        if rank == m:
            break
    return rank


def matmul(A, B, char):
    if not B or not B[0] or not A:
        return []
    return [[sum((A[i][k] * B[k][j] for k in range(len(B))), Field(0, char))
             for j in range(len(B[0]))] for i in range(len(A))]


def main():
    basis = [s for q in range(4) for s in combinations(range(3), q)]
    groups = [[s for s in basis if len(s) == q] for q in range(4)]
    hidden = lambda x: [i for i, s in enumerate(basis) if s == x][0]
    result = {'target': '3D Heisenberg CE cochains with trivial scalar coefficients',
              'expected_betti_before_run': [1, 2, 2, 1], 'scope':
              'Elementary CE calculation only; no cyclic homology or operad conclusion.', 'fields': {}}
    for char in [None, 2, 3]:
        label = 'Q' if char is None else f'F{char}'
        B = bracket(char)
        # Reuse coordinates only for field testing; symbolic Cartan formula remains direct below.
        D = [zeros(len(groups[q + 1]), len(groups[q]), char) for q in range(3)]
        for q in range(1, 3):
            for j, b in enumerate(groups[q]):
                for i, target in enumerate(groups[q + 1]):
                    D[q][i][j] = differential(b, B, target, char)
        for q in range(2):
            square = matmul(D[q + 1], D[q], char)
            assert all(not a for row in square for a in row), (label, q, square)
        ranks = [matrix_rank(A, char) for A in D]
        betti = [len(groups[q]) - (ranks[q] if q < 3 else 0) - (ranks[q - 1] if q else 0) for q in range(4)]
        assert betti == [1, 2, 2, 1], (label, betti)
        result['fields'][label] = {'bracket': test_bracket(char), 'chain_dimensions': [len(g) for g in groups],
                                  'differential_ranks': ranks, 'betti': betti, 'd_squared': True,
                                  'differential_matrices': [[[str(a) for a in row] for row in A] for A in D]}
    # Deliberately specify boundary cases used by form_eval and the dual formula.
    assert form_eval((0,), Field(1), (0, 0), None) == Field(0)
    assert differential((2,), bracket(None), (0, 1), None) == Field(-1)
    assert differential((2,), bracket(None), (1, 0), None) == Field(1)
    result['boundary_checks'] = {'repeated_argument': 0, 'dz_xy': -1, 'dz_yx': 1}
    print(json.dumps(result, indent=2))
    Path(__file__).with_suffix('.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
