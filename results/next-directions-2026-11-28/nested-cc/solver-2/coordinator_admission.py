"""Coordinator replay of the admission counterexamples; run from the repo root.

Uses only the archived member's immutable CNF controls. Does not generate a
new parent, perform a full-row search, or certify a wall case.
"""
import importlib.util
import json
from itertools import combinations
from pathlib import Path
from pysat.solvers import Glucose3

root = Path.cwd()
lab = root / ".ultramath/smx1dotch/m4/.scratch/lab"
spec = importlib.util.spec_from_file_location("m4lib", lab / "lib.py")
m4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m4)

nv, original = m4.read_clauses(lab / "t/H1_rootpins.cnf")
_, output = m4.read_clauses(lab / "t/H1_capped.cnf")
assert output[:len(original)] == original
true = {c[0] for c in original}
true |= {m4.LIT(16, x, 0) for x in range(17, 23)}
true_variable = lambda v: abs(v) in true
satisfied = lambda c: any((v > 0) == true_variable(v) for v in c)
false = [c for c in output[len(original):] if not satisfied(c)]
assert len(original) == 57 and all(satisfied(c) for c in original)
assert len(false) == 12
assert all(c[0] < 0 and c[1] > 6612 for c in false)
print("H1 input satisfied:", True, "; false added clauses:", len(false))
print("False clauses:", false)

_, original = m4.read_clauses(lab / "t/C2_amo_aux.cnf")
_, output = m4.read_clauses(lab / "t/C2_amo_aux.sym.cnf")
with Glucose3(bootstrap_with=original) as solver:
    before = solver.solve()
with Glucose3(bootstrap_with=output) as solver:
    after = solver.solve()
assert before is True and after is False
print("Auxiliary asymmetry control: input SAT:", before, "; accepted output SAT:", after)

_, negative = m4.read_clauses(lab / "t/H2_bound_neg.capped.cnf")
receipt = json.loads((lab / "t/H2_bound_neg.capped.cnf.caps.json").read_text())
assert [] in negative
assert not any(abs(v) > 6612 for c in negative for v in c)
assert receipt["caps"] == 180 and receipt["auxiliary_interval"] == [6613, 14712]
print("Negative-bound receipt: caps=180, aux=[6613,14712], but no emitted variable >6612")

# Independently calculate one physical literal rather than relying only on host.
edges = {edge: index for index, edge in enumerate(combinations(range(58), 2))}
assert m4.LIT(16, 17, 0) == 4 * edges[(16, 17)] + 1
print("Independent edge literal reconstruction agrees")
