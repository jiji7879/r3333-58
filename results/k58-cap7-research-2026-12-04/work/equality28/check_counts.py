#!/usr/bin/env python3
"""Check the correction to the withdrawn equality-28 count.

This does not decide whether union-28 graphs exist. It demonstrates that the
six incidence identities alone do NOT yield the claimed contradiction. The old
version hardcoded |M|-1=16+s; since M excludes X, its correct count is 17+s.
"""
from itertools import product
from sympy import symbols, solve, simplify

s, beta, g, S, t4 = symbols('s beta g S t4')
a0, a1, a2, a3, a4 = symbols('a0:5')
eqs = [
    a0 + a1 + a2 + a3 + a4 - (17 + s),          # |M|, with X excluded by definition
    a1 + 2 * a2 + 3 * a3 + 4 * a4 - 48,         # four charts: 52, less X four times
    a2 + 3 * a3 + 6 * a4 - (20 + beta),         # pair incidence, less X six times
    (a3 + 4 * a4) - (S - 4),                    # triple incidence, less X four times
    a4 - (t4 - 1),                              # quadruple incidence, less X once
    26 - beta + S - t4 - (18 + s - g),          # inclusion-exclusion / exterior union
]
sol = solve(eqs, [a0, a1, a2, beta, S, t4], dict=True)[0]
print('Corrected symbolic solution (M excludes X):')
for k, v in sol.items():
    print('  ', k, '=', simplify(v))
assert simplify(sol[a0] - g) == 0
assert simplify(sol[beta] - (11 - s + g + a3 + 3 * a4)) == 0
print('=> a0 = g, not g-1. No g >= 1 contradiction follows.')

ok = 0
union28 = []
for sv, betav, gv, a3v, a4v in product(range(11), range(5), range(40), range(12), range(3)):
    Sg = a3v + 4 * a4v + 4
    t4v = a4v + 1
    if 26 - betav + Sg - t4v != 18 + sv - gv:
        continue
    a2v = 20 + betav - 3 * a3v - 6 * a4v
    a1v = 48 - 2 * a2v - 3 * a3v - 4 * a4v
    a0v = (17 + sv) - a1v - a2v - a3v - a4v
    vals = [a0v, a1v, a2v, a3v, a4v]
    if min(vals) < 0 or sum(vals) != 17 + sv:
        continue
    if sum(j * vals[j] for j in range(5)) != 48:
        continue
    if sum(vals[j] * j * (j - 1) // 2 for j in range(5)) != 20 + betav:
        continue
    if sum(vals[j] * j * (j - 1) * (j - 2) // 6 for j in range(5)) != Sg - 4:
        continue
    assert a0v == gv
    ok += 1
    if 18 + sv - gv == 28:
        union28.append((sv, betav, gv, a3v, a4v, vals))
assert union28, 'the old equations would incorrectly exclude these arithmetic systems'
print('Admissible integer systems in the exploratory box:', ok)
print('Union-28 systems surviving all six identities:')
for row in union28:
    print('  s,beta,g,a3,a4,(a0..a4) =', row)
print('These are arithmetic systems, not full graph constructions. Union 28 remains open.')
print('Surviving weak consequences: union <= 28 and q_U+q_V >= 11.')
