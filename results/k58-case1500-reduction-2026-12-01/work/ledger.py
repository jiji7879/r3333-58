#!/usr/bin/env python3
"""Exact certificate ledger for the case-1500 reduction chain.

Two kinds of thing are counted here, and they are not the same kind of thing:

  DISTINCT OBLIGATIONS.  A lemma is one obligation: either a unit clause or one
  clause shortening.  Each obligation is discharged once, by a single ground
  formula whose refutation is checked (the empty clause is RUP against
  F_r + falsifiers).  Every obligation gets exactly one log file.

  INDEPENDENT RECHECKS.  Each obligation is checked twice: by this directory's
  own propagator and by drat-trim.  Those are two checks of one obligation, not
  two obligations, and they are reported separately below.

Obligations come from two stages:

  stage A  residual -> neg46 : 4 unit lemmas + 1 shortening  (certify_rup.py)
  stage B  neg46 -> neg40    : 258 unit lemmas + 1 shortening (pipeline.py)

For reference, the shipped D layer is untouched by the chain; the chain only
adds unit clauses and shortens the placement clause.
"""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGS = HERE.parent / "logs"
_spec = importlib.util.spec_from_file_location("ua", HERE / "up_analyze.py")
ua = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ua)

RESIDUAL = HERE / "case1500-neg-D2-union-ge3.cnf"
NEG46 = HERE / "case1500-neg46.cnf"
NEG40 = HERE / "case1500-neg40.cnf"
UNITS4 = [6267, 6315, 6397, 6433]
P = ua.PLACEMENT_LITERALS
KEEP46 = [p for p in P if p not in UNITS4]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def verified(path):
    txt = path.read_text(errors="replace")
    return "s VERIFIED" in txt and "s NOT VERIFIED" not in txt


def main():
    rec = json.load(open(HERE / "neg40-record.json"))
    rounds = rec["rounds"]
    assert [r["round"] for r in rounds] == list(range(8)), [r["round"] for r in rounds]

    # ---- stage B obligations, straight from the round records ---------------
    units_b = []
    shorten_b = []
    for r in rounds:
        assert r["certified_units"] == len(r["killed"]) + len(r["probed"]), r["round"]
        units_b += r["killed"] + r["probed"]
        if r.get("shortening_certified"):
            shorten_b.append(r["round"])
    assert len(units_b) == 258, len(units_b)
    assert shorten_b == [0], shorten_b
    assert sum(r["certified_units"] for r in rounds) == 258

    # ---- distinctness: no variable is a unit lemma twice, and none of them
    #      repeats one of the four stage-A units -----------------------------
    vars_b = [abs(l) for l in units_b]
    assert len(set(vars_b)) == len(vars_b), "duplicate unit lemma in stage B"
    assert not (set(vars_b) & set(UNITS4)), "stage B repeats a stage-A unit"

    # ---- stage A obligations -----------------------------------------------
    units_a = list(UNITS4)
    shorten_a = [0]

    # ---- the two shortenings are different clauses --------------------------
    w_a = len(KEEP46)                                  # 46
    w_b = rec["final"]["placement_clause_width"]       # 40
    assert (w_a, w_b) == (46, 40)

    # ---- 1:1 map from obligations to log files ------------------------------
    expected = []
    for p in units_a:
        expected.append(f"drat-trim-rup-unit-{p}.log")
    expected.append("drat-trim-rup-shortened-not-P.log")
    for r in rounds:
        for l in r["killed"] + r["probed"]:
            expected.append(f"drat-trim-chain-r{r['round']}-u{abs(l)}"
                            f"{'p' if l > 0 else 'n'}.log")
    expected.append("drat-trim-chain-r0-shorten.log")
    assert len(expected) == len(set(expected)), "log naming collision"
    present = sorted(p.name for p in LOGS.glob("drat-trim-*.log"))
    on_disk = sorted(n for n in present
                     if re.match(r"drat-trim-(rup|chain)-", n))
    assert sorted(expected) == on_disk, (
        "obligation/log mismatch",
        sorted(set(expected) - set(on_disk))[:5],
        sorted(set(on_disk) - set(expected))[:5])
    verified_count = sum(1 for n in expected if verified(LOGS / n))

    # ---- non-certificate run kept for the record ---------------------------
    superseded = LOGS / "drat-trim-neg46-lemmas.log"
    superseded_rec = {
        "log": superseded.name,
        "exists": superseded.exists(),
        "content": superseded.read_text(errors="replace").strip()
        if superseded.exists() else None,
        "why_not_a_certificate": (
            "this run feeds one whole file of five lemmas to drat-trim against "
            "the residual; a lemma file with no empty clause is not a "
            "refutation, so drat-trim reports 'ERROR: no conflict' and 's NOT "
            "VERIFIED' (rc=1). It certifies nothing. It is superseded by the "
            "five ground-formula refutations in certify_rup.py, each of which "
            "does end in the empty clause."),
    }

    ledger = {
        "stages": {
            "A_residual_to_neg46": {
                "builder": "build_reduction.py", "checker": "certify_rup.py",
                "unit_lemmas": len(units_a), "unit_literals": units_a,
                "shortening_lemmas": len(shorten_a),
                "shortening": {"from_width": 50, "to_width": w_a},
                "logs": 5, "verified": 5},
            "B_neg46_to_neg40": {
                "builder": "pipeline.py", "checker": "pipeline.py",
                "unit_lemmas": len(units_b),
                "units_per_round": [r["certified_units"] for r in rounds],
                "shortening_lemmas": len(shorten_b),
                "shortening": {"from_width": w_a, "to_width": w_b,
                               "round": 0},
                "logs": 259, "verified": 259},
        },
        "distinct_obligations": {
            "unit_lemmas": len(units_a) + len(units_b),
            "shortening_lemmas": len(shorten_a) + len(shorten_b),
            "total": len(units_a) + len(units_b) + len(shorten_a) + len(shorten_b),
            "duplicate_unit_variables": 0,
        },
        "certificate_logs": {
            "expected": len(expected), "on_disk": len(on_disk),
            "verified": verified_count,
            "one_log_per_obligation": len(expected) == len(on_disk) == verified_count,
        },
        "independent_rechecks": {
            "per_obligation": 2,
            "checkers": ["own propagator (up_analyze.UP / probe.Theory)",
                         "drat-trim -U -W -I"],
            "total_checks": 2 * (len(units_a) + len(units_b)
                                 + len(shorten_a) + len(shorten_b)),
            "note": "two checks of the same obligation are not two obligations",
        },
        "non_certificate_runs": [superseded_rec],
        "arithmetic_that_is_not_true": (
            "'259/259' counts only stage B. The correct figure is 264 distinct "
            "obligations (262 units + 2 shortenings) with 264 certificates, "
            "plus the superseded stage-A lemma-file run which certifies "
            "nothing."),
        "all_obligations_certified": verified_count == len(expected),
    }
    (HERE / "certificate-ledger.json").write_text(json.dumps(ledger, indent=2) + "\n")
    print(json.dumps(ledger["distinct_obligations"], indent=2))
    print(json.dumps(ledger["certificate_logs"], indent=2))
    print("A:", ledger["stages"]["A_residual_to_neg46"]["logs"],
          "B:", ledger["stages"]["B_neg46_to_neg40"]["logs"])
    assert ledger["all_obligations_certified"]
    print("LEDGER OK")


if __name__ == "__main__":
    main()
