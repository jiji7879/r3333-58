#!/usr/bin/env python3
"""Exhaustive projected-model control for one 14-input atmost-11 counter.

This solves only the tiny counter CNF, never any K58/case formula.
"""
import json
import math
import os
import time

import root_support_bank as bank
from pysat.solvers import Cadical153


def main():
    f = bank.pb58w.F(58)
    # Avoid depending on the case layout for this purely arithmetic control.
    lits = list(range(1, 15))
    f.card(lits, hi=11)
    expected = sum(math.comb(14, i) for i in range(12))
    assert expected == 16278
    s = Cadical153(bootstrap_with=f.cl)
    seen = set()
    t = time.process_time()
    w0 = time.time()
    while s.solve():
        model = set(s.get_model())
        bits = tuple(x in model for x in lits)
        assert sum(bits) <= 11
        seen.add(bits)
        s.add_clause([-x if b else x for x, b in zip(lits, bits)])
    s.delete()
    assert len(seen) == expected, (len(seen), expected)
    # The exhausting final UNSAT concerns the blocking-augmented tiny counter,
    # not any K58 instance; no production UNSAT is inferred.
    out = {
        "schema": "pb58-counter14-projection-control-v1",
        "inputs": 14, "hi": 11, "aux_vars": f.top - 4 * (58 * 57 // 2),
        "clauses": len(f.cl), "projected_models": len(seen),
        "expected_projected_models": expected,
        "excluded_assignments": 2 ** 14 - expected,
        "both_directions": "every listed model obeys the bound; all 16384 physical assignments exhausted",
        "process_cpu_seconds": time.process_time() - t,
        "wall_seconds": time.time() - w0,
        "scope": "tiny counter only; no K58 case CNF and no production verdict",
    }
    with open("counter_semantics.json", "w") as h:
        json.dump(out, h, indent=2, sort_keys=True)
        h.write("\n")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
