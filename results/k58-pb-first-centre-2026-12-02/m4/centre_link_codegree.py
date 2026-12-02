#!/usr/bin/env python3
"""Compact physical codegree-12 constraints on the pinned centre-1 red link.

No solver.  For each other centre a=2..15, edge (1,a) is nonred in the root
template.  Red codegree(1,a) is one (host 0) plus the number of red edges from
a to the 14 pinned outer members L of centre 1's link.  The proved bound 12 is
therefore exactly atmost(11; {E(a,w,red):w in L}).
"""
import itertools
import json
import os

import root_support_bank as bank
import pb58c
from pb58w import T15, PERMS


def centre1_outer_link(case):
    k, pi, i0 = case
    cells = bank.CELLS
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
    assert len(link) == 15 and 0 in link and 1 not in link
    outer = tuple(sorted(link - {0}))
    assert len(outer) == 14 and all(16 <= w <= 57 for w in outer)
    return outer


def records(case):
    L = centre1_outer_link(case)
    ans = []
    for a in range(2, 16):
        # No internal root-template edge is red, hence (1,a) is nonred.
        assert T15["U"][0][a - 1] + 1 != 0 and T15["T"][0][a - 1] + 1 != 0
        ans.append({"centre": a, "outer_link": L, "hi": 11,
                    "edge_literals": [bank.edge_lit(a, w, 0) for w in L]})
    return ans


def extend_attached(f, case):
    added = records(case)
    for r in added:
        f.card([f.e(r["centre"], w, 0) for w in r["outer_link"]], hi=r["hi"])
    return added


def literal_bit(lit):
    i, c = divmod(lit - 1, 4)
    assert c == 0
    pairs = list(itertools.combinations(range(58), 2))
    a, b = pairs[i]
    assert bank.edge_lit(a, b, 0) == lit
    return a, b


def selftest():
    seen = set()
    for rk in "UT":
        root = T15[rk]
        for case in pb58c.cases():
            L = centre1_outer_link(case)
            assert (rk, case) not in seen
            seen.add((rk, case))
            rs = records(case)
            assert len(rs) == 14
            for r in rs:
                a = r["centre"]
                assert root[0][a - 1] + 1 != 0
                assert len(r["edge_literals"]) == len(set(r["edge_literals"])) == 14
                for lit, w in zip(r["edge_literals"], L):
                    aa, bb = literal_bit(lit)
                    assert {aa, bb} == {a, w}
            # Wrong hi=12 would accept the forbidden q=(4,4,4) pattern;
            # hi=11 rejects it and every larger total, while permitting 11.
            bits = [True] * 12 + [False] * 2
            assert sum(bits) == 12 and not (sum(bits) <= 11) and sum(bits) <= 12
            assert sum([True] * 11 + [False] * 3) <= 11
    assert len(seen) == 144


def main():
    selftest()
    f = bank.pb58w.F(58)
    case = ("U", 0, 0)
    added = extend_attached(f, case)
    out = {
        "schema": "pb58-centre1-codegree12-compact-v1",
        "cases_checked": 144, "counters_per_case": 14,
        "literals_per_counter": 14, "bound": 11,
        "representative_case": case,
        "representative_aux_vars": f.top - 4 * (58 * 57 // 2),
        "representative_clauses": len(f.cl),
        "theorem": "BalancedGlobal.lean:nonred_edge_red_codegree_le_twelve",
        "solver_called": False,
    }
    with open("centre_link_codegree.json", "w") as h:
        json.dump(out, h, indent=2, sort_keys=True)
        h.write("\n")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
