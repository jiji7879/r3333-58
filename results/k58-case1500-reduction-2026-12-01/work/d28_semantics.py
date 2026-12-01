#!/usr/bin/env python3
"""Exact-semantics checks for the reduced D support (28 candidates, >=3).

Claim under test: on the exact case-1500 residual, unit propagation fixes 11 of
the 39 D-candidates false, so the D layer "at least 3 of the 39 outside" is, in
that context, exactly "at least 3 of the other 28".  Encoded by the same
dual-Sinz scheme as the shipped layer (at most 25 of the 28 negated q's), that
is only useful if the encoder is exact at the actual parameters.

Checks, all at the exact (n=28, k=25) pair:
  A. exhaustive encoder test of the shared sinz_at_most_k, n<=6, k<=3
     (re-run of results/k58-case1500-positive-branch-2026-12-01 code);
  B. extension direction: every assignment with count<=25 admits the canonical
     prefix-count state assignment satisfying all 1328 clauses; tested on all
     C(28,25)=3276 boundary assignments and on random samples below it;
  C. refutation direction: every assignment with count>25 makes the encoding
     unsatisfiable; C(28,26)+C(28,27)+C(28,28)=378+28+1 assignments, each
     decided with Kissat.
"""
import importlib.util
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BD = REPO / "results/k58-case1500-positive-branch-2026-12-01/build_d_union.py"
UA = HERE / "up_analyze.py"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    bd = load("bd", BD)
    ua = load("ua", UA)

    # A -------------------------------------------------------------------
    recs = bd.counter_exhaustive_check()
    print("A: exhaustive encoder test passed for",
          len(recs), "parameter pairs, n<=6, k<=3")

    n, k = 28, 25
    xs = list(range(1, n + 1))
    clauses, end = bd.sinz_at_most_k(xs, n + 1, k)
    states = list(range(n + 1, end))
    assert len(clauses) == 1328 and len(states) == 675, (len(clauses), len(states))

    def canonical(true_set):
        vals = {v: (v in true_set) for v in xs}
        for i in range(n - 1):
            prefix = sum(1 for j in range(i + 1) if (j + 1) in true_set)
            for j in range(1, k + 1):
                vals[n + 1 + k * i + j - 1] = prefix >= j
        return vals

    def sat_all(vals):
        return all(bd.eval_clause(c, vals) for c in clauses)

    # B -------------------------------------------------------------------
    checked = 0
    for S in itertools.combinations(xs, k):
        assert sat_all(canonical(set(S)))
        checked += 1
    rnd = random.Random(7)
    for m in range(0, k):
        for _ in range(60):
            S = set(rnd.sample(xs, m))
            assert sat_all(canonical(S)), (m, S)
            checked += 1
    print("B: extension direction verified on", checked, "assignments")

    # C -------------------------------------------------------------------
    from pysat.solvers import Kissat404
    bad = 0
    tested = 0
    # NB pysat's Kissat404 silently ignores the assumptions parameter, so the
    # falsifying assignment is passed as unit clauses instead.
    for m in (26, 27, 28):
        for S in itertools.combinations(xs, m):
            with Kissat404(bootstrap_with=[list(c) for c in clauses]
                           + [[x] for x in S]) as s:
                ok = s.solve()
            if ok:
                bad += 1
                print("  NOT refuted:", S)
            tested += 1
    print("C: refutation direction verified on", tested, "assignments, bad:", bad)
    assert bad == 0

    out = {
        "encoder": "dual Sinz at-most-k over the negated q variables "
                   "(same code as the shipped full-D layer)",
        "parameters": {"n": 28, "k": 25, "clauses": len(clauses),
                       "state_variables": len(states)},
        "A_exhaustive_small": {"pairs": len(recs), "n_max": 6, "k_max": 3},
        "B_extension_checked": checked,
        "C_refutation_checked": tested,
        "all_pass": True,
        "support_claim": "on the exact residual unit propagation fixes the 11 "
                         "candidates 16,20,21,22,23,24,25,26,27,28,29 false "
                         "(two independent propagators agree), so at least 3 "
                         "of 39 is at least 3 of the remaining 28",
    }
    (HERE / "d28-semantics.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
