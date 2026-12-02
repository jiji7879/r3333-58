"""Solver-free positive/negative controls for K58 compact-witness candidates."""
import argparse
import copy
import hashlib
import json
import time
from pathlib import Path

import semantic as sem


def put(E, u, v, c):
    E[u][v] = E[v][u] = c


def small_agreement():
    """Compare permutation exhaustion and MRV on the same five-vertex data."""
    n = 5
    t = tuple(tuple(sem.T15["U"][i][j] for j in range(n)) for i in range(n))
    palette = sem.PALETTES[3]
    centre, extra = 6, 5
    cands = tuple(range(5))
    E = [[0 if i == j else 3 for j in range(7)] for i in range(7)]
    place = (3, 1, 4, 0, 2)
    for v in place:
        put(E, centre, v, 0)
    for v in cands:
        if v not in place:
            put(E, centre, v, 1)
    for i in range(n):
        for j in range(i + 1, n):
            put(E, place[i], place[j], 1 + palette[t[i][j]])
    results = {}
    for name, modified, candidates in (
            ("positive", E, cands),
            ("wrong_colour", copy.deepcopy(E), cands),
            ("extra_red_candidate", copy.deepcopy(E), cands + (extra,))):
        if name == "wrong_colour":
            old = modified[place[0]][place[1]]
            put(modified, place[0], place[1], 1 + old % 3)
        if name == "extra_red_candidate":
            put(modified, centre, extra, 0)
        b = list(sem.embeddings(t, palette, modified, centre, candidates,
                                brute_force=True))
        p = list(sem.embeddings(t, palette, modified, centre, candidates))
        assert b == p, (name, b, p)
        results[name] = {"brute_force": len(b), "pruned": len(p)}
    assert results["positive"]["brute_force"] >= 1
    assert results["wrong_colour"]["brute_force"] == 0
    assert results["extra_red_candidate"]["brute_force"] == 0
    return results


def palette_receipts():
    out = {}
    for kind in "UT":
        aut = list(sem.isomorphisms(sem.T15[kind], sem.T15[kind]))
        positions = [i for i in range(15) if i == min(g[i] for g in aut)]
        rows = []
        for pi, palette in enumerate(sem.PALETTES):
            found = list(sem.isomorphisms(sem.T15[kind], sem.T15[kind], palette,
                                          limit=1))
            assert len(found) == 1, (kind, pi)
            q = found[0]
            assert all(sem.T15[kind][q[i]][q[j]] == palette[sem.T15[kind][i][j]]
                       for i in range(15) for j in range(i + 1, 15))
            # Projection-preserving local palette elimination, with root tracked.
            E, centre, cands, old, _ = sem.case_colouring("U", kind, pi, 0)
            assert sem.valid_embedding(sem.T15[kind], palette, E, centre, cands, old)
            new = [None] * 15
            for i in range(15):
                new[q[i]] = old[i]
            new = tuple(new)
            assert sem.valid_embedding(sem.T15[kind], sem.PALETTES[0], E,
                                       centre, cands, new)
            assert new[q[0]] == 0
            rows.append({"palette_index": pi, "palette": palette,
                         "realizer_source_to_target": q,
                         "new_root_position": q[0]})
        out[kind] = {"automorphisms": len(aut), "root_orbit_representatives": positions,
                     "palettes": rows}
    return out


def full_controls():
    out = {}
    for rootkind in "UT":
        for kind in "UT":
            tag = rootkind + "/" + kind
            E, centre, cands, intended, cells = sem.case_colouring(
                rootkind, kind, 0, 0)
            positives = list(sem.near_copy_embeddings(
                E, centre, cands, kinds=kind, palettes=[0], fixed={0: 0},
                limit_per_spec=None))
            assert positives
            assert all(p[2][0] == 0 and 0 not in p[2][1:] for p in positives)
            row = {"positive_root_fixed_embeddings": len(positives)}

            # An internal wrong colour, away from the already pinned root edges.
            bad = copy.deepcopy(E)
            u, v = intended[1], intended[2]
            old = bad[u][v]
            put(bad, u, v, 1 + old % 3)
            wrong_colour = list(sem.near_copy_embeddings(
                bad, centre, cands, kinds=kind, fixed={0: 0},
                limit_per_spec=None))
            assert not wrong_colour
            row["wrong_internal_colour_survivors_all_palettes"] = 0

            # Swap two root-arm incidence colours on different arms.
            bad = copy.deepcopy(E)
            one = next(j for j in range(1, 15) if E[0][intended[j]] == 1)
            two = next(j for j in range(1, 15) if E[0][intended[j]] == 2)
            u, v = intended[one], intended[two]
            a, b = bad[0][u], bad[0][v]
            put(bad, 0, u, b)
            put(bad, 0, v, a)
            wrong_arms = list(sem.near_copy_embeddings(
                bad, centre, cands, kinds=kind, fixed={0: 0},
                limit_per_spec=None))
            assert not wrong_arms
            row["swapped_root_arms_survivors_all_palettes"] = 0

            # Same physical positive copy, but force an impossible root position.
            wrong_root = None
            for q in range(1, 15):
                trial = list(sem.near_copy_embeddings(
                    E, centre, cands, kinds=kind, palettes=[0], fixed={q: 0},
                    limit_per_spec=None))
                if not trial:
                    wrong_root = q
                    break
            assert wrong_root is not None
            row["forced_wrong_root_position"] = wrong_root
            row["forced_wrong_root_survivors_fixed_palette"] = 0
            out[tag] = row
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=Path("receipts/semantic-controls.json"))
    args = ap.parse_args()
    start = time.process_time()
    receipt = {
        "method": "independent semantic enumeration; no SAT solver and no status verdict",
        "external_colours": {"red": 0, "template_colours": [1, 2, 3]},
        "small_bruteforce_vs_mrv": small_agreement(),
        "template_and_local_palette_checks": palette_receipts(),
        "full_k15_controls": full_controls(),
        "wall_scope": "semantic controls only; no K58 case was solved",
    }
    receipt["process_cpu_seconds"] = round(time.process_time() - start, 6)
    raw = json.dumps(receipt, indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(raw)
    print("sha256", hashlib.sha256(raw.encode()).hexdigest())
    print(raw, end="")


if __name__ == "__main__":
    main()
