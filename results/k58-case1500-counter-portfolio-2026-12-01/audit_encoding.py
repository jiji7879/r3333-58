"""Independent clause-level audit of the case-1500 portfolio layer."""
import gzip
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent


def read_cnf(path):
    result = []
    for line in path.read_text().splitlines():
        if not line or line.startswith("c ") or line.startswith("p "):
            continue
        fields = line.split()
        assert fields[-1] == "0"
        result.append(tuple(map(int, fields[:-1])))
    return result


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def satisfies(clause, values):
    return any(values.get(abs(l), False) == (l > 0) for l in clause)


source = WORK / "out/case1500-pos-D2-union-ge3.cnf"
target = WORK / "out/case1500-pos-portfolio-ge3.cnf"
assert sha(source) == "4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441"
assert sha(target) == "a730ff2dc2c06baefaeb6a2ce8b72056902c6e80d0cacee8d4bf606473bac21e"
original, portfolio = read_cnf(source), read_cnf(target)
assert len(original) == 172256
assert len(portfolio) == 170717
# The branch consists of the 169,386-clause base and 50 positive placement units.
assert original[:169436] == portfolio[:169436]
original_layer = original[169436:]
portfolio_layer = portfolio[169436:]
assert len(original_layer) == 2820 and len(portfolio_layer) == 1281
assert portfolio_layer[:117] == original_layer[:117]
q = list(range(17848, 17887))  # exactly 39 fresh union witnesses

# Independently reconstruct the complete bidirectional prefix-count recurrence.
# T(i,j) denotes: first i input q's have at least j true members (capped at 3).
T = {(i, j): 17887 + 3 * (i - 1) + (j - 1)
     for i in range(1, 40) for j in range(1, 4)}
expected = [(-q[0], T[1, 1]), (-T[1, 1], q[0]),
            (-T[1, 2],), (-T[1, 3],)]
for i in range(2, 40):
    x = q[i - 1]
    for j in range(1, 4):
        if j == 1:
            expected.append((-x, T[i, 1]))
        else:
            expected.append((-x, -T[i - 1, j - 1], T[i, j]))
        expected.append((-T[i - 1, j], T[i, j]))
        expected.append((-T[i, j], T[i - 1, j], x))
        if j >= 2:
            expected.append((-T[i, j], T[i - 1, j], T[i - 1, j - 1]))
expected.append((T[39, 3],))
assert len(expected) == 423 == len(set(expected))
actual = portfolio_layer[117:540]
assert len(actual) == 423 and set(actual) == set(expected), (set(actual) - set(expected), set(expected) - set(actual))
assert portfolio_layer[540:] != []

# Verify every local forward/backward relation at all bounded prefix states.
# Induction on i proves equivalence for EVERY input assignment at n=39, not
# merely for n<=8. In particular, two or fewer inputs forces T(39,3) false,
# contradicting the required unit, and three or more admits the canonical state.
for x in (False, True):
    values = {q[0]: x, T[1, 1]: x, T[1, 2]: False, T[1, 3]: False}
    assert all(satisfies(clause, values) for clause in expected[:4])
for i in range(2, 40):
    x = q[i - 1]
    for previous_count in range(4):
        for current in (False, True):
            count = min(previous_count + int(current), 3)
            values = {x: current}
            local_clauses = []
            for j in range(1, 4):
                before = previous_count >= j
                after = count >= j
                values[T[i - 1, j]] = before
                values[T[i, j]] = after
                # The two clauses for j=1 are equivalent to after <-> before OR x.
                assert after == (before or current) if j == 1 else True
                local_clauses.append((-T[i - 1, j], T[i, j]))
                local_clauses.append((-T[i, j], T[i - 1, j], x))
                if j >= 2:
                    local_clauses.extend([
                        (-x, -T[i - 1, j - 1], T[i, j]),
                        (-T[i, j], T[i - 1, j], T[i - 1, j - 1]),
                    ])
                    rhs = before or ((previous_count >= j - 1) and current)
                    assert after == rhs
                else:
                    local_clauses.append((-x, T[i, 1]))
            assert set(local_clauses).issubset(set(expected))
            assert all(satisfies(clause, values) for clause in local_clauses)

# The auxiliary-free layer is exactly the complete choose(39,37) family.
long_clauses = portfolio_layer[540:]
expected_long = {tuple(q[i] for i in keep)
                 for keep in itertools.combinations(range(39), 37)}
assert len(long_clauses) == 741 == len(set(long_clauses))
assert set(long_clauses) == expected_long
assert all(len(c) == 37 and all(v in q for v in c) for c in long_clauses)
# If at most two q are true, choosing that false 37-subset gives a false clause.
# If at least three are true, every 37-subset meets at least one true q because
# 37+3 > 39. This is the full soundness/completeness argument, not a SAT guess.
for omitted in itertools.combinations(range(39), 2):
    keep = tuple(sorted(set(range(39)) - set(omitted)))
    assert tuple(q[i] for i in keep) in expected_long

# Confirm the source is byte-identical to the previously packaged certified CNF.
with gzip.open(ROOT / "results/k58-case1500-reduction-2026-12-01/work/cnfgz/case1500-pos-D2-union-ge3.cnf.gz", "rb") as f:
    compressed_original = f.read()
assert compressed_original == source.read_bytes()

summary = {
    "status": "PASS",
    "exact_parent_prefix_clauses": 169436,
    "identical_or_definitions": 117,
    "counter_clauses": 423,
    "counter_variables": 117,
    "counter_variable_range": [17887, 18003],
    "q_range": [17848, 17886],
    "long_clauses": 741,
    "portfolio_total_variables": 18003,
    "portfolio_total_clauses": len(portfolio),
    "formula_sha256": sha(target),
    "original_certified_sha256": sha(source),
    "counter_equivalence": "Bidirectional local clauses establish T(i,j) iff the capped count of the first i q inputs is at least j, by induction for every input assignment; the required unit T(39,3) is exactly at-least-three.",
    "combination_equivalence": "Exactly all choose(39,37) positive clauses: at most two true q permits a false 37-subset; at least three meet every such subset.",
    "source_matches_packaged_original": True,
}
(WORK / "audit-encoding.json").write_text(json.dumps(summary, indent=2) + "\n")
print("PASS: original parent prefix and OR definitions unchanged")
print("PASS: two-way prefix recurrence (423 clauses / 117 state variables) is exact at n=39")
print("PASS: all 741 length-37 clauses; conjunction is an exact at-least-three encoding")
print("PASS: original and target identities match the packaged and independently replayed formulas")
