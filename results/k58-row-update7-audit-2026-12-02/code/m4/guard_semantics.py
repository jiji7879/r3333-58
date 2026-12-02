#!/usr/bin/env python3
"""Tiny independent SAT controls for vertex 17's guarded counter block.

This does not solve the row.  It keeps only clauses explicitly guarded by
-11598 and adds independently generated totalizer cardinality constraints.
"""
import itertools
import json
import os
import pathlib
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

ROOT = pathlib.Path(os.environ.get("K58_REPO_ROOT", pathlib.Path(__file__).resolve().parents[3])).resolve()
ROW = ROOT / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
EDGES = list(itertools.combinations(range(58), 2))
EI = {e: i for i, e in enumerate(EDGES)}
def var(a, b, c):
    return 4 * EI[min(a, b), max(a, b)] + 1 + c

with ROW.open() as stream:
    header = next(stream).split()
    clauses = [[int(x) for x in line.split() if x != "0"]
               for line in stream if line.strip()]
guard = 11598
block = [c for c in clauses if -guard in c]
candidates = [var(17, y, 1) for y in list(range(1, 16)) + list(range(30, 58))]
assert len(candidates) == 43 and len(set(candidates)) == 43
assert var(17, 0, 1) not in candidates

def independent_atmost(lits, bound, top):
    result = CardEnc.atmost(lits, bound=bound, top_id=top,
                            encoding=EncType.totalizer)
    return result.clauses, result.nv

atmost13, top = independent_atmost(candidates, 13, max(map(abs, sum(block, []))))
# At least 14 positives is at most 29 negations.  This uses a separate
# totalizer in addition to the independently generated at-most-13 test.
atleast14, top = independent_atmost([-x for x in candidates], 29, top)
atmost14, top = independent_atmost(candidates, 14, top)

def run(name, extra, want):
    with Solver(bootstrap_with=block + extra) as solver:
        sat = solver.solve()
        model = set(solver.get_model() or [])
        count = sum(x in model for x in candidates) if sat else None
        assert sat == want, (name, sat, want)
        return {"test": name, "satisfiable": sat,
                "candidate_true_count_in_returned_model": count,
                "clauses": len(block) + len(extra)}

results = [
    run("guard alone (positive control)", [list([guard])], True),
    run("guard + independent at-most-13 => UNSAT", [list([guard])] + atmost13, False),
    run("no guard + independent at-most-13 => SAT", atmost13, True),
    run("guard + exact-14 constraints => SAT", [list([guard])] + atleast14 + atmost14, True),
]
result = {"guard": guard, "guarded_clauses": len(block),
          "candidate_count": len(candidates), "root_literal": var(17, 0, 1),
          "root_is_candidate": var(17, 0, 1) in candidates,
          "independent_encoding": "EncType.totalizer", "checks": results}
pathlib.Path(__file__).with_name("guard_semantics.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
