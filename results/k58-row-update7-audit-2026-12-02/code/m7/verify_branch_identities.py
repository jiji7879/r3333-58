#!/usr/bin/env python3
"""Independently verify the six parent identities and attachment counter semantics.

No solver is called. The counter projection is exhausted over every input bit
vector using a separate Horn least-model evaluator, with all auxiliary variables
initially false and input variables fixed. Outputs are reference identities, not
claims about the unshipped historical CNF bytes.
"""
import os
from pathlib import Path
import hashlib
import importlib.util
import json
import sys
from functools import lru_cache

REPO = Path(os.environ.get("K58_REPO_ROOT", Path(__file__).resolve().parents[3])).resolve()
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
KPATH = REPO / "results/k58-pin-node-closures-2026-11-30/code/k58m7.py"
SPATH = REPO / "research/k58-row-00457a253b04/K58-row-update-2/sender_cases/sender_cases.py"
NPATH = REPO / ".scratch/k58-row-update-7/K58-row-update-7/near_copy.py"
PARENTS = [1166, 10786, 18692, 18927, 63671, 111686]

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

K = load("legacy_k58m7", KPATH)
S = load("legacy_sender_cases", SPATH)
# near_copy.py imports sender_cases from its own folder, which is not shipped.
sys.path.insert(0, str(SPATH.parent))
N = load("legacy_near_copy", NPATH)

def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def horn_projection_satisfiable(n, clauses, bits):
    """Fixed-input Horn SAT; all n input variables fixed, auxiliary vars free."""
    value = [False] * (max(abs(l) for c in clauses for l in c) + 1)
    for i, b in enumerate(bits, 1):
        value[i] = bool(b)
    while True:
        changed = False
        for clause in clauses:
            positive = [l for l in clause if l > 0]
            assert len(positive) <= 1
            # Every positive literal in this Sinz encoding is auxiliary.
            assert all(l > n for l in positive)
            if positive and value[positive[0]]:
                continue
            if any(not value[-l] for l in clause if l < 0):
                # A negative literal is true, so the clause is satisfied;
                # and no implication is triggered.
                continue
            if positive:
                value[positive[0]] = True
                changed = True
            else:
                return False
        if not changed:
            return True

def brute_projection_satisfiable(n, clauses, bits):
    """Small-control oracle: explicitly enumerate every auxiliary assignment."""
    top = max(abs(l) for c in clauses for l in c)
    aux = list(range(n + 1, top + 1))
    for mask in range(1 << len(aux)):
        value = [False] * (top + 1)
        for i, b in enumerate(bits, 1):
            value[i] = bool(b)
        for i, v in enumerate(aux):
            value[v] = bool((mask >> i) & 1)
        if all(any(value[abs(l)] == (l > 0) for l in c) for c in clauses):
            return True
    return False


horn_crosschecks = []
for n0, k0 in ((2, 1), (3, 1), (3, 2), (4, 1), (4, 2), (5, 2), (5, 3)):
    c0, top0 = N.at_most(list(range(1, n0 + 1)), k0, n0)
    for mask in range(1 << n0):
        bits = tuple((mask >> i) & 1 for i in range(n0))
        expected = sum(bits) <= k0
        horn = horn_projection_satisfiable(n0, c0, bits)
        brute = brute_projection_satisfiable(n0, c0, bits)
        assert horn == brute == expected, (n0, k0, bits, horn, brute, expected)
    horn_crosschecks.append({"inputs": n0, "bound": k0,
                             "auxiliary_assignments_per_input": 1 << (top0 - n0),
                             "status": "Horn = exhaustive auxiliary oracle = cardinality"})


@lru_cache(maxsize=None)
def verify_counter(n, k=13):
    xs = list(range(1, n + 1))
    clauses, top = N.at_most(xs, k, n)
    accepted = 0
    for mask in range(1 << n):
        bits = tuple((mask >> i) & 1 for i in range(n))
        got = horn_projection_satisfiable(n, clauses, bits)
        want = sum(bits) <= k
        assert got == want, (n, k, bits, got, want)
        accepted += want
    return {
        "nonroot_inputs": n,
        "at_most": k,
        "input_assignments_exhausted": 1 << n,
        "satisfying_input_projections": accepted,
        "auxiliary_variables": top - n,
        "counter_clauses": len(clauses),
        "semantics": "projection satisfiable iff at most k inputs are true",
        "status": "PASS",
    }

nv, row_clauses = K.parse_cnf(ROW)
kcases = K.case_list(row_clauses)
head, body, pos = S.load(ROW)
scases = list(S.cases(pos))
assert len(kcases) == len(scases) == 125248 and kcases == scases
assert nv == 17847 and len(row_clauses) == 169339
assert sha_file(ROW) == "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
units_in_row = {c[0] for c in row_clauses if len(c) == 1}
root_units = {x: K.var(x, 0, 1) for x in (18, 19, 20)}
assert all(v in units_in_row for v in root_units.values())

records = []
for parent in PARENTS:
    case = kcases[parent]
    pins = list(K.case_pins(case))
    assert pins == S.units(scases[parent])
    assert len(pins) == 47
    Z = [0] + list(case[1]) + list(case[2]) + list(case[3])
    n = len(Z) - 1
    counter = verify_counter(n)
    records.append({
        "parent": parent,
        "case_tuple": case,
        "case_units": pins,
        "case_units_sha256_newline": hashlib.sha256(("\n".join(map(str, pins)) + "\n").encode()).hexdigest(),
        "Z17_including_root": Z,
        "Z17_size": len(Z),
        "current_near_copy_reference": {
            "base": "row.cnf + 47 parent units",
            "bound_including_forced_root": 14,
            "nonroot_counter": counter,
            "top_variable_per_guard_formula": nv + counter["auxiliary_variables"],
            "raw_clause_count_per_guard_formula": len(row_clauses) + len(pins) + counter["counter_clauses"],
            "note": "Reference parameters regenerated from UPDATE_7 near_copy.py; not identity evidence for missing historical CNFs.",
        },
    })

# The accepted-union reconstruction used in k58-upscreen-2026-12-01.
folder = REPO / "results/k58-pin-node-closures-2026-11-30"
union = set()
for name in ("rup58754.json", "ac40425.json", "direct18.json", "bare-core-222.json", "new-cases.json"):
    union.update(json.loads((folder / name).read_text()))
union.update(json.loads((REPO / "results/k58-new-hard-parents-2026-11-30/new-cases.json").read_text()))
union.update({13319, 63495, 1634, 1166, 1825, 1828, 1044, 1047, 1189, 1198, 1281, 1285})
assert len(union) == 65796

out = {
    "status": "PASS",
    "row_sha256": sha_file(ROW),
    "row_variables": nv,
    "row_clauses": len(row_clauses),
    "case_enumerators_equal_on_all_125248_cases": True,
    "source_sha256": {"near_copy.py": sha_file(NPATH), "sender_cases.py": sha_file(SPATH), "k58m7.py": sha_file(KPATH)},
    "horn_evaluator_small_crosschecks": horn_crosschecks,
    "root_colour1_units_present": root_units,
    "accepted_union_size": len(union),
    "parents": records,
    "accepted_union_membership": {str(p): p in union for p in PARENTS},
}
Path("branch-identities.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps({
    "status": out["status"],
    "cases_compared": len(kcases),
    "accepted_union_size": len(union),
    "parents": [{
        "parent": r["parent"],
        "shape": r["case_tuple"][0],
        "Z17_size": r["Z17_size"],
        "counter": r["current_near_copy_reference"]["nonroot_counter"],
        "in_accepted_union": out["accepted_union_membership"][str(r["parent"])],
    } for r in records],
}, indent=2))
