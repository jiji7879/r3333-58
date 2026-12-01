"""Differential brute/random test of enc.py's lex-comparator against Python tuple order."""
import random, sys
from pysat.solvers import Glucose3
import enc

T = "k15_template_Tminus_aut2_m4.col"
C0, _, _ = enc.build(T, [2], sort_blocks=None)
C1, _, pool = enc.build(T, [2], sort_blocks=[(0, 2)])
extra = C1.clauses[len(C0.clauses):]
print("base clauses", len(C0.clauses), "lex clauses", len(extra))
rng = random.Random(147)
counts = {"equal": 0, "increasing": 0, "decreasing": 0, "mixed": 0}

def solve(w0, w1):
    ass = []
    for x, w in ((0, w0), (1, w1)):
        for a in range(15):
            for f in range(4):
                ass.append(pool.id(("c", x, a, f)) * (1 if w[a] == f else -1))
    with Glucose3(bootstrap_with=extra) as s:
        return bool(s.solve(assumptions=ass))

mismatch = []
for trial in range(240):
    w0 = [rng.randrange(4) for _ in range(15)]
    w1 = [rng.randrange(4) for _ in range(15)]
    if trial % 17 == 0: w1 = w0[:]
    if trial % 11 == 0: w1 = w0[:]; w1[rng.randrange(15)] = (w0[rng.randrange(15)] + 1) % 4
    expected = list(w0) <= list(w1)
    got = solve(w0, w1)
    key = "equal" if w0 == w1 else ("increasing" if expected else "decreasing")
    counts[key] += 1
    if got != expected:
        mismatch.append((trial, expected, got, w0, w1))
print("sample categories", counts)
print("mismatches", len(mismatch), mismatch[:1])
assert not mismatch
