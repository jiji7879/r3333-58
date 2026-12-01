#!/usr/bin/env python3
"""Semantics checks for the auxiliary-free combination encoding of (D2-out).

The clause set emitted for "at least 3 of the 39 union witnesses" is
{ (OR_{v in T} q_v) : T a 37-subset of the 39 positions }.  Claim:

  soundness      a set of at most 2 true q's violates one of the clauses,
                 because its complement of false positions has size >= 37 and
                 therefore contains a 37-subset T;
  completeness   a set of at least 3 true q's satisfies every clause, because
                 a 37-subset misses only 2 positions;
  propagation    if exactly 36 positions are false, then for each pair {i,j}
                 of the remaining positions the clause indexed by the other 37
                 positions is unit on q_i (respectively q_j, q_l), so all three
                 surviving positions are forced true by unit propagation.  This
                 is the boundary inference the certified Sinz counter performs,
                 here with no auxiliary variables at all.

All three are checked below by complete enumeration over the relevant small
families, and the soundness direction is additionally settled on the real
39-input instance by a Kissat 4.0.4 UNSAT check against "at most 2 true".
"""
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_compact import (parse_cnf, write_cnf, sha, OUT, REPO)  # noqa: E402
from semantics_compact import run_kissat  # noqa: E402

N, K = 39, 3
BASE_NV = 17847


def main():
    out = {"status": "RUNNING"}
    nv, plain_full = parse_cnf(OUT / "case1500-D2-union-ge3.cnf")
    _, plain_combo = parse_cnf(OUT / "case1500-plain-combo-ge3.cnf")
    _, plain_compact = parse_cnf(OUT / "case1500-plain-compact-ge3.cnf")
    nbase = 169386
    full_added = plain_full[nbase:]
    combo_added = plain_combo[nbase:]
    compact_added = plain_compact[nbase:]
    # identical OR definitions in all three layers
    assert full_added[:117] == combo_added[:117] == compact_added[:117]
    combo_clauses = combo_added[117:]
    qs = list(range(BASE_NV + 1, BASE_NV + 40))
    # structural identity: all 37-subsets, in lexicographic order, as positive
    # clauses over exactly the certified q variables
    expected = [tuple(qs[i] for i in T)
                for T in itertools.combinations(range(N), N - K + 1)]
    assert combo_clauses == expected, "combination clause set mismatch"
    out["structure"] = {
        "definitions_identical_to_certified_layer": True,
        "combination_clauses": len(combo_clauses),
        "clause_length": sorted({len(c) for c in combo_clauses}),
        "q_variables": [qs[0], qs[-1]],
        "auxiliary_variables_for_the_bound": 0,
        "certified_layer_clauses_for_the_bound": 2703,
        "compact_counter_clauses_for_the_bound": 423,
    }
    # soundness: every false-set of size >= 37 contains an indexed 37-subset
    subs = [frozenset(T) for T in itertools.combinations(range(N), N - K + 1)]
    sub_set = set(subs)
    checked = 0
    for size in (N - K + 1, N - K + 2, N):
        for F in itertools.combinations(range(N), size):
            Fs = frozenset(F)
            hit = any(T <= Fs for T in subs)
            assert hit, (F, "soundness")
            checked += 1
    out["soundness_false_sets_checked"] = checked
    # completeness: every 37-subset hits every 3-set (complement has size 2)
    for T in subs:
        assert len(frozenset(range(N)) - T) == 2
    out["completeness_complement_size"] = 2
    # propagation boundary: 36 false, 3 free -> all three forced
    for free in itertools.combinations(range(N), 3):
        falses = frozenset(range(N)) - frozenset(free)
        assert len(falses) == N - 3
        forced = 0
        for pair in itertools.combinations(free, 2):
            T = frozenset(range(N)) - frozenset(pair)
            assert T in sub_set
            free_lits = [v for v in T if v not in falses]
            assert len(free_lits) == 1 and free_lits[0] in free, (free, pair)
            forced += 1
        assert forced == 3
    out["propagation_boundary_triples_checked"] = len(
        list(itertools.combinations(range(N), 3)))
    # real-instance Kissat checks on the layer alone
    nvc = BASE_NV + N          # the layer is stated over the absolute q ids
    abs_clauses = [c for c in combo_added]
    out["E_layer_checks"] = [
        run_kissat("combo-atmost2", nvc, abs_clauses +
                   [(-qs[i - 1], -qs[j - 1], -qs[k - 1])
                    for i, j, k in itertools.combinations(range(1, N + 1), 3)]),
        run_kissat("combo-exactly3", nvc, abs_clauses +
                   [(qs[0],), (qs[1],), (qs[2],)] +
                   [(-qv,) for qv in qs[3:]]),
    ]
    out["E_layer_checks"][0]["expected"] = "UNSAT"
    out["E_layer_checks"][1]["expected"] = "SAT"
    # the portfolio layer (counter AND combination clauses over the same q) must
    # accept exactly the same q assignments
    _, port_full = parse_cnf(OUT / "case1500-pos-portfolio-ge3.cnf")
    port_base = 169436
    port_layer = port_full[port_base:]
    nvp = max(abs(l) for c in port_layer for l in c)   # includes counter states
    assert nvp == 18003, nvp
    out["E_portfolio_layer_checks"] = [
        run_kissat("portfolio-atmost2", nvp, port_layer +
                   [(-qs[i - 1], -qs[j - 1], -qs[k - 1])
                    for i, j, k in itertools.combinations(range(1, N + 1), 3)]),
        run_kissat("portfolio-exactly3", nvp, port_layer +
                   [(qs[0],), (qs[1],), (qs[2],)] +
                   [(-qv,) for qv in qs[3:]]),
    ]
    out["E_portfolio_layer_checks"][0]["expected"] = "UNSAT"
    out["E_portfolio_layer_checks"][1]["expected"] = "SAT"
    ok = (out["E_layer_checks"][0]["verdict"] == "UNSAT"
          and out["E_layer_checks"][1]["verdict"] == "SAT"
          and out["E_portfolio_layer_checks"][0]["verdict"] == "UNSAT"
          and out["E_portfolio_layer_checks"][1]["verdict"] == "SAT")
    out["status"] = "PASS" if ok else "FAIL"
    (HERE / "semantics-combo.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
