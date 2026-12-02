#!/usr/bin/env python3
"""Finite pin audit for root_support_bank; no SAT solver and no CNF solving."""
import collections
import itertools
import json
import os
import sys

import root_support_bank as bank
import pb58c
from pb58w import T15, PERMS


def pin_colour(pins, a, b, c):
    e = (a, b) if a < b else (b, a)
    old = pins[0].get(e)
    assert old is None or old == c, (e, old, c)
    pins[0][e] = c


def pin_not_colour(pins, a, b, c):
    e = (a, b) if a < b else (b, a)
    assert pins[0].get(e) != c
    pins[1].add((e, c))


def case_pins(rootkind, case):
    k, pi, i0 = case
    pins = ({}, set())
    cells = bank.CELLS
    for ci, X in enumerate(cells):
        for x in X:
            pin_colour(pins, 0, x, ci)
    t = T15[rootkind]
    for i, j in itertools.combinations(range(15), 2):
        pin_colour(pins, 1 + i, 1 + j, t[i][j] + 1)
    m = T15[k]
    nxt = {1: 0, 2: 0, 3: 0}
    place = {i0: 0}
    for j in range(15):
        if j == i0:
            continue
        c = PERMS[pi][m[i0][j]] + 1
        place[j] = cells[c][nxt[c]]
        nxt[c] += 1
    assert sorted(nxt.values()) == [4, 5, 5]
    link = set(place.values())
    for X in cells[1:]:
        for w in X:
            if w in link:
                pin_colour(pins, 1, w, 0)
            else:
                pin_not_colour(pins, 1, w, 0)
    for i, j in itertools.combinations(range(15), 2):
        if i0 in (i, j):
            continue
        pin_colour(pins, place[i], place[j], PERMS[pi][m[i][j]] + 1)
    return pins


def literal_state(pins, p, z, c):
    e = (p, z) if p < z else (z, p)
    if e in pins[0]:
        return 1 if pins[0][e] == c else 0
    return 0 if (e, c) in pins[1] else -1


def audit(records):
    stats = collections.Counter()
    examples = []
    cases = [(rk, case) for rk in "UT" for case in pb58c.cases()]
    assert len(cases) == 144
    for rk, case in cases:
        pins = case_pins(rk, case)
        for r in records:
            states = [literal_state(pins, r["p"], z, r["star_colour"])
                      for z in r["vertices"]]
            ntrue = states.count(1)
            nfalse = states.count(0)
            nfree = states.count(-1)
            lo = r["lo"] if r["lo"] is not None else 0
            hi = r["hi"]
            stats["records"] += 1
            stats["pins"] += ntrue + nfalse
            assert ntrue <= hi, (rk, case, r, states)
            assert nfalse <= len(states) - lo, (rk, case, r, states)
            if ntrue + nfalse:
                stats["touched"] += 1
            if nfree == 0:
                stats["fully_decided"] += 1
            if ntrue >= lo and ntrue + nfree <= hi:
                stats["valid_for_every_value_of_free_literals"] += 1
            if ntrue < lo and ntrue + nfree == lo:
                stats["all_free_forced_true"] += 1
                if len(examples) < 8:
                    examples.append({"rootkind": rk, "case": case,
                        "p": r["p"], "star_colour": r["star_colour"],
                        "root_cell": r["root_cell"], "reason": "all_free_forced_true"})
            if ntrue + nfree > hi and nfree == 0:
                raise AssertionError("late contradiction")
            if ntrue == hi and nfree:
                stats["all_free_forced_false"] += 1
    return stats, examples


def main():
    records = bank.missing_records()
    stats, examples = audit(records)
    d = os.path.dirname(os.path.abspath(__file__))
    out = {"schema": "k58-pb58-root-support-pin-audit-v1",
           "case_count": 144, "solver_used": False,
           "stats": dict(stats), "unit_examples": examples}
    with open(os.path.join(d, "case_pin_audit.json"), "w") as h:
        json.dump(out, h, indent=2, sort_keys=True)
        h.write("\n")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
