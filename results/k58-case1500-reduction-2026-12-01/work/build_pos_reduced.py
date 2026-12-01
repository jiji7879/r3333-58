#!/usr/bin/env python3
"""Reduced positive control for case 1500.

The certified positive branch is
    B50 = base + 50 placement units + full D layer (39 candidates, 2820 clauses).
Build the strictly smaller equivalent
    B46 = base + 46 placement units + D layer on the 28 surviving candidates.

Why they are equisatisfiable:
  * four placement literals (6267, 6315, 6397, 6433) are RUP consequences of
    base, so base + 46 units and base + 50 units have the same models;
  * for 11 candidates v = 16,20,21,22,23,24,25,26,27,28,29 both colour-1
    literals lit(18,v), lit(19,v) are refuted by unit propagation from base
    (work/probe-q.json), so q_v is false in every model and "at least 3 of 39"
    is "at least 3 of the other 28".

The D layer here is the same dual-Sinz scheme at at-most-25 of the 28 negated
q's, whose exactness at this parameter pair is checked by d28_semantics.py.
No solver verdict is asserted by this script; it only builds and audits.
"""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[2]
BD = REPO / "results/k58-case1500-positive-branch-2026-12-01/build_d_union.py"
_spec = importlib.util.spec_from_file_location("ua", HERE / "up_analyze.py")
ua = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ua)

ROW_VARS = 17847
CENTRE, LEFT, RIGHT = 17, 18, 19
EDGES = list(itertools.combinations(range(58), 2))
EI = {e: i for i, e in enumerate(EDGES)}
BASE = HERE / "case1500-base.cnf"
BASE_SHA = "56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e"
DROP4 = [6267, 6315, 6397, 6433]
DEAD11 = [16, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29]
P = ua.PLACEMENT_LITERALS


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def lit(u, v, c=1):
    return 4 * EI[tuple(sorted((u, v)))] + c + 1


def main():
    spec = importlib.util.spec_from_file_location("bd", BD)
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    assert sha(BASE) == BASE_SHA
    nv, base = ua.parse(BASE)
    assert (nv, len(base)) == (ROW_VARS, 169386)

    keep = [p for p in P if p not in DROP4]
    assert len(keep) == 46
    cand = [v for v in ua.CAND if v not in DEAD11]
    assert len(cand) == 28

    qvar = {v: nv + 1 + i for i, v in enumerate(cand)}
    clauses = list(base)
    clauses += [(p,) for p in keep]
    for v in cand:
        a, b, qv = lit(LEFT, v), lit(RIGHT, v), qvar[v]
        clauses += [(-a, qv), (-b, qv), (a, b, -qv)]
    first_aux = nv + 1 + len(cand)
    # at least 3 of the 28 q's is at most 25 of their negations
    sinz, end = bd.sinz_at_most_k([-qvar[v] for v in cand], first_aux, 25)
    clauses += sinz
    total_vars = end - 1
    out = HERE / "case1500-pos-reduced.cnf"
    with open(out, "w") as fh:
        fh.write(f"p cnf {total_vars} {len(clauses)}\n")
        for c in clauses:
            fh.write(" ".join(map(str, c)) + " 0\n")
    nv2, back = ua.parse(out)
    assert nv2 == total_vars and back == clauses

    rec = {
        "formula": out.name, "sha256": sha(out),
        "variables": total_vars, "clauses": len(clauses),
        "composition": {"base": len(base), "placement_units": len(keep),
                        "or_definitions": 3 * len(cand),
                        "counter_clauses": len(sinz)},
        "dropped_placement_units_RUP": DROP4,
        "dropped_D_candidates_forced_false": DEAD11,
        "D_support": {"full": 39, "reduced": len(cand)},
        "counter": {"scheme": "dual Sinz at-most-k on the negated q's",
                    "k": 25, "state_variables": end - first_aux},
        "equisatisfiable_with": {
            "formula": "case1500-pos-D2-union-ge3.cnf",
            "sha256": "4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441",
            "clauses": 172256},
        "size_change": {"clauses": len(clauses) - 172256,
                        "variables": total_vars - 19254},
        "solver_verdict": "none asserted by this script; see the pilot record",
        "scope": "positive control only, not an exclusion",
    }
    (HERE / "pos-reduced-record.json").write_text(json.dumps(rec, indent=2) + "\n")
    print(json.dumps(rec, indent=2))


if __name__ == "__main__":
    main()
