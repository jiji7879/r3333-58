#!/usr/bin/env python3
"""Case 1500: exact compact re-encoding of the D2 outside-union layer.

The certified full-D layer is
  (i) 39 definitions q_v <-> (e(18,v) colour 1 OR e(19,v) colour 1)   [117 clauses]
  (ii) a generalised Sinz at-most-36 counter on the 39 NEGATED q variables
       [1368 auxiliary variables, 2703 clauses]
which together force |(Z18\\Z17) union (Z19\\Z17)| >= 3.

This script rebuilds, from scratch and independently, the same base formula and
the same certified full-D formulas (SHA-256 checked against the retained
artefacts), then emits a *projection-equivalent* compact layer:
  (i) the identical 39 definitions
  (ii) an exact two-direction sequential counter for "at least 3 of 39"
       over the positive q variables  [117 auxiliary variables, 423 clauses]

Both layers have the same models projected onto the row variables: q is pinned
to a_v OR b_v in both, and both force at least three true q.  See
semantics_compact.py for the machine checks (exhaustive on reduced instances,
canonical-extension check for n = 39, and a Kissat UNSAT check of the
counter conjoined with "at most 2 true").
"""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
ENCODER = REPO / "results/k58-pin-node-closures-2026-11-30/code/k58m7.py"
SENDER = (REPO / "research/k58-row-00457a253b04/K58-row-update-2/"
          "sender_cases/sender_cases.py")
PLACEMENT = HERE / "placements/1500.json"
OUT = HERE / "out"

CASE = 1500
CENTRE, LEFT, RIGHT, COLOUR = 17, 18, 19, 1
EXPECTED_CASE = ("555", (1, 3, 6, 7, 12), (32, 34, 35, 36, 37),
                 (44, 45, 47, 48, 49))
EXPECTED = {
    "row_sha": "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71",
    "base_sha": "56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e",
    "fullD_sha": "737ca07694afbfa1967300e56029ac5959e12464dd8cd9ee24dae616c6e7aca3",
    "posbase_sha": "d3a930594cde4d4bb0d37eac75a7fc8508b15f99867d07f1b19e412be903c03f",
    "negbase_sha": "cc30268cf02f9098e1a5ee80688a681868df1ae932ed8a21334689e6edccc37e",
    "posD_sha": "4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441",
    "negD_sha": "222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9",
}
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
    assert (tag, kind) == ("p", "cnf"), lines[0]
    clauses = []
    for line in lines[1:]:
        fields = line.split()
        assert fields[-1] == "0"
        clauses.append(tuple(map(int, fields[:-1])))
    assert len(clauses) == int(nc), (len(clauses), nc)
    return int(nv), clauses


def write_cnf(path, nv, clauses):
    with open(path, "w") as f:
        f.write(f"p cnf {nv} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str, c)) + " 0\n")


# ---------------------------------------------------------------- full layer
def sinz_at_most_k(xs, first_aux, k):
    """Generalised Sinz sequential counter, verbatim behaviour of the
    certified builder (state s[i][j] = prefix of length i+1 has >= j trues)."""
    n = len(xs)
    assert n >= 1 and k >= 1
    if n == 1 or k >= n:
        return [], first_aux
    s = [[None] + [first_aux + k * i + j for j in range(k)]
         for i in range(n - 1)]
    next_aux = first_aux + k * (n - 1)
    clauses = [(-xs[0], s[0][1])]
    for i in range(1, n - 1):
        clauses.append((-xs[i], s[i][1]))
        clauses.append((-s[i - 1][1], s[i][1]))
    for i in range(1, n):
        clauses.append((-xs[i], -s[i - 1][k]))
    for i in range(1, n - 1):
        for j in range(2, k + 1):
            clauses.append((-xs[i], -s[i - 1][j - 1], s[i][j]))
            clauses.append((-s[i - 1][j], s[i][j]))
    return clauses, next_aux


# ------------------------------------------------------------- compact layer
def at_least_k_counter(xs, first_aux, k, tagged=False):
    """Exact (two-direction) sequential counter for "at least k of xs" true.

    State t[i][j] (i = 1..n = prefix length i, j = 1..k) is forced to be
    equivalent to "prefix of length i contains at least j true xs".  The last
    prefix is the whole input, so no input is dropped.

    Returns (clauses, next_aux) or, with tagged=True, (clauses, next_aux, tags)
    where tags[i] names the clause template that produced clauses[i].
    """
    n = len(xs)
    assert n >= k >= 1
    t = {i: {j: first_aux + k * (i - 1) + j - 1 for j in range(1, k + 1)}
         for i in range(1, n + 1)}
    clauses, tags = [], []

    def add(clause, tag):
        clauses.append(tuple(clause))
        tags.append(tag)

    # prefix of length 1: t[1][1] <-> xs[0], t[1][j] false for j >= 2
    add((-xs[0], t[1][1]), ("base", 1, 1))
    add((-t[1][1], xs[0]), ("base", 2, 1))
    for j in range(2, k + 1):
        add((-t[1][j],), ("base", 3, j))
    # extension steps: prefix i-1 -> prefix i
    for i in range(2, n + 1):
        x = xs[i - 1]
        for j in range(1, k + 1):
            if j == 1:
                add((-x, t[i][1]), ("fwd", i, j))
            else:
                add((-x, -t[i - 1][j - 1], t[i][j]), ("fwd", i, j))
            add((-t[i - 1][j], t[i][j]), ("carry", i, j))
            if j >= 2:
                # t[i][j] -> t[i-1][j] OR (t[i-1][j-1] AND x): two clauses
                add((-t[i][j], t[i - 1][j], t[i - 1][j - 1]), ("revA", i, j))
                add((-t[i][j], t[i - 1][j], x), ("revB", i, j))
            else:
                add((-t[i][j], t[i - 1][j], x), ("revA", i, j))
    add((t[n][k],), ("unit", n, k))
    if tagged:
        return clauses, first_aux + k * n, tags
    return clauses, first_aux + k * n


def at_least_k_combo(xs, k):
    """Auxiliary-free, propagation-complete encoding of "at least k of xs".

    at_least_k(x)  <=>  at_most_(n-k)(not x), and the combination encoding of
    at-most-m over n literals is: for every (m+1)-subset S of positions, the
    clause "some literal of S is false".  Negating gives, for every
    (n-k+1)-subset T, the clause (OR of xs over T).  That clause set is
    propagation-complete (GAC) for the cardinality bound and uses no auxiliary
    variables.
    """
    n = len(xs)
    assert n >= k >= 1
    width = n - k + 1
    return [tuple(xs[i] for i in subset)
            for subset in itertools.combinations(range(n), width)]


def eval_clause(clause, values):
    return any(values.get(abs(token), False) == (token > 0) for token in clause)


def main():
    OUT.mkdir(exist_ok=True)
    assert sha(ROW) == EXPECTED["row_sha"]
    nv, row = parse_cnf(ROW)
    assert (nv, len(row)) == (17847, 169339)

    K = load_module("frozen_case_encoder", ENCODER)
    case = K.case_list(row)[CASE]
    assert case == EXPECTED_CASE, case
    units = list(K.case_pins(case))
    assert len(units) == 47 and len(set(units)) == 47

    # ---- base formula: exactly the plain row + 47 case units
    raw = ROW.read_text().splitlines()
    h = next(i for i, line in enumerate(raw) if line.startswith("p "))
    body = "\n".join(line.strip() for line in raw[h + 1:] if line.strip()) + "\n"
    base_path = OUT / "case1500-base.cnf"
    base_path.write_text(f"p cnf {nv} {len(row) + 47}\n" + body +
                         "".join(f"{u} 0\n" for u in units))
    assert sha(base_path) == EXPECTED["base_sha"], sha(base_path)
    bnv, base = parse_cnf(base_path)
    assert bnv == nv and base[:len(row)] == row

    # ---- candidate set and the 39 union definitions (identical in both layers)
    zset = (0,) + tuple(case[1]) + tuple(case[2]) + tuple(case[3])
    assert len(zset) == 16 and len(set(zset)) == 16
    candidates = tuple(v for v in range(58)
                       if v not in set(zset) | {CENTRE, LEFT, RIGHT})
    assert len(candidates) == 39
    q = {v: nv + 1 + i for i, v in enumerate(candidates)}
    definitions = []
    or_records = []
    for v in candidates:
        a, b, qv = lit(LEFT, v), lit(RIGHT, v), q[v]
        assert max(a, b) <= 6612 and qv > nv
        definitions.extend([(-a, qv), (-b, qv), (a, b, -qv)])
        or_records.append({"vertex": v, "a": a, "b": b, "q": qv})
    # exhaustive: q <-> (a OR b) for all 8 patterns of (a, b, q)
    for rec in or_records:
        d = [(-rec["a"], rec["q"]), (-rec["b"], rec["q"]),
             (rec["a"], rec["b"], -rec["q"])]
        for av, bv, qv in itertools.product((False, True), repeat=3):
            vals = {rec["a"]: av, rec["b"]: bv, rec["q"]: qv}
            assert all(eval_clause(c, vals) for c in d) == (qv == (av or bv))
    assert len(definitions) == 117

    # ---- certified full-D layer, rebuilt and identity-checked
    full_counter, next_aux = sinz_at_most_k([-q[v] for v in candidates],
                                           nv + 1 + 39, 36)
    assert next_aux - 1 == 19254 and len(full_counter) == 2703
    full_layer = definitions + full_counter
    full_path = OUT / "case1500-D2-union-ge3.cnf"
    write_cnf(full_path, 19254, base + full_layer)
    assert sha(full_path) == EXPECTED["fullD_sha"], sha(full_path)

    # ---- placement (50 unpinned literals) reproduced from the retained data
    data = json.loads(PLACEMENT.read_text())
    assert data["case"] == CASE and tuple(data["A"]) == case[1]
    assert tuple(data["C"]) == case[2] and tuple(data["D"]) == case[3]
    P = load_module("sender_cases", SENDER)
    _, _, pins = P.load(ROW)
    placement = data["placements"][0]
    assert len(placement) == 120
    lits = [P.var(u, v, c) for u, v, c in placement if (u, v) not in pins]
    assert len(lits) == 50 and len(set(lits)) == 50

    pos_base = base + [(u,) for u in lits]
    neg_base = base + [tuple(-u for u in lits)]
    pb, nb = OUT / "case1500-pos-base.cnf", OUT / "case1500-neg-base.cnf"
    write_cnf(pb, nv, pos_base)
    write_cnf(nb, nv, neg_base)
    assert sha(pb) == EXPECTED["posbase_sha"]
    assert sha(nb) == EXPECTED["negbase_sha"]
    pos_full = OUT / "case1500-pos-D2-union-ge3.cnf"
    neg_full = OUT / "case1500-neg-D2-union-ge3.cnf"
    write_cnf(pos_full, 19254, pos_base + full_layer)
    write_cnf(neg_full, 19254, neg_base + full_layer)
    assert sha(pos_full) == EXPECTED["posD_sha"]
    assert sha(neg_full) == EXPECTED["negD_sha"]

    # ---- compact layer: same definitions, exact at-least-3 counter on q
    comp_counter, comp_next = at_least_k_counter([q[v] for v in candidates],
                                                 nv + 1 + 39, 3)
    comp_maxvar = comp_next - 1
    assert comp_maxvar == nv + 39 + 117, comp_maxvar
    compact_layer = definitions + comp_counter
    records = {}
    for name, brbase in (("pos", pos_base), ("neg", neg_base),
                         ("plain", base)):
        out = OUT / f"case1500-{name}-compact-ge3.cnf"
        write_cnf(out, comp_maxvar, brbase + compact_layer)
        cnv, cl = parse_cnf(out)
        assert cnv == comp_maxvar and cl[:len(brbase)] == brbase
        assert cl[len(brbase):] == [tuple(c) for c in compact_layer]
        assert all(max(map(abs, c), default=0) <= comp_maxvar for c in cl)
        records[name] = {"path": out.name, "sha256": sha(out),
                         "variables": cnv, "clauses": len(cl),
                         "base_clauses": len(brbase),
                         "layer_clauses": len(compact_layer)}

    # ---- auxiliary-free propagation-complete layer (combination encoding)
    combo_layer = definitions + at_least_k_combo([q[v] for v in candidates], 3)
    combo_records = {}
    for name, brbase in (("pos", pos_base), ("neg", neg_base),
                         ("plain", base)):
        out = OUT / f"case1500-{name}-combo-ge3.cnf"
        write_cnf(out, nv + 39, brbase + combo_layer)
        cnv, cl = parse_cnf(out)
        assert cnv == nv + 39 and cl[:len(brbase)] == brbase
        assert cl[len(brbase):] == [tuple(c) for c in combo_layer]
        combo_records[name] = {"path": out.name, "sha256": sha(out),
                               "variables": cnv, "clauses": len(cl),
                               "base_clauses": len(brbase),
                               "layer_clauses": len(combo_layer)}
    # ---- portfolio: compact counter AND the redundant combination clauses
    # over the same q variables.  Both are exact encodings of the same
    # condition, so their conjunction is exact too; the redundant long clauses
    # supply the boundary inference the 3-track counter only gets by search.
    portfolio_layer = (definitions + comp_counter +
                       at_least_k_combo([q[v] for v in candidates], 3))
    portfolio_records = {}
    for name, brbase in (("pos", pos_base), ("neg", neg_base),
                         ("plain", base)):
        out = OUT / f"case1500-{name}-portfolio-ge3.cnf"
        write_cnf(out, comp_maxvar, brbase + portfolio_layer)
        cnv, cl = parse_cnf(out)
        assert cnv == comp_maxvar and cl[:len(brbase)] == brbase
        assert cl[len(brbase):] == [tuple(c) for c in portfolio_layer]
        portfolio_records[name] = {"path": out.name, "sha256": sha(out),
                                   "variables": cnv, "clauses": len(cl),
                                   "base_clauses": len(brbase),
                                   "layer_clauses": len(portfolio_layer)}
    manifest = {
        "portfolio_D_layer": {"encoding": "39 OR defs + compact counter + "
                                         "redundant combination clauses",
                             "aux_vars": 39 + 117,
                             "clauses": len(portfolio_layer),
                             "total_variables": comp_maxvar},
        "portfolio_formulas": portfolio_records,
        "combo_D_layer": {"encoding": "39 OR defs + auxiliary-free "
                                      "propagation-complete combination encoding "
                                      "of at least 3 of 39",
                          "aux_vars": 39,
                          "clauses": 117 + len(combo_layer) - 117,
                          "total_variables": nv + 39},
        "combo_formulas": combo_records,
        "case": CASE,
        "row": str(ROW), "row_sha256": sha(ROW),
        "certified_full_objects_rebuilt_and_identity_checked": True,
        "full_D_layer": {"encoding": "39 OR defs + Sinz at-most-36 on 39 "
                                     "negated q; at least 3 true q",
                         "aux_vars": 39 + 1368, "clauses": 117 + 2703,
                         "total_variables": 19254},
        "compact_D_layer": {"encoding": "39 OR defs (identical clauses) + exact "
                                        "two-direction sequential counter for "
                                        "at least 3 true q",
                            "aux_vars": 39 + 117,
                            "clauses": 117 + len(comp_counter),
                            "counter_aux_range": [nv + 40, comp_maxvar],
                            "total_variables": comp_maxvar,
                            "aux_vars_removed": 1368 - 117,
                            "counter_clauses_removed": 2703 - len(comp_counter)},
        "candidates": list(candidates), "candidate_count": len(candidates),
        "placement_literals": lits,
        "formulas": records,
        "full_formula_identities_matched": EXPECTED,
    }
    (HERE / "build-compact-manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k: v for k, v in manifest.items()
                      if k != "candidates"}, indent=2))


if __name__ == "__main__":
    main()
