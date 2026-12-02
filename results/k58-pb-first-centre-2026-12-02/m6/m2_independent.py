"""Independent explicit-valuation acceptance of m2's compact witness."""
import argparse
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


def add_pin_units(f, pinned):
    for (u, v), c in sorted(pinned.items()):
        f.cl.append([f.e(u, v, c)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--attachments", type=Path,
                    default=Path("../../../attachments/see-what-you-can-qcx4"))
    ap.add_argument("--candidate", type=Path, default=Path("../m2/compact.py"))
    ap.add_argument("--output", type=Path, default=Path("receipts/m2-independent.json"))
    args = ap.parse_args()
    start = time.process_time()
    sys.path.insert(0, str(args.attachments.resolve()))
    compact = load("m6_m2_compact", args.candidate)
    pb58w = load("m6_m2_pb58w", args.attachments / "pb58w.py")
    pb58c = load("m6_m2_pb58c", args.attachments / "pb58c.py")
    identities = automorphic = 0
    bare_counts = set()
    witness_case = None
    template_old = pb58w.F(58)
    common_outside = [0] + list(range(16, 58))
    template_old.witness(2, common_outside)
    assert len(template_old.cl) == 589295 and template_old.top == 7584
    # Cover all 6 palettes and every root representative for each kind without
    # rebuilding the same large family 72 times in a short control run.
    cases = sorted({(k, pi, compact.REPS[k][0])
                    for k in "UT" for pi in range(6)} |
                   {(k, 0, r) for k in "UT" for r in compact.REPS[k]})
    assert len(cases) == 22
    for kind, pi, root in cases:
        case = (kind, pi, root)
        E, a, cands, place, cells = sem.case_colouring("U", kind, pi, root)
        _, cells2, outside, link, pc = compact.case_data("U", case)
        assert cands == tuple(outside) and set(place) - {0} == link
        assert all(E[u][v] == c for (u, v), c in pc.items())
        new = pb58w.F(58)
        compact.compact_witness(new, a, outside, link, pc)
        bare_counts.add((len(new.cl), new.top))
        add_pin_units(new, pc)
        assert sem.valid_embedding(sem.T15[kind], sem.PALETTES[pi],
                                   E, a, cands, place)
        pn = ar.reconstruct(new, cands, E, a, kind, pi, place)
        assert not ar.evaluate(new.cl, pn), (case, "new identity")
        identities += 1
        if witness_case is None:
            witness_case = (case, E, a, cands, place, new)

        # One independently composed automorphism per represented case.
        g = compact.AUT[kind][-1]
        moved = tuple(place[g[i]] for i in range(15))
        old_root = next(i for i in range(15) if moved[i] == 0)
        assert sem.valid_embedding(sem.T15[kind], sem.PALETTES[pi],
                                   E, a, cands, moved)
        h = next(h for h in compact.AUT[kind] if h[old_root] == root)
        inv = [0] * 15
        for i in range(15):
            inv[h[i]] = i
        normalized = tuple(moved[inv[i]] for i in range(15))
        assert normalized[root] == 0
        pn = ar.reconstruct(new, cands, E, a, kind, pi, normalized)
        assert not ar.evaluate(new.cl, pn), (case, "new normalized")
        automorphic += 1

    assert bare_counts == {(541397, 7584)}, bare_counts
    # Non-witness formula is independently rebuilt and ordered-identical.
    original_base = pb58c.build("U", ("U", 0, 0), 0)
    compact_base = compact.build_compact("U", ("U", 0, 0), 0)
    assert original_base.cl == compact_base.cl and original_base.top == compact_base.top
    assert len(original_base.cl) == 445646

    # Polarity checks on an actual case formula with units retained.
    case, E0, a, cands, place, new = witness_case
    kind, pi, root = case
    E = [row[:] for row in E0]
    one = next(j for j in range(15) if place[j] != 0 and E[0][place[j]] == 1)
    two = next(j for j in range(15) if place[j] != 0 and E[0][place[j]] == 2)
    u, v = place[one], place[two]
    c1, c2 = E[0][u], E[0][v]
    E[0][u] = E[u][0] = c2
    E[0][v] = E[v][0] = c1
    bad = ar.reconstruct(new, cands, E, a, kind, pi, place, validate=False)
    assert ar.evaluate(new.cl, bad), "wrong host arms accepted"

    # Off-orbit auxiliary old model is rejected new but was normalized above.
    case, E, a, cands, place, new = witness_case
    kind, pi, root = case
    g = compact.AUT[kind][-1]
    moved = tuple(place[g[i]] for i in range(15))
    old_root = next(i for i in range(15) if moved[i] == 0)
    assert old_root != root
    p = ar.reconstruct(new, cands, E, a, kind, pi, moved)
    assert ar.evaluate(new.cl, p), "off-orbit aux accepted new"

    raw = json.dumps({
        "status": "PASS_INDEPENDENT_EXPLICIT_VALUATIONS_NOT_SOLVER_VERDICTS",
        "identity_case_embeddings": identities,
        "automorphic_models_normalized": automorphic,
        "coverage": "22 CNF cases covering every palette and every root representative for each kind; one automorphism per case (not all 72 CNFs)",
        "original_clauses_per_witness": 589295,
        "m2_clauses_per_witness": 541397,
        "variables_each": 972,
        "base_ordered_identity_clauses": 445646,
        "negative_controls": ["wrong host arms rejected", "off-orbit old aux rejected new and normalized"],
        "candidate_sha256": __import__("hashlib").sha256(args.candidate.read_bytes()).hexdigest(),
        "process_cpu_seconds": round(time.process_time() - start, 6),
        "solver_runs": 0,
        "scope": "Witness/base identity controls only; no full K58 solve or timing comparison",
    }, indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(raw)
    print(raw, end="")


if __name__ == "__main__":
    main()
