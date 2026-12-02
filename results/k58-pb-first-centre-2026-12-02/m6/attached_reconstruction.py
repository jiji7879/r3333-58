"""Reconstruct useful valuations for pb58w.F.witness without solving it.

Only the variable layout documented by allocation order is used.  The returned
physical assignment and auxiliary assignment can be checked by an independent
clause evaluator.  This is a semantic receipt, not a solver certificate.
"""
import argparse
import importlib.util
import hashlib
import json
from pathlib import Path

import semantic as sem

PAIRS = tuple((i, j) for i in range(15) for j in range(i + 1, 15))


def load_attached(path):
    path = Path(path).resolve()
    spec = importlib.util.spec_from_file_location("m6_supplied_witness", path / "pb58w.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def witness_layout(f):
    first = 4 * (58 * 57 // 2) + 1
    sel = {(k, pi): first + pi + (6 if k == "T" else 0)
           for k in "UT" for pi in range(6)}
    assert len(set(sel.values())) == 12
    tc0 = first + 12
    tc = {(i, j, c): tc0 + 3 * z + c
          for z, (i, j) in enumerate(PAIRS) for c in range(3)}
    y0 = tc0 + 3 * len(PAIRS)
    return sel, tc, y0


def reconstruct(f, cands, colours, centre, kind, pi, placement, validate=True):
    """Return positive literals; negative controls may skip semantic validation."""
    if validate:
        assert sem.valid_embedding(sem.T15[kind], sem.PALETTES[pi], colours,
                                   centre, cands, placement)
    sel, tc, y0 = witness_layout(f)
    positive = {f.e(u, v, colours[u][v]) for u in range(58) for v in range(u + 1, 58)}
    positive.add(sel[kind, pi])
    cands = tuple(cands)
    index = {v: z for z, v in enumerate(cands)}
    for i, j in PAIRS:
        positive.add(tc[i, j, sem.PALETTES[pi][sem.T15[kind][i][j]]])
    for i, v in enumerate(placement):
        # y allocation order is candidate-major, then template position.
        positive.add(y0 + 15 * index[v] + i)
    return positive


def evaluate(clauses, positive, limit=20):
    bad = []
    for z, clause in enumerate(clauses):
        if not any(lit in positive if lit > 0 else -lit not in positive
                   for lit in clause):
            bad.append(z)
            if len(bad) == limit:
                break
    return bad


def canonical_dimacs(clauses, nv, include_header=True):
    lines = []
    if include_header:
        lines.append(f"p cnf {nv} {len(clauses)}\n")
    lines.extend(" ".join(map(str, clause)) + " 0\n" for clause in clauses)
    return "".join(lines).encode("ascii")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("attachment_dir", type=Path)
    ap.add_argument("--kind", choices="UT", default="U")
    ap.add_argument("--palette", type=int, default=0)
    ap.add_argument("--root-position", type=int, default=0)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    supplied = load_attached(args.attachment_dir)
    # Identity against a separately coded template, before any clause checks.
    assert all(tuple(map(tuple, supplied.T15[k])) == sem.T15[k] for k in "UT")
    assert tuple(supplied.PERMS) == sem.PALETTES
    E, centre, cands, place, _ = sem.case_colouring(
        "U", args.kind, args.palette, args.root_position)
    f = supplied.F(58)
    f.witness(centre, cands)
    positive = reconstruct(f, cands, E, centre, args.kind, args.palette, place)
    bad = evaluate(f.cl, positive)
    assert not bad, bad
    # Exactly one chosen selector/tc per pair and one y per support/position.
    sel, tc, y0 = witness_layout(f)
    assert sum(v in positive for v in sel.values()) == 1
    assert sum(tc[i, j, c] in positive for i, j in PAIRS for c in range(3)) == 105
    assert sum(v >= y0 for v in positive) == 15
    expected_clauses = 589295
    receipt = {
        "kind": args.kind, "palette": args.palette,
        "root_position": args.root_position, "centre": centre,
        "candidate_sha256": hashlib.sha256(repr(cands).encode()).hexdigest(),
        "variables_through_witness": f.top,
        "new_variables": f.top - 6612,
        "clauses": len(f.cl), "expected_clauses": expected_clauses,
        "placement": place, "bad_clauses": bad,
        "status": "EXPLICIT_SATISFYING_VALUATION_NOT_SOLVER_EVIDENCE",
    }
    assert len(f.cl) == expected_clauses, len(f.cl)
    text = json.dumps(receipt, indent=2) + "\n"
    if args.output:
        args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
