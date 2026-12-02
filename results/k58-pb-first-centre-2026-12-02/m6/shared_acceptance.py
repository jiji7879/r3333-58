"""Independent semantic acceptance of m2's ROOT shared-role candidate."""
import argparse
import copy
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import semantic as sem
import attached_reconstruction as ar
import candidate12_acceptance as ca


def load(name, path):
    return ca.load(name, path)


def shared_valuation(f, keys, E, kind, root, placement):
    sel, kind_u, y = keys
    positive = ca.physical_literals(f, E)
    positive.add(sel[kind, root])
    if kind == "U":
        positive.add(kind_u)
    assert placement[root] == 0
    for i, v in enumerate(placement):
        if v != 0:
            positive.add(y[v, i])
    return positive


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--attachments", type=Path,
                    default=Path("../../../attachments/see-what-you-can-qcx4"))
    ap.add_argument("--m2-dir", type=Path, default=Path("../m2"))
    ap.add_argument("--output", type=Path, default=Path("receipts/shared-acceptance.json"))
    args = ap.parse_args()
    start = time.process_time()
    sys.path.insert(0, str(args.m2_dir.resolve()))
    sys.path.insert(0, str(args.attachments.resolve()))
    rs = load("m6_shared_candidate", args.m2_dir / "root_shared.py")
    pb58w = load("m6_shared_pb58w", args.attachments / "pb58w.py")
    outside = [0] + list(range(16, 58))
    root_colour = {x: c for c, xs in ((1, range(16, 30)), (2, range(30, 44)),
                                      (3, range(44, 58))) for x in xs}
    a = 2
    new = pb58w.F(58)
    keys = rs.root_shared_witness(new, a, outside, root_colour,
                                  return_metadata=True)[:3]
    old = pb58w.F(58)
    old.witness(a, outside)
    new_vars, new_clauses = new.top - 6612, len(new.cl)
    assert (new_vars, new_clauses) == (643, 160933)
    assert (old.top - 6612, len(old.cl)) == (972, 589295)
    for x, c in root_colour.items():
        old.cl.append([old.e(0, x, c)])
        new.cl.append([new.e(0, x, c)])
    old.cl.append([old.e(a, 0, 0)])
    new.cl.append([new.e(a, 0, 0)])
    witness_sha = ca.dimacs_sha256(new)

    normalizers, realizers = {}, {}
    for kind in "UT":
        autos = list(sem.isomorphisms(sem.T15[kind], sem.T15[kind]))
        for r in range(15):
            target = min(g[r] for g in autos)
            normalizers[kind, r] = next(g for g in autos if g[r] == target)
        for pi, p in enumerate(sem.PALETTES):
            realizers[kind, pi] = list(sem.isomorphisms(
                sem.T15[kind], sem.T15[kind], p, limit=1))[0]

    reached, forward = set(), 0
    for kind in "UT":
        for pi in range(6):
            q = realizers[kind, pi]
            for old_root in range(15):
                E, centre, cands, source, _ = sem.case_colouring(
                    "U", kind, pi, old_root)
                assert sem.valid_embedding(sem.T15[kind], sem.PALETTES[pi],
                                           E, centre, cands, source)
                h = normalizers[kind, q[old_root]]
                root = h[q[old_root]]
                moved = [None] * 15
                for i in range(15):
                    moved[h[q[i]]] = source[i]
                moved = tuple(moved)
                assert sem.valid_embedding(sem.T15[kind], sem.PALETTES[0],
                                           E, centre, cands, moved)
                positive = shared_valuation(new, keys, E, kind, root, moved)
                bad = ar.evaluate(new.cl, positive)
                assert not bad, (kind, pi, old_root, root, bad)
                reached.add((kind, root))
                forward += 1
    assert reached == set(rs.STATES) and len(reached) == 12

    reverse = 0
    for kind, root in rs.STATES:
        E, centre, cands, placement, _ = sem.case_colouring("U", kind, 0, root)
        positive = shared_valuation(new, keys, E, kind, root, placement)
        assert not ar.evaluate(new.cl, positive)
        original = ar.reconstruct(old, cands, E, centre, kind, 0, placement)
        assert not ar.evaluate(old.cl, original), (kind, root, "old reconstruction")
        reverse += 1

    # Independent full-source semantic search for a deliberate non-red flip.
    E0, centre, cands, placement, _ = sem.case_colouring("U", "U", 0, 0)
    Ewrong = copy.deepcopy(E0)
    assert Ewrong[16][17] == 3
    Ewrong[16][17] = Ewrong[17][16] = 1
    survivors = list(sem.near_copy_embeddings(Ewrong, centre, cands,
                                               limit_per_spec=None))
    assert not survivors
    bad = shared_valuation(new, keys, Ewrong, "U", 0, placement)
    assert ar.evaluate(new.cl, bad)

    # Wrong host arms conflict with the retained physical root-spoke pins.
    Earms = copy.deepcopy(E0)
    u, v = placement[1], placement[2]
    assert {Earms[0][u], Earms[0][v]} == {1, 2}
    Earms[0][u], Earms[0][v] = Earms[0][v], Earms[0][u]
    Earms[u][0], Earms[v][0] = Earms[0][u], Earms[0][v]
    bad = shared_valuation(new, keys, Earms, "U", 0, placement)
    assert ar.evaluate(new.cl, bad)

    # A second host at the selected root slot is specifically rejected.
    wrong_slot = shared_valuation(new, keys, E0, "U", 0, placement)
    outside_host = next(v for v in placement if v != 0)
    wrong_slot.add(keys[2][outside_host, 0])
    assert ar.evaluate(new.cl, wrong_slot)

    # Every selected-state/non-root template pair has its exact required
    # physical-colour clause, either unguarded or guarded by the kind flag.
    # This is a direct generated-clause lookup, not repeated CNF scanning.
    clause_set = {tuple(clause) for clause in new.cl}
    kind_flag = keys[1]
    pair_controls = 0
    for kind, root in rs.STATES:
        Ebase, centre, cands, placement, _ = sem.case_colouring(
            "U", kind, 0, root)
        for i in range(15):
            for j in range(i + 1, 15):
                if root in (i, j):
                    continue
                u, v = placement[i], placement[j]
                prefix = [-keys[2][u, i], -keys[2][v, j]]
                physical = new.e(u, v, sem.T15[kind][i][j] + 1)
                plain = tuple(prefix + [physical])
                guarded = tuple(prefix + [-kind_flag if kind == "U" else kind_flag,
                                          physical])
                assert plain in clause_set or guarded in clause_set, (kind, root, i, j)
                pair_controls += 1
    assert pair_controls == 12 * 91

    out = {
        "status": "PASS_INDEPENDENT_SHARED_ROLE_CONTROLS_NOT_SOLVER_EVIDENCE",
        "forward_original_fixed_branches": forward,
        "normalized_states_reached": len(reached),
        "reverse_original_cnf_valuations": reverse,
        "old_vars_per_witness": 972, "new_vars_per_witness": new_vars,
        "old_clauses_per_witness": 589295, "new_clauses_per_witness": new_clauses,
        "new_witness_with_43_control_units_dimacs_sha256": witness_sha,
        "wrong_nonred_flip_16_17": {"from": 3, "to": 1,
                                     "surviving_original_embeddings_all_180": 0},
        "wrong_host_arms_rejected": True,
        "wrong_root_occupancy_rejected": True,
        "normalized_state_nonroot_required_gluing_clauses_found": pair_controls,
        "candidate_sha256": hashlib.sha256((args.m2_dir / "root_shared.py").read_bytes()).hexdigest(),
        "process_cpu_seconds": round(time.process_time() - start, 6),
        "solver_runs": 0,
        "case_scope": "Local semantics and original/compact CNFs only; no K58 solve or speed claim",
    }
    raw = json.dumps(out, indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(raw)
    print(raw, end="")


if __name__ == "__main__":
    main()
