"""Certify k_0 >= 5 (i.e. k_0 not in {1,3}) for good 3-colourings of K_15.

Reduction (hand-checkable, see proof.md Lemma 1):
  * all colour degrees lie in {4,5} and sum to 14 at each vertex, so each vertex is
    "deficient" (degree 4) in exactly one colour;
  * k_c = #{v : deg_c(v) = 4} is odd and k_0+k_1+k_2 = 15;
  * wlog some vertex is colour-0-deficient; relabel it 0 and give it the neighbourhoods
      A = N_0(0) = {1,2,3,4},  B = N_1(0) = {5..9},  C = N_2(0) = {10..14}.
  * hence k_0 >= 1, and (by colour symmetry) proving k_0 not in {1,3} proves k_c >= 5 for
    every c, and then k_0+k_1+k_2 = 15 forces k = (5,5,5) for every good 3-colouring.

For a fixed deficiency set X_0 (containing 0) the colour-0 degrees are prescribed exactly
(4 on X_0, 5 elsewhere), which is very strong propagation; the other two colour degrees are
then determined by the at-most-5 constraints and the sum 14.

Usage: python3 k0_cert.py 1        # X_0 = {0}
       python3 k0_cert.py 3        # all X_0 = {0,a,b}, 91 cases
"""
import sys, itertools, time
from itertools import combinations
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType

N = 15
A = [1, 2, 3, 4]; B = [5, 6, 7, 8, 9]; Cc = [10, 11, 12, 13, 14]
FIXED = {}
for v in A: FIXED[(0, v)] = 0
for v in B: FIXED[(0, v)] = 1
for v in Cc: FIXED[(0, v)] = 2
FREE = [p for p in combinations(range(N), 2) if p not in FIXED]
EIDX = {p: i for i, p in enumerate(FREE)}
M = len(FREE)

def cval(p):
    return FIXED.get(p)

def build(X0, encoding=EncType.seqcounter):
    top = 3 * M
    x = lambda e, c: 3 * e + c + 1
    cl = []
    for e in range(M):
        cl.append([x(e, 0), x(e, 1), x(e, 2)])
        for c, d in combinations(range(3), 2):
            cl.append([-x(e, c), -x(e, d)])
    def X(i, j, c):
        p = (min(i, j), max(i, j))
        f = cval(p)
        return x(EIDX[p], c) if f is None else (f == c)
    for i, j, k in combinations(range(N), 3):
        for c in range(3):
            lits = []; ok = True
            for (u, v) in ((i, j), (j, k), (i, k)):
                t = X(u, v, c)
                if t is False:
                    ok = False; break
                if t is True:
                    continue
                lits.append(-t)
            if ok:
                cl.append(lits)
    for v in range(N):
        for c in range(3):
            S = [X(v, w, c) for w in range(N) if w != v]
            lits = [s for s in S if s not in (True, False)]
            fixed = sum(1 for s in S if s is True)
            # degree bounds 4 <= deg <= 5, tighter for colour 0 when prescribed
            lo, hi = 4, 5
            if c == 0:
                lo = hi = (4 if v in X0 else 5)
            if not lits:
                if not (lo <= fixed <= hi):
                    return None, cl, top
                continue
            card = CardEnc.atmost(lits=lits, bound=hi - fixed, top_id=top, encoding=encoding)
            top = max(top, card.nv); cl += card.clauses
            card = CardEnc.atleast(lits=lits, bound=lo - fixed, top_id=top, encoding=encoding)
            top = max(top, card.nv); cl += card.clauses
    return (top), cl, top

def solve(X0, time_hint=None):
    top, cl, _ = build(X0)
    if top is None:
        return False, None, 0          # constant contradiction
    s = Cadical153(bootstrap_with=cl)
    res = s.solve_limited(expect_interrupt=True)
    model = s.get_model() if res else None
    s.delete()
    return res, model, len(cl)

def decode(model):
    val = {abs(l): l > 0 for l in model}
    P = dict(FIXED)
    for e, p in enumerate(FREE):
        for c in range(3):
            if val[3 * e + c + 1]:
                P[p] = c
    deg = [[sum(1 for w in range(N) if w != v and P[(min(v, w), max(v, w))] == c) for c in range(3)]
           for v in range(N)]
    return P, deg

if __name__ == '__main__':
    k0 = int(sys.argv[1])
    if k0 == 1:
        cases = [(0,)]
    else:
        cases = [(0, a, b) for a, b in combinations(range(1, N), 2)]
    t0 = time.time(); sat = 0; unsat = 0; unknown = 0
    for X0 in cases:
        res, model, ncl = solve(X0)
        if res is None:
            unknown += 1
            print('UNKNOWN  X0 =', X0, flush=True)
        elif res:
            sat += 1
            P, deg = decode(model)
            k = [sum(1 for v in range(N) if deg[v][c] == 4) for c in range(3)]
            print('SAT      X0 =', X0, 'k =', k, flush=True)
        else:
            unsat += 1
    print(f'k_0 = {k0}: cases {len(cases)}, UNSAT {unsat}, SAT {sat}, UNKNOWN {unknown}, '
          f'{time.time()-t0:.1f}s')
