"""Independent acceptance of m5's fixed-layout bank and the 12-branch cover."""
import argparse
import hashlib
import importlib.util
import itertools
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


def compact_valuation(f, meta, E, placement):
    positive = physical_literals(f, E)
    for i, v in enumerate(placement):
        if i != meta["root"]:
            assert v in meta["candidates"][i]
            positive.add(meta["y"][v, i])
    return positive


def independent_bank(f, a, cells, kind, palette, root):
    """A second implementation, using semantic.py rather than compact_support."""
    M, pi = sem.T15[kind], sem.PALETTES[palette]
    candidates = {i: tuple(cells[1 + pi[M[root][i]]])
                  for i in range(15) if i != root}
    y = {(v, i): f.new() for i in range(15) if i != root
         for v in candidates[i]}
    outside = [v for X in cells[1:] for v in X]
    for (v, i), lit in y.items():
        f.cl.append([-lit, f.e(a, v, 0)])
    for v in outside:
        entries = [y[v, i] for i in range(15) if i != root and v in candidates[i]]
        f.cl.append([-f.e(a, v, 0)] + entries)
        f.cl.extend([[-x, -z] for x, z in itertools.combinations(entries, 2)])
    for i in range(15):
        if i == root:
            continue
        entries = [y[v, i] for v in candidates[i]]
        f.cl.append(entries)
        f.cl.extend([[-x, -z] for x, z in itertools.combinations(entries, 2)])
    for i in range(15):
        for j in range(i + 1, 15):
            if root in (i, j):
                continue
            c = 1 + pi[M[i][j]]
            for v in candidates[i]:
                for w in candidates[j]:
                    if v != w:
                        f.cl.append([-y[v, i], -y[w, j], f.e(v, w, c)])
    return y


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--attachments", type=Path,
                    default=Path("../../../attachments/see-what-you-can-qcx4"))
    ap.add_argument("--candidate", type=Path, default=Path("../m5/compact_support.py"))
    ap.add_argument("--output", type=Path, default=Path("receipts/bank-acceptance12.json"))
    args = ap.parse_args()
    sys.path.insert(0, str(args.attachments.resolve()))
    pb58w = load("m6_acceptance_pb58w", args.attachments / "pb58w.py")
    cs = load("m6_acceptance_compact", args.candidate)
    start = time.process_time()
    realizers = {}
    root_normalizers = {}
    root_representatives = {}
    for kind in "UT":
        autos = list(sem.isomorphisms(sem.T15[kind], sem.T15[kind]))
        root_representatives[kind] = [r for r in range(15)
                                      if r == min(g[r] for g in autos)]
        for r in range(15):
            canonical = min(g[r] for g in autos)
            root_normalizers[kind, r] = next(g for g in autos if g[r] == canonical)
        for pi, p in enumerate(sem.PALETTES):
            q = list(sem.isomorphisms(sem.T15[kind], sem.T15[kind], p, limit=1))
            assert len(q) == 1
            realizers[kind, pi] = q[0]

    cells = [list(range(1, 16)), list(range(16, 30)),
             list(range(30, 44)), list(range(44, 58))]
    target_coverage = set()
    positive_original_branches = 0
    positive_palette_reduced_branches = 0
    exact_bank_comparisons = 0
    max_compact_clauses = 0
    for kind in "UT":
        for pi in range(6):
            q = realizers[kind, pi]
            for root in range(15):
                E, a, cands, old, _ = sem.case_colouring("U", kind, pi, root)

                # Direct fixed-(k,pi,r) bank, with its explicit original placement.
                f = pb58w.F(58)
                meta = cs.add_fixed_witness(f, a, cells, kind, pi, root)
                pos = compact_valuation(f, meta, E, old)
                assert not ar.evaluate(f.cl, pos), (kind, pi, root, "direct")
                assert sem.valid_embedding(sem.T15[kind], sem.PALETTES[pi],
                                           E, a, cands, old)
                positive_original_branches += 1
                max_compact_clauses = max(max_compact_clauses, len(f.cl))

                # Normalize original (k,pi,r) to (k,0,canonical root).
                # h is colour-preserving, so composition remains palette 0.
                h = root_normalizers[kind, q[root]]
                new = [None] * 15
                for i in range(15):
                    new[h[q[i]]] = old[i]
                new = tuple(new)
                new_root = h[q[root]]
                assert new_root in root_representatives[kind]
                assert new[new_root] == 0
                assert sem.valid_embedding(sem.T15[kind], sem.PALETTES[0],
                                           E, a, cands, new)
                g = pb58w.F(58)
                reduced_meta = cs.add_fixed_witness(g, a, cells, kind, 0, new_root)
                reduced_pos = compact_valuation(g, reduced_meta, E, new)
                assert not ar.evaluate(g.cl, reduced_pos), (kind, pi, root, "reduced")
                positive_palette_reduced_branches += 1
                target_coverage.add((kind, new_root))

                # Byte-for-byte in-memory clauses from a second implementation.
                if root == 0:
                    h = pb58w.F(58)
                    independent_bank(h, a, cells, kind, pi, root)
                    assert h.top == f.top and h.cl == f.cl, (kind, pi, root, "identity")
                    exact_bank_comparisons += 1

    expected_targets = {(k, r) for k in "UT" for r in root_representatives[k]}
    assert target_coverage == expected_targets and len(expected_targets) == 12

    # Explicit original-CNF reconstruction for every kind/palette at root 0.
    original_clause_checks = 0
    for kind in "UT":
        for pi in range(6):
            E, a, cands, place, _ = sem.case_colouring("U", kind, pi, 0)
            f = pb58w.F(58)
            f.witness(a, cands)
            positive = ar.reconstruct(f, cands, E, a, kind, pi, place)
            assert not ar.evaluate(f.cl, positive), (kind, pi, "original")
            assert len(f.cl) == 589295 and f.top - 6612 == 972
            original_clause_checks += 1

    out = {
        "status": "PASS_SEMANTIC_AND_EXPLICIT_VALUATIONS_NOT_SOLVER_VERDICTS",
        "fixed_original_branches_explicitly_accepted": positive_original_branches,
        "palette_reduced_images_explicitly_accepted": positive_palette_reduced_branches,
        "exact_palette_reduced_cover": sorted(target_coverage),
        "target_branch_count": len(target_coverage),
        "root_orbit_representatives": root_representatives,
        "source_statement": "The original 2*6*15 fixed branches project onto exactly 12 fixed-palette/root-orbit-representative banks. Palette q realizes T[q_i,q_j]=p[T_i,j]; a colour-preserving h then sends q[r] to its orbit representative. New placement N[h(q(i))]=old(i), without changing any physical edge colour.",
        "second_implementation_clause_for_clause_matches": exact_bank_comparisons,
        "original_attached_kind_palette_valuations": original_clause_checks,
        "original_attached_vars_per_witness": 972,
        "original_attached_clauses_per_witness": 589295,
        "compact_vars_per_branch": 196,
        "compact_clauses_per_branch": max_compact_clauses,
        "independent_arithmetic": {
            "mapped_to_red": 196, "red_to_mapped": 42,
            "host_at_most_one": 364, "position_at_least_one": 14,
            "position_at_most_one": 1274,
            "nonroot_gluing": 26 * 14 * 13 + 65 * 14 * 14,
            "total": 196 + 42 + 364 + 14 + 1274 + 26 * 14 * 13 + 65 * 14 * 14,
        },
        "process_cpu_seconds": round(time.process_time() - start, 6),
        "solver_runs": 0,
        "case_scope": "Local semantic witness controls only; no K58 case solved.",
    }
    assert out["independent_arithmetic"]["total"] == max_compact_clauses == 19362
    raw = json.dumps(out, indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(raw)
    print("sha256", hashlib.sha256(raw.encode()).hexdigest())
    print(raw, end="")


if __name__ == "__main__":
    main()
