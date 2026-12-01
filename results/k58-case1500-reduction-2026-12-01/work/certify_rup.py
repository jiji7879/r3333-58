#!/usr/bin/env python3
"""Independently checkable RUP certificates for the case-1500 residual reduction.

For each of the five lemmas L used to build residual46 we write the formula
    G_L = residual + (each literal of L set to false)
and the one-line proof "0" (the empty clause).  If unit propagation refutes
G_L, then the empty clause is RUP w.r.t. G_L, drat-trim reports
"s VERIFIED", and therefore L is a RUP consequence of residual (or of
residual plus the earlier lemmas).  Each run is independent of the others:
every G_L is rebuilt from the recorded residual and every check re-parsed.

Two checkers are used per lemma: drat-trim (flags -U -W -I) and this
directory's own validated propagator (work/up_analyze.py, differentially
tested against a naive fixpoint in work/probe.py validate).
"""
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE.parent / "bin"
LOGS = HERE.parent / "logs"
_spec = importlib.util.spec_from_file_location("ua", HERE / "up_analyze.py")
ua = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ua)

RESIDUAL = HERE / "case1500-neg-D2-union-ge3.cnf"
RESIDUAL_SHA = "222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9"
UNITS = [6267, 6315, 6397, 6433]
P = ua.PLACEMENT_LITERALS
KEEP = [p for p in P if p not in UNITS]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_cnf(path, nv, clauses):
    with open(path, "w") as fh:
        fh.write(f"p cnf {nv} {len(clauses)}\n")
        for c in clauses:
            fh.write(" ".join(map(str, c)) + " 0\n")


def main():
    assert sha(RESIDUAL) == RESIDUAL_SHA
    nv, clauses = ua.parse(RESIDUAL)
    LOGS.mkdir(exist_ok=True)
    work = HERE / "rup-checks"
    work.mkdir(exist_ok=True)

    lemmas = [("unit", p, [(-p,)]) for p in UNITS]
    lemmas.append(("shortened-not-P", None, [(p,) for p in KEEP]))

    records = []
    for name, lit, falsifiers in lemmas:
        g = list(clauses) + falsifiers
        tag = f"rup-{name}" if lit is None else f"rup-unit-{lit}"
        cnf_path = work / f"{tag}.cnf"
        write_cnf(cnf_path, nv, g)
        proof_path = work / f"{tag}.proof"
        proof_path.write_text("0\n")

        # own propagator, from scratch on the written file
        nv2, back = ua.parse(cnf_path)
        conf, val = ua.UP(nv2, back).run()
        own = {"up_conflict": conf,
               "assigned": sum(1 for x in val if x != 0)}

        log = LOGS / f"drat-trim-{tag}.log"
        proc = subprocess.run(
            [str(BIN / "drat-trim"), str(cnf_path), str(proof_path),
             "-U", "-W", "-I"], capture_output=True, text=True)
        log.write_text(proc.stdout + proc.stderr)
        verified = "s VERIFIED" in proc.stdout
        rec = {"lemma": ("shortened not-P" if lit is None else f"unit {lit}"),
               "falsifier_units": [c[0] for c in falsifiers],
               "cnf": str(cnf_path.relative_to(HERE)),
               "cnf_sha256": sha(cnf_path),
               "cnf_clauses": len(g),
               "own_propagator": own,
               "drat_trim": {"returncode": proc.returncode,
                             "verified": verified, "log": str(log.name)},
               "RUP": bool(own["up_conflict"] and verified)}
        records.append(rec)
        print(rec["lemma"], "own:", own, "drat-trim verified:", verified,
              "rc:", proc.returncode)
        assert rec["RUP"], rec

    out = {
        "residual": {"path": RESIDUAL.name, "sha256": RESIDUAL_SHA,
                     "variables": nv, "clauses": len(clauses)},
        "method": ("lemma L is RUP w.r.t. the current formula iff the formula "
                   "plus the negation of L (as units) is unit-refutable; the "
                   "raw proof checked is the single empty clause"),
        "drat_trim_flags": "-U -W -I",
        "lemmas": records,
        "all_RUP": all(r["RUP"] for r in records),
        "consequence": (
            "residual |- unit 6267, 6315, 6397, 6433 and, with them, "
            "residual |- (-p : p in KEEP of width 46). Adding those four "
            "units and replacing the width-50 clause by its width-46 "
            "shortening therefore yields residual46 with residual46 |- "
            "residual (shortened clause + extra units) and residual |- "
            "residual46, i.e. equisatisfiability."),
    }
    (HERE / "rup-certificates.json").write_text(json.dumps(out, indent=2) + "\n")
    print("all RUP:", out["all_RUP"])


if __name__ == "__main__":
    main()
