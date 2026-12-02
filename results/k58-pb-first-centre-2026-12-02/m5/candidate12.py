"""Unbranched, selector-guarded disjunction of the 12 normalized compact banks.

The construction below is the component independently accepted by m6 in
receipts/candidate12-acceptance.json.  This file packages the same component in
m5 and checks its accepted component hash, without invoking a solver.
"""
import hashlib
import itertools
import json
import os
import time

from controls import pb58w  # controls only locates the attachment; no solver
import compact_support as cs

ROOTS = {"U": (0, 1, 2), "T": (0, 1, 2, 4, 5, 6, 7, 9, 12)}
BRANCHES = tuple((k, r) for k in "UT" for r in ROOTS[k])
ACCEPTED_WITNESS_SHA256 = "a0acd6d5ed85b18340662a3f5ed052f68e736b38214d6cfcfa5ebbef2b86acfb"
ACCEPTED_COMPONENT_SHA256 = "313a058e2fcbae33a922e0111cd6a099d8baf69de996931ec6c5a262a5a99882"


def add_normal_form_witness(f, a, cells):
    """Return selector/decoder data for one projection-equivalent old witness.

    Exactly one (kind,root) selector is true and guards every clause of its
    palette-0 compact bank.  Inactive bank variables are all false in the
    forward model transfer.  Backwards, the unique active bank reconstructs an
    original kind/palette-0 selector, template colours and full placement.
    """
    selectors = {key: f.new() for key in BRANCHES}
    values = list(selectors.values())
    f.cl.append(values)
    f.cl.extend([-x, -y] for x, y in itertools.combinations(values, 2))
    metadata = {}
    for kind, root in BRANCHES:
        selector = selectors[kind, root]
        start = len(f.cl)
        meta = cs.add_fixed_witness(f, a, cells, kind, 0, root)
        for z in range(start, len(f.cl)):
            f.cl[z] = [-selector] + f.cl[z]
        metadata[kind, root] = meta
    return {"branches": BRANCHES, "selectors": selectors, "metadata": metadata}


def dimacs_sha256(f):
    h = hashlib.sha256()
    h.update(f"p cnf {f.top} {len(f.cl)}\n".encode("ascii"))
    for clause in f.cl:
        h.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
    return h.hexdigest()


def component_receipt():
    start = time.monotonic()
    cells = [list(range(1, 16)), list(range(16, 30)),
             list(range(30, 44)), list(range(44, 58))]
    f = pb58w.F(58)
    decoder = add_normal_form_witness(f, 2, cells)
    assert decoder["branches"] == BRANCHES and len(BRANCHES) == 12
    aux = f.top - 4 * len(f.pairs)
    assert aux == 12 + 12 * 196 == 2364
    assert len(f.cl) == 67 + 12 * 19362 == 232411
    digest = dimacs_sha256(f)
    component = hashlib.sha256(open(cs.__file__, "rb").read()).hexdigest()
    assert component == ACCEPTED_COMPONENT_SHA256
    assert digest == ACCEPTED_WITNESS_SHA256
    return {
        "status": "PASS_ACCEPTED_COMPONENT_IDENTITY_NOT_A_SOLVER_RUN",
        "branches": len(BRANCHES),
        "aux_vars_per_witness": aux,
        "clauses_per_witness": len(f.cl),
        "witness_only_dimacs_sha256": digest,
        "compact_component_sha256": component,
        "semantic_acceptance": "independently reconstructed in both directions by m6 candidate12_acceptance.py",
        "full_case_reference": "m6 receipts/full-case-U-U0-root0.json: 172629 vars, 1840112 clauses, SHA 4d3e2864...; BUILT_NOT_SOLVED",
        "old_witness_aux_vars": 972,
        "old_witness_clauses": 589295,
        "old_full_case_clauses": 3981416,
        "new_full_case_clauses": 1840112,
        "full_case_clause_reduction_percent": round(100 * (1 - 1840112 / 3981416), 6),
        "wall_seconds": round(time.monotonic() - start, 3),
        "solver_called": False,
    }


if __name__ == "__main__":
    result = component_receipt()
    path = os.path.join(os.path.dirname(__file__), "candidate12-receipt.json")
    with open(path, "w") as fh:
        json.dump(result, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print(json.dumps(result, indent=2, sort_keys=True))
