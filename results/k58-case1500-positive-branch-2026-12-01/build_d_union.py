#!/usr/bin/env python3
"""Build an exact full-D2 strengthening for second-sender case 1500.

The new condition is the cardinality of the outside-union at least three.
It is the contrapositive of K58.no_two_near_copy, not merely the weaker
"not both overlaps are at least 15" condition. Existential OR and Sinz
variables are fresh; a satisfying assignment to the old variables extends
canonically whenever the mathematical D2 condition holds.
"""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
ENCODER = REPO / "results/k58-pin-node-closures-2026-11-30/code/k58m7.py"
OUT = HERE / "out"
CASE = 1500
CENTRE, LEFT, RIGHT, COLOUR = 17, 18, 19, 1
EXPECTED = ("555", (1, 3, 6, 7, 12), (32, 34, 35, 36, 37),
            (44, 45, 47, 48, 49))
EXPECTED_ROW_SHA = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
EXPECTED_BASE_SHA = "56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e"
EDGES = list(itertools.combinations(range(58), 2))
EI = {e: i for i, e in enumerate(EDGES)}


def lit(u, v, c=COLOUR):
    assert u != v
    return 4 * EI[tuple(sorted((u, v)))] + c + 1


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parse_cnf(path):
    lines = [s.strip() for s in path.read_text().splitlines()
             if s.strip() and not s.lstrip().startswith("c ")]
    tag, kind, nv, nc = lines[0].split()
    assert (tag, kind) == ("p", "cnf")
    clauses = []
    for line in lines[1:]:
        fields = line.split()
        assert fields[-1] == "0"
        clauses.append(tuple(map(int, fields[:-1])))
    assert len(clauses) == int(nc)
    assert all(0 not in clause for clause in clauses)
    return int(nv), clauses


def sinz_at_most_k(xs, first_aux, k):
    """Generalized Sinz sequential counter; states record prefix counts."""
    n = len(xs)
    assert n >= 1 and k >= 1
    if n == 1 or k >= n:
        return [], first_aux
    s = [[None] + [first_aux + k*i + j for j in range(k)]
         for i in range(n-1)]
    next_aux = first_aux + k*(n-1)
    clauses = [(-xs[0], s[0][1])]
    for i in range(1, n-1):
        clauses.append((-xs[i], s[i][1]))
        clauses.append((-s[i-1][1], s[i][1]))
    for i in range(1, n):
        clauses.append((-xs[i], -s[i-1][k]))
    for i in range(1, n-1):
        for j in range(2, k+1):
            clauses.append((-xs[i], -s[i-1][j-1], s[i][j]))
            clauses.append((-s[i-1][j], s[i][j]))
    return clauses, next_aux


def sinz_at_most_2(xs, first_aux):
    return sinz_at_most_k(xs, first_aux, 2)


def eval_clause(clause, values):
    return any(values.get(abs(token), False) == (token > 0) for token in clause)


def counter_exhaustive_check():
    """Exhaust input and state assignments for n<=6 and bounds k<=3."""
    records = []
    for n in range(1, 7):
        for k in range(1, min(n, 3)+1):
            xs = list(range(1, n+1))
            clauses, end = sinz_at_most_k(xs, n+1, k)
            states = list(range(n+1, end))
            # Test CNF satisfiability, not just one canonical assignment.
            for mask in range(1 << n):
                values = {i+1: bool(mask >> i & 1) for i in range(n)}
                possible = False
                for smask in range(1 << len(states)):
                    values.update({v: bool(smask >> j & 1)
                                   for j, v in enumerate(states)})
                    if all(eval_clause(c, values) for c in clauses):
                        possible = True
                        break
                assert possible == (mask.bit_count() <= k), (n, k, mask, possible)
            # Independently witness the required existential extension.
            for mask in range(1 << n):
                values = {i+1: bool(mask >> i & 1) for i in range(n)}
                for i in range(n-1):
                    prefix = sum(bool(mask >> j & 1) for j in range(i+1))
                    for j in range(1, k+1):
                        values[n+1+k*i+j-1] = prefix >= j
                if mask.bit_count() <= k:
                    assert all(eval_clause(c, values) for c in clauses), (n, k, mask)
            records.append({"n": n, "k": k, "input_assignments": 1 << n,
                            "state_variables": len(states), "clauses": len(clauses),
                            "equivalence": "CNF satisfiable iff at most k inputs are true",
                            "tested_all_input_and_state_assignments": True})
    return records


def main():
    OUT.mkdir(exist_ok=True)
    K = load_module("frozen_case_encoder", ENCODER)
    nv, row = K.parse_cnf(ROW)
    assert (nv, len(row)) == (17847, 169339)
    assert sha(ROW) == EXPECTED_ROW_SHA
    nv2, independent_row = parse_cnf(ROW)
    assert nv2 == nv and independent_row == [tuple(c) for c in row]
    case = K.case_list(row)[CASE]
    assert case == EXPECTED, (case, EXPECTED)
    units = list(K.case_pins(case))
    assert len(units) == 47 and len(set(units)) == 47
    zset = (0,) + tuple(case[1]) + tuple(case[2]) + tuple(case[3])
    assert len(zset) == 16 and len(set(zset)) == 16

    # Independently decode all case indicators and fixed Z_17=N_1(17).
    assert set(units[:4]) == {K.guard(v) for v in (17, 18, 19, 20)}
    unit_set = set(units)
    outside_class1 = list(range(1, 16)) + list(range(30, 58))
    assert len(outside_class1) == 43
    for y in outside_class1:
        assert (lit(17, y) if y in zset else -lit(17, y)) in unit_set
    for y in zset:
        if y != 0:
            assert lit(17, y) in unit_set
        else:
            assert (lit(17, 0),) in independent_row

    # Root units and triangle clauses prove 17,18,19 pairwise non-colour-1.
    rowset = {frozenset(c) for c in independent_row}
    for v in (17, 18, 19):
        assert (lit(0, v),) in independent_row
    for u, v in ((17, 18), (17, 19), (18, 19)):
        a, b, c = sorted((0, u, v))
        triangle = frozenset((-lit(a, b), -lit(a, c), -lit(b, c)))
        assert triangle in rowset, (u, v, triangle)

    # Exact previously OPEN parent: no caps, placement, lex or blocking clause.
    raw = ROW.read_text().splitlines()
    h = next(i for i, line in enumerate(raw) if line.startswith("p "))
    body = "\n".join(line.strip() for line in raw[h+1:] if line.strip()) + "\n"
    base_text = f"p cnf {nv} {len(row)+47}\n" + body + "".join(
        f"{u} 0\n" for u in units)
    base = OUT / "case1500-base.cnf"
    base.write_text(base_text)
    assert sha(base) == EXPECTED_BASE_SHA, (sha(base), EXPECTED_BASE_SHA)
    bnv, base_clauses = parse_cnf(base)
    assert bnv == nv and base_clauses[:len(row)] == independent_row
    assert [c[0] for c in base_clauses[len(row):]] == units

    # Centre and partners cannot occur in either difference: self membership
    # is impossible, and their three joining edges are non-colour-1.
    candidates = tuple(v for v in range(58)
                       if v not in set(zset) | {CENTRE, LEFT, RIGHT})
    assert len(candidates) == 39
    assert not set(candidates) & set(zset)
    q = {v: nv+1+i for i, v in enumerate(candidates)}
    added = []
    or_records = []
    for v in candidates:
        a, b, qv = lit(LEFT, v), lit(RIGHT, v), q[v]
        assert len({a, b, qv}) == 3 and max(a, b) <= 6612 and qv > nv
        definitions = [(-a, qv), (-b, qv), (a, b, -qv)]
        for av, bv, qval in itertools.product((False, True), repeat=3):
            vals = {a: av, b: bv, qv: qval}
            actual = all(eval_clause(c, vals) for c in definitions)
            assert actual == (qval == (av or bv)), (v, av, bv, qval)
        added.extend(definitions)
        or_records.append({"vertex": v, "left_literal": a,
                           "right_literal": b, "union_variable": qv})

    counter_start = nv + 1 + len(candidates)
    # At least 3 of 39 q variables is exactly at most 36 of their negations.
    # Applying Sinz directly to q would encode the opposite of Lemma D.
    counter, next_aux = sinz_at_most_k(
        [-q[v] for v in candidates], counter_start, len(candidates)-3)
    added.extend(counter)
    assert next_aux == nv + 1 + 39 + 38*36 == 19255
    maxvar = next_aux - 1
    assert len(counter) == 2703
    counter_checks = counter_exhaustive_check()
    formula_text = f"p cnf {maxvar} {len(base_clauses)+len(added)}\n" + body + "".join(
        f"{u} 0\n" for u in units) + "".join(
        " ".join(map(str, c)) + " 0\n" for c in added)
    formula = OUT / "case1500-D2-union-ge3.cnf"
    formula.write_text(formula_text)
    fnv, formula_clauses = parse_cnf(formula)
    assert fnv == maxvar
    assert formula_clauses[:len(base_clauses)] == base_clauses
    assert formula_clauses[len(base_clauses):] == [tuple(c) for c in added]
    assert all(max(map(abs, c), default=0) <= maxvar for c in formula_clauses)

    manifest = {
        "status": "BUILD AND FINITE SEMANTICS PASS; NO SOLVER VERDICT YET",
        "case": CASE, "case_tuple": case,
        "centre": CENTRE, "partners": [LEFT, RIGHT], "colour": COLOUR,
        "Z17": zset, "outside_difference_candidates": candidates,
        "mathematical_condition": "3 <= card((Z18 \\ Z17) union (Z19 \\ Z17))",
        "theorem": "K58.no_two_near_copy (contrapositive)",
        "row": str(ROW), "row_sha256": sha(ROW), "row_clauses": len(row),
        "base": str(base.relative_to(HERE)), "base_sha256": sha(base),
        "base_matches_previously_open_exact_parent": True,
        "base_is_plain_row_plus_47_units": True,
        "parent_units": len(units),
        "pairwise_noncolour1_root_triangle_clauses_present": True,
        "OR_semantics": "all 8 truth patterns per candidate enforce q <-> (a OR b)",
        "OR_records": or_records,
        "counter": {"encoding": "generalized Sinz at-most-36 on the 39 NEGATED q variables; exactly q-at-least-3",
                    "inputs": 39, "state_variables": 1368,
                    "auxiliary_range": [counter_start, maxvar],
                    "finite_checks": counter_checks,
                    "polarity": "at most 36 false q iff at least 3 true q"},
        "formula": str(formula.relative_to(HERE)),
        "formula_sha256": sha(formula),
        "formula_variables": fnv, "formula_clauses": len(formula_clauses),
        "added_clauses": len(added),
        "added_clause_length_histogram": {
            str(length): sum(len(c) == length for c in added)
            for length in sorted({len(c) for c in added})},
        "scope": "One exact open hard parent. UNSAT plus DRAT replay would close only case 1500; no timeout, SAT or OPEN changes any count.",
        "source_paths": {"row": str(ROW), "encoder": str(ENCODER)}
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k: v for k, v in manifest.items() if k != "OR_records"}, indent=2))


if __name__ == "__main__":
    main()
