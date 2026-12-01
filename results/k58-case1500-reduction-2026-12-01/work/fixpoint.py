#!/usr/bin/env python3
"""Certified RUP fixpoint on the case-1500 residual.

Algorithm.  Given an exact CNF F, probe every literal l of a chosen variable
set: if F + l is refuted by unit propagation then (-l) is a RUP consequence of
F, so adding the unit clause (-l) leaves F's models unchanged.  Add all such
units, rebuild, repeat until no new unit appears.  Every added clause has a
one-line certificate (the empty clause is RUP w.r.t. F + l), checkable by
drat-trim.

Recorded per round: number of new units, the top-level propagation closure,
and whether the formula itself became unit-refutable.

No exclusion is claimed unless the fixpoint itself refutes the formula.
"""
import hashlib
import importlib.util
import json
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ua", HERE / "up_analyze.py")
ua = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ua)
_spec2 = importlib.util.spec_from_file_location("pb", HERE / "probe.py")
pb = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(pb)

START = HERE / "case1500-neg46.cnf"
START_SHA = "97349e1bf8b53639b061f9b16d9ba45c84b5400a6b009fd7b07a6fd67f0db30b"
UNITS = [6267, 6315, 6397, 6433]
P = ua.PLACEMENT_LITERALS
MAXROUNDS = 6
COLOUR_HI = 6612


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_cnf(path, nv, clauses):
    with open(path, "w") as fh:
        fh.write(f"p cnf {nv} {len(clauses)}\n")
        for c in clauses:
            fh.write(" ".join(map(str, c)) + " 0\n")


def main():
    assert sha(START) == START_SHA
    nv, clauses = ua.parse(START)
    keep = [p for p in P if p not in UNITS]
    rounds = []
    t0 = time.time()
    for rnd in range(MAXROUNDS):
        th = pb.Theory(nv, clauses)
        if len(th.base_val) == 0:
            pass
        # is the formula itself already unit-refutable?
        conf_seed, _ = ua.UP(nv, clauses).run()
        if conf_seed:
            rounds.append({"round": rnd, "formula_unit_refutable": True})
            break
        fixed = set(abs(l) for l in th.base_val)
        new_units = []
        t = time.time()
        for v in list(range(1, COLOUR_HI + 1)) + list(range(17848, 17887)):
            if v in fixed:
                continue
            for sgn in (1, -1):
                if th.propagate([sgn * v]):
                    new_units.append(-sgn * v)
                    break
        # a literal already forced at top level is not a new unit
        new_units = [l for l in new_units if abs(l) not in fixed]
        rec = {"round": rnd, "probe_targets": COLOUR_HI + 39,
               "new_units": len(new_units),
               "clauses_before": len(clauses),
               "seconds": round(time.time() - t, 1),
               "keep_before": len(keep)}
        # drop from KEEP every p that is now implied
        implied_p = set(new_units)
        keep_after = [p for p in keep if p not in implied_p]
        rec["keep_after"] = len(keep_after)
        rounds.append(rec)
        print(json.dumps(rec))
        if not new_units:
            break
        clauses = clauses + [(l,) for l in new_units]
        keep = keep_after
        if not keep:
            break
    final = ua.UP(nv, clauses).run()[0]
    out = {"start": {"path": START.name, "sha256": START_SHA,
                     "clauses": len(ua.parse(START)[1])},
           "rounds": rounds,
           "final_clauses": len(clauses),
           "final_keep": len(keep),
           "start_keep": len([p for p in P if p not in UNITS]),
           "final_formula_unit_refutable": bool(final),
           "seconds": round(time.time() - t0, 1),
           "scope": "no exclusion claimed unless final_formula_unit_refutable"}
    (HERE / "fixpoint.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rounds"}, indent=2))


if __name__ == "__main__":
    main()
