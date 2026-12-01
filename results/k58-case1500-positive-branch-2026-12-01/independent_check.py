#!/usr/bin/env python3
"""Identity and semantic controls independent of build_d_union.py imports."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
SENDER = REPO / "research/k58-row-00457a253b04/K58-row-update-2/sender_cases/sender_cases.py"
BASE = HERE / "out/case1500-base.cnf"
FORMULA = HERE / "out/case1500-D2-union-ge3.cnf"
EXPECTED_FORMULA = "737ca07694afbfa1967300e56029ac5959e12464dd8cd9ee24dae616c6e7aca3"
EXPECTED_BASE = "56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def parse(p):
    result = []
    nv = nc = None
    for line in p.read_text().splitlines():
        if not line.strip() or line.startswith("c"):
            continue
        t = line.split()
        if t[0] == "p":
            nv, nc = int(t[2]), int(t[3])
        else:
            assert t[-1] == "0"
            result.append(tuple(map(int, t[:-1])))
    assert len(result) == nc
    return nv, result


def import_sender():
    spec = importlib.util.spec_from_file_location("independent_owner_sender", SENDER)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def least_model_with_units(clauses, fixed):
    """Model a Horn core plus negative goal clauses, with all other vars false.

    Unit propagation computes the unique minimal positive model of the Horn
    core. If that least model violates a negative clause, no larger model can
    repair it; if it satisfies every clause, it is a witness. No DPLL or the
    builder's canonical-state construction is used.
    """
    values = dict(fixed)
    while True:
        changed = False
        for clause in clauses:
            undecided = []
            satisfied = False
            for token in clause:
                v = abs(token)
                if v not in values:
                    undecided.append(token)
                elif values[v] == (token > 0):
                    satisfied = True
                    break
            if satisfied:
                continue
            if not undecided:
                return None
            if len(undecided) == 1:
                token = undecided[0]
                values[abs(token)] = token > 0
                changed = True
        if not changed:
            break
    # Complete minimally: all variables not forced by the Horn core are false.
    variables = {abs(t) for c in clauses for t in c}
    for v in variables - values.keys():
        values[v] = False
    for clause in clauses:
        if not any(values[abs(t)] == (t > 0) for t in clause):
            return None
    return values


def main():
    assert sha(BASE) == EXPECTED_BASE
    assert sha(FORMULA) == EXPECTED_FORMULA
    S = import_sender()
    _, _, pos = S.load(ROW)
    case = list(S.cases(pos))[1500]
    assert case == ("555", (1,3,6,7,12), (32,34,35,36,37),
                    (44,45,47,48,49))
    units = S.units(case)
    assert len(units) == 47
    brnv, base = parse(BASE)
    fnv, formula = parse(FORMULA)
    assert (brnv, fnv) == (17847, 19254)
    assert len(base) == 169386 and len(formula) == 172206
    assert formula[:169339] == base[:169339]
    assert formula[169339:169386] == [(u,) for u in units]
    assert formula[:169386] == base

    zset = (0,) + case[1] + case[2] + case[3]
    assert len(zset) == 16
    candidates = tuple(v for v in range(58)
                       if v not in set(zset) | {17,18,19})
    assert len(candidates) == 39
    q = {v: 17848+i for i,v in enumerate(candidates)}
    added = formula[169386:]
    expected_or = []
    for v in candidates:
        a, b = S.var(18,v,1), S.var(19,v,1)
        expected_or += [(-a,q[v]), (-b,q[v]), (a,b,-q[v])]
    assert added[:117] == [tuple(c) for c in expected_or]
    counter = added[117:]
    assert len(counter) == 2703
    assert {len(c) for c in counter} == {2,3}
    # This is a structural range check, not a semantic substitute for the
    # proof in SEMANTICS.md or the small exhaustive checks in the builder.
    assert {q[v] for v in candidates} == set(range(17848,17887))
    state_vars = {abs(t) for c in counter for t in c} - set(q.values())
    assert state_vars == set(range(17887,19255))

    # Positive/negative semantic controls on the ACTUAL emitted counter bytes.
    # Inputs are fixed q values. All other patterns tested below mix positions
    # rather than merely testing a contiguous low-order example.
    patterns = []
    for k in range(6):
        chosen = set(itertools.islice(candidates, k))
        patterns.append(chosen)
    patterns += [set(candidates[-k:]) for k in (1,2,3,4)]
    patterns += [{candidates[i] for i in (0,19,38)},
                 {candidates[i] for i in (1,18,37)},
                 {candidates[i] for i in (0,1,2)},
                 {candidates[i] for i in (0,1,2,38)}, set(candidates)]
    seen = set()
    controls = []
    for chosen in patterns:
        key = tuple(sorted(chosen))
        if key in seen:
            continue
        seen.add(key)
        fixed = {q[v]: v in chosen for v in candidates}
        model = least_model_with_units(counter, fixed)
        # The fixed dictionary supplies the q assignment directly; no q units
        # are appended (a positive q unit would contradict a false control).
        expected = len(chosen) >= 3
        assert (model is not None) == expected, (key, model is not None)
        controls.append({"q_true": len(chosen), "expected_sat": expected,
                         "actual_sat": model is not None})
    result = {"status": "PASS", "formula_sha256": sha(FORMULA),
              "base_sha256": sha(BASE), "case": 1500,
              "owner_case_enumerator": str(SENDER),
              "base_clauses": len(base), "formula_clauses": len(formula),
              "OR_prefix_exact": True, "counter_actual_bytes_controls": controls,
              "scope": "identity/semantics only; no solver verdict"}
    (HERE / "independent-check.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
