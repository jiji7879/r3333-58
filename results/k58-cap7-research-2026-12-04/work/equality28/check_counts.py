"""Reproducible check of the double count in lemma.md.

We do not re-derive the graph theory here; we check the arithmetic of the
linear system that the double count produces, and we verify that
  * g = 0 (union equal to 33-p, the C7b equality case) has no nonnegative
    integer solution, and
  * every nonnegative solution has s >= 8 (i.e. q(U,X)+q(V,X) >= 12).
"""
from itertools import product
from sympy import symbols, solve, simplify

# ---- symbolic form -------------------------------------------------------
s, beta, g, S, t4 = symbols('s beta g S t4')
a0, a1, a2, a3, a4 = symbols('a0:5')
eqs = [
    a0 + a1 + a2 + a3 + a4 - (16 + s),          # |M|-1 vertices
    a1 + 2 * a2 + 3 * a3 + 4 * a4 - 48,         # incidence count
    a2 + 3 * a3 + 6 * a4 - (20 + beta),         # pairwise count
    (a3 + 4 * a4) - (S - 4),                    # triple count
    a4 - (t4 - 1),                              # quadruple count
    26 - beta + S - t4 - (18 + s - g),          # union identity
]
sol = solve(eqs, [a0, a1, a2, beta, S, t4], dict=True)[0]
print('symbolic solution:')
for k, v in sol.items():
    print('  ', k, '=', simplify(v))
assert simplify(sol[a0] - (g - 1)) == 0, 'a0 = g-1 expected'
print('=> a0 = g-1, hence g >= 1: the union never attains 33-p.')

# ---- exhaustive integer check over the admissible box --------------------
# s in [0,10] (s = q(U,X)+q(V,X)-4 with 0<=q<=7), 0<=beta<=4, 0<=g<=40,
# a_3,a_4 >= 0 small.  q(c,d)=3+beta<=7.
ok = 0
for sv in range(0, 11):
    for betav in range(0, 5):
        for gv in range(0, 40):
            for a3v in range(0, 12):
                for a4v in range(0, 3):
                    P3 = a3v + 4 * a4v
                    Sg = P3 + 4
                    t4v = a4v + 1
                    if 26 - betav + Sg - t4v != 18 + sv - gv:
                        continue
                    a2v = 20 + betav - 3 * a3v - 6 * a4v
                    a1v = 48 - 2 * a2v - 3 * a3v - 4 * a4v
                    a0v = (16 + sv) - a1v - a2v - a3v - a4v
                    vals = [a0v, a1v, a2v, a3v, a4v]
                    if min(vals) < 0:
                        continue
                    if sum(vals) != 16 + sv or sum(j * vals[j] for j in range(5)) != 48:
                        continue
                    if sum(vals[j] * j * (j - 1) // 2 for j in range(5)) != 20 + betav:
                        continue
                    if sum(vals[j] * j * (j - 1) * (j - 2) // 6 for j in range(5)) != P3:
                        continue
                    ok += 1
                    assert gv >= 1, ('g=0 survived!', sv, betav, gv, vals)
                    assert sv >= 8, ('s<8 survived!', sv, betav, gv, vals)
print('admissible integer solutions found:', ok)
print('all have g >= 1 (union <= 33-p-1) and s >= 8 (q(U,X)+q(V,X) >= 12)')
print('bound: |union| = 13 + q(U,X) + q(V,X) - g <= 27')
