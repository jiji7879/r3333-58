#!/usr/bin/env python3
"""Independent finite replay of the single-sender residual statements.

These are checks on two supplied good colourings, not a general proof.  The
Lean file supplies the general theorem.  This script does not import the old
Lemma-D audit code.
"""
from itertools import combinations
from pathlib import Path
import json


def repository_root() -> Path:
    for parent in Path(__file__).resolve().parents:
        if (parent / "lean/K58/LemmaD.lean").is_file():
            return parent
    raise RuntimeError("repository root not found")


def load_good_model(path: Path):
    doc = json.loads(path.read_text())
    n = doc["n"]
    edges = {tuple(sorted(e)): colour for e, colour in doc["colouring"]}
    assert len(edges) == n * (n - 1) // 2
    assert set(edges) == set(combinations(range(n), 2))
    assert all(0 <= colour < 4 for colour in edges.values())
    for a, b, c in combinations(range(n), 3):
        colours = (edges[a, b], edges[a, c], edges[b, c])
        assert not (colours[0] == colours[1] == colours[2])
    N = {}
    for v in range(n):
        for colour in range(4):
            N[v, colour] = frozenset(
                w for w in range(n) if w != v
                and edges[tuple(sorted((v, w)))] == colour)
    return n, edges, N


def check_model(path: Path):
    n, edges, N = load_good_model(path)
    counts = {
        "instances": 0,
        "residual_positive": 0,
        "tight": 0,
        "critical_15": 0,
        "degree_16": 0,
        "strictly_beyond_coarse": 0,
    }
    max_lhs = 0
    min_slack = None
    witnesses = {"residual": None, "tight": None}
    for x in range(n):
        for p in range(n):
            if p == x:
                continue
            d = edges[tuple(sorted((x, p)))]
            degree = len(N[x, d])
            for c in range(4):
                if c == d:
                    continue
                Zx, Zp = N[x, c], N[p, c]
                C = N[x, d] & Zp
                O = Zp - Zx
                R = O - N[x, d]
                overlap = len(Zp & Zx)
                assert C <= O
                assert O - C == R
                assert len(O) == len(C) + len(R)
                assert len(O) + overlap == len(Zp)
                lhs = degree + overlap + len(R)
                slack = 11 + len(Zp) - lhs
                assert slack >= 0, (path.name, x, p, c, lhs, len(Zp))
                assert lhs <= 27
                min_slack = slack if min_slack is None else min(min_slack, slack)
                max_lhs = max(max_lhs, lhs)
                counts["instances"] += 1
                if R:
                    counts["residual_positive"] += 1
                    witnesses["residual"] = witnesses["residual"] or {
                        "x": x, "p": p, "c": c, "d": d,
                        "degree": degree, "overlap": overlap,
                        "outside": len(O), "cpart": len(C),
                        "residual": len(R), "partner_degree": len(Zp),
                    }
                if R and degree + overlap <= 11 + len(Zp):
                    counts["strictly_beyond_coarse"] += 1
                if degree >= 15:
                    counts["critical_15"] += 1
                    assert overlap + len(R) <= 12
                if degree >= 16:
                    counts["degree_16"] += 1
                    assert overlap + len(R) <= 11
                if degree + overlap == 11 + len(Zp):
                    counts["tight"] += 1
                    assert not R
                    assert O == C
                    witnesses["tight"] = witnesses["tight"] or {
                        "x": x, "p": p, "c": c, "d": d,
                        "degree": degree, "overlap": overlap,
                        "outside": len(O), "cpart": len(C),
                        "partner_degree": len(Zp),
                    }
    assert counts["residual_positive"] > 0, "residual checks would be vacuous"
    assert counts["tight"] > 0, "tightness checks would be vacuous"
    return {
        "model": path.name,
        "n": n,
        "counts": counts,
        "max_degree_overlap_residual": max_lhs,
        "minimum_slack": min_slack,
        "witnesses": witnesses,
    }


def main():
    root = repository_root()
    work = root / "results/k58-five-copies-2026-11-30/work"
    results = [check_model(work / name)
               for name in ("model_40p.json", "model_41d.json")]
    print(json.dumps(results, indent=2, sort_keys=True))
    print("ALL SINGLE-SENDER RESIDUAL AND TIGHTNESS CHECKS PASSED")


if __name__ == "__main__":
    main()
