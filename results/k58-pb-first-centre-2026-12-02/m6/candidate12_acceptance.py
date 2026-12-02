"""Two-direction acceptance of a selector-guarded 12-bank candidate.

This is an m6 test adapter around m5's accepted fixed bank, not a solver run.
"""
import argparse
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import semantic as sem
import attached_reconstruction as ar


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, Path(path).resolve())
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def physical_literals(f, E):
    return {f.e(u, v, E[u][v]) for u in range(58) for v in range(u + 1, 58)}


def dimacs_sha256(f):
    h = hashlib.sha256()
    h.update(f"p cnf {f.top} {len(f.cl)}\n".encode("ascii"))
    for clause in f.cl:
        h.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
    return h.hexdigest()


def add_candidate12(f, a, cells, cs, active_y=False):
    """Assemble the disjunction; optionally force inactive-bank y variables false."""
    roots = {"U": (0, 1, 2), "T": (0, 1, 2, 4, 5, 6, 7, 9, 12)}
    branches = [(k, r) for k in "UT" for r in roots[k]]
    selectors = {key: f.new() for key in branches}
    f.cl.append(list(selectors.values()))
    values = list(selectors.values())
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            f.cl.append([-values[i], -values[j]])
    metadata = {}
    for kind, root in branches:
        selector = selectors[kind, root]
        start = len(f.cl)
        meta = cs.add_fixed_witness(f, a, cells, kind, 0, root)
        if active_y:
            new_clauses = f.cl[start:]
            for clause in new_clauses:
                # The only clauses which require a branch guard are red->mapped
                # (negative physical literal followed by positive y literals)
                # and position coverage (entirely positive y literals).
                red_to_mapped = (clause[0] < 0 and abs(clause[0]) <= 6612
                                 and all(lit > 0 for lit in clause[1:]))
                position_coverage = all(lit > 0 for lit in clause)
                if red_to_mapped or position_coverage:
                    clause.insert(0, -selector)
            f.cl[start:] = new_clauses
            for lit in meta["y"].values():
                f.cl.append([-lit, selector])
        else:
            for z in range(start, len(f.cl)):
                f.cl[z] = [-selector] + f.cl[z]
        metadata[kind, root] = meta
    return {"branches": branches, "selectors": selectors, "metadata": metadata}


def valuation(f, decoder, E, selected, placement):
    positive = physical_literals(f, E)
    positive.add(decoder["selectors"][selected])
    meta = decoder["metadata"][selected]
    assert placement[selected[1]] == 0
    for i, v in enumerate(placement):
        if i != selected[1]:
            positive.add(meta["y"][v, i])
    return positive


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--attachments", type=Path,
                    default=Path("../../../attachments/see-what-you-can-qcx4"))
    ap.add_argument("--candidate-component", type=Path,
                    default=Path("../m5/compact_support.py"))
    ap.add_argument("--active-y", action="store_true",
                    help="force each inactive bank's y variables false")
    ap.add_argument("--output", type=Path,
                    default=Path("receipts/candidate12-acceptance.json"))
    args = ap.parse_args()
    sys.path.insert(0, str(args.attachments.resolve()))
    pb58w = load("m6_candidate12_pb58w", args.attachments / "pb58w.py")
    cs = load("m6_candidate12_compact", args.candidate_component)
    start = time.process_time()
    normalizers = {}
    realizers = {}
    for kind in "UT":
        autos = list(sem.isomorphisms(sem.T15[kind], sem.T15[kind]))
        for r in range(15):
            target = min(g[r] for g in autos)
            normalizers[kind, r] = next(g for g in autos if g[r] == target)
        for pi, p in enumerate(sem.PALETTES):
            realizers[kind, pi] = list(sem.isomorphisms(
                sem.T15[kind], sem.T15[kind], p, limit=1))[0]

    cells = [list(range(1, 16)), list(range(16, 30)),
             list(range(30, 44)), list(range(44, 58))]
    f = pb58w.F(58)
    dec = add_candidate12(f, 2, cells, cs, active_y=args.active_y)
    expected_clauses = 234763 if args.active_y else 232411
    assert f.top - 6612 == 2364
    assert len(f.cl) == expected_clauses, len(f.cl)
    candidate_sha = dimacs_sha256(f)

    # Every source fixed branch produces an explicit satisfying new valuation.
    old_to_new = 0
    reached = set()
    for kind in "UT":
        for pi in range(6):
            q = realizers[kind, pi]
            for old_root in range(15):
                E, a, cands, old, _ = sem.case_colouring("U", kind, pi, old_root)
                h = normalizers[kind, q[old_root]]
                selected = (kind, h[q[old_root]])
                new = [None] * 15
                for i in range(15):
                    new[h[q[i]]] = old[i]
                new = tuple(new)
                assert sem.valid_embedding(sem.T15[kind], sem.PALETTES[0],
                                           E, a, cands, new)
                positive = valuation(f, dec, E, selected, new)
                bad = ar.evaluate(f.cl, positive)
                assert not bad, (kind, pi, old_root, selected, bad)
                old_to_new += 1
                reached.add(selected)
    assert reached == set(dec["branches"]) and len(reached) == 12

    # Every selected new bank reconstructs to an explicit old-CNF valuation.
    new_to_old = 0
    original_sha = None
    for selected in dec["branches"]:
        kind, root = selected
        E, a, cands, placement, _ = sem.case_colouring("U", kind, 0, root)
        positive = valuation(f, dec, E, selected, placement)
        assert not ar.evaluate(f.cl, positive), (selected, "candidate")
        old_f = pb58w.F(58)
        old_f.witness(a, cands)
        old_positive = ar.reconstruct(old_f, cands, E, a, kind, 0, placement)
        assert not ar.evaluate(old_f.cl, old_positive), (selected, "original")
        if original_sha is None:
            original_sha = dimacs_sha256(old_f)
        new_to_old += 1

    raw = json.dumps({
        "status": "PASS_TWO_DIRECTION_EXPLICIT_VALUATIONS_NOT_SOLVER_VERDICTS",
        "mode": "inactive-y-bridges" if args.active_y else "all-clauses-selector-guarded",
        "old_fixed_branches_to_new": old_to_new,
        "new_selected_banks_to_old": new_to_old,
        "normalized_targets_reached": len(reached),
        "candidate_aux_vars_per_witness": f.top - 6612,
        "candidate_clauses_per_witness": len(f.cl),
        "candidate_literals_per_witness": sum(map(len, f.cl)),
        "candidate_witness_only_dimacs_sha256": candidate_sha,
        "candidate_witness_only_dimacs_header": f"p cnf {f.top} {len(f.cl)}",
        "original_aux_vars_per_witness": 972,
        "original_clauses_per_witness": 589295,
        "original_U_root0_witness_only_dimacs_sha256": original_sha,
        "predicted_six_witness_case": {
            "base_clauses_without_witnesses": 445646,
            "old_clauses": 445646 + 6 * 589295,
            "new_clauses": 445646 + 6 * expected_clauses,
            "new_minus_old_aux_witness_vars": 6 * (2364 - 972),
        },
        "component_sha256": hashlib.sha256(args.candidate_component.read_bytes()).hexdigest(),
        "process_cpu_seconds": round(time.process_time() - start, 6),
        "solver_runs": 0,
        "case_scope": "Local witness formula only; no K58 case solved or timed.",
    }, indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(raw)
    print("sha256", hashlib.sha256(raw.encode()).hexdigest())
    hard = f.top - 6612 == 2364 and len(f.cl) == expected_clauses
    assert hard and old_to_new == 180 and new_to_old == 12
    print(raw, end="")


if __name__ == "__main__":
    main()
