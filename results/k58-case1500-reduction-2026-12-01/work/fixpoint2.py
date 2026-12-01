#!/usr/bin/env python3
"""Certified iterative shrinking of the case-1500 residual.

One round does two sound, certifiable things and then restarts:

  (a) top-level propagation.  If the current formula's unit closure already
      fixes a variable v, the unit clause (v) is a RUP consequence and may be
      added.  In particular every placement literal p in KEEP that the closure
      makes true lets us delete the literal (-p) from the placement clause
      (a subclause is RUP once (p) is present).

  (b) failed-literal probing.  If F + l is refuted by unit propagation then
      (-l) is a RUP consequence and may be added as a unit.

Round 0 starts from case1500-neg46.cnf, itself certified equivalent to the
recorded residual by work/rup-certificates.json.  The loop stops when a round
adds nothing new.  A conflict at top level or an empty placement clause would
refute the residual; nothing else here is an exclusion.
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
KEEP0 = [p for p in P if p not in UNITS]
MAXROUNDS = 8


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert sha(START) == START_SHA
    nv, clauses = ua.parse(START)
    keep = list(KEEP0)
    added = []           # every unit lemma added, in order, with its reason
    rounds = []
    t0 = time.time()
    for rnd in range(MAXROUNDS):
        th = pb.Theory(nv, clauses)
        if not th.base_val and ua.UP(nv, clauses).run()[0]:
            rounds.append({"round": rnd, "F_refutable_by_propagation": True})
            break
        closure_true = set(l for l in th.base_val)
        # (a) placement literals the closure already makes true
        killed = [p for p in keep if p in closure_true]
        keep = [p for p in keep if p not in closure_true]
        for p in killed:
            added.append({"lit": p, "reason": "top-level closure", "round": rnd})
        # (b) probing over every variable
        fixed = set(abs(l) for l in closure_true)
        probed = []
        for v in range(1, nv + 1):
            if v in fixed:
                continue
            for sgn in (1, -1):
                if th.propagate([sgn * v]):
                    probed.append(-sgn * v)
                    break
        probed = [l for l in probed if abs(l) not in fixed]
        for l in probed:
            added.append({"lit": l, "reason": "failed-literal probe", "round": rnd})
        rec = {"round": rnd, "closure": len(closure_true),
               "keep_literals_killed_by_closure": len(killed),
               "new_probed_units": len(probed),
               "keep_after": len(keep), "clauses": len(clauses)}
        rounds.append(rec)
        print(json.dumps(rec))
        if not killed and not probed:
            break
        # rebuild: replace the placement clause by its current shortening and
        # append all the new units
        newclauses = []
        for c in clauses:
            if len(c) == len(keep) + len(killed) and all(
                    -p in c for p in keep + killed):
                newclauses.append(tuple(-p for p in keep))
            else:
                newclauses.append(c)
        newclauses += [(p,) for p in killed] + [(l,) for l in probed]
        # sanity: exactly one clause was rewritten
        diff = sum(1 for a, b in zip(clauses, newclauses) if a != b)
        assert diff == 1, diff
        clauses = newclauses
        if not keep:
            print("placement clause vanished")
            break
    final_conf = ua.UP(nv, clauses).run()[0]
    out = {"start": {"path": START.name, "sha256": START_SHA},
           "rounds": rounds,
           "final_keep": len(keep), "final_keep_list": keep,
           "start_keep": len(KEEP0),
           "units_added": len(added),
           "final_clauses": len(clauses),
           "final_formula_refutable_by_propagation": bool(final_conf),
           "seconds": round(time.time() - t0, 1),
           "scope": "no exclusion claimed unless the formula is refuted"}
    (HERE / "fixpoint2.json").write_text(json.dumps(out, indent=2) + "\n")
    (HERE / "fixpoint2-additions.json").write_text(json.dumps(added, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items()
                      if k not in ("rounds", "final_keep_list")}, indent=2))


if __name__ == "__main__":
    main()
