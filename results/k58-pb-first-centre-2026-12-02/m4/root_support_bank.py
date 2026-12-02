#!/usr/bin/env python3
"""Root-relative physical constraints proved in BalancedGlobal.lean.

A record (p, f, e) counts colour-f edges from p to vertices in the root
colour-e cell (apart from p itself).  Every record has f != e and hence has
size <= 5 by K58.mixture.  Selected records also carry an exact lower bound
from degree_le_eleven_add_cpart.  The attached marginals contain only the red
instances; this script enumerates all instances and exports only the missing
ones.  It does not solve anything.
"""
import hashlib
import itertools
import json
import os
import sys
sys.dont_write_bytecode = True

N = 58
ROOT = 0
CELLS = [list(range(1, 16)), list(range(16, 30)),
         list(range(30, 44)), list(range(44, 58))]
ATTACH = os.environ.get("K58_PB_ATTACHMENTS", os.path.abspath(os.path.join(os.path.dirname(__file__),
    "../../../attachments/see-what-you-can-qcx4")))
sys.path.insert(0, ATTACH)
import pb58w  # only for an independent template-degree/index cross-check


def cell_of(p):
    if p == ROOT:
        raise ValueError("root has no root-cell")
    return next(e for e, X in enumerate(CELLS) if p in X)


def edge_index(a, b):
    return (a * (2 * N - a - 1) // 2 + (b - a - 1)) if a < b else edge_index(b, a)


def edge_lit(a, b, c):
    return 4 * edge_index(a, b) + c + 1


def key(p, f, e):
    return (p, f, e)


def vertices(p, e):
    return tuple(z for z in CELLS[e] if z != p)


def lower_records():
    """Both orientations of the endpoint part for every root edge."""
    out = {}
    for p in range(1, N):
        d = cell_of(p)
        L = 4 if d == 0 else 3
        for c in range(4):
            if c == d:
                continue
            # x=root, partner=p, base=c: C lies in root's d-cell.
            k = key(p, c, d)
            assert k not in out
            out[k] = {"lo": L, "orientation": "x=root,partner=p",
                      "edge_colour": d, "base_colour": c}
            # x=p, partner=root, base=c: C lies in root's c-cell.
            k = key(p, d, c)
            assert k not in out
            out[k] = {"lo": L, "orientation": "x=p,partner=root",
                      "edge_colour": d, "base_colour": c}
    return out


def attached_cap_records():
    """The explicit red marginal/support loops, transcribed from pb58c.py."""
    marginal = {}
    A = CELLS[0]
    for p in A:
        for e in (1, 2, 3):
            marginal[key(p, 0, e)] = ["attached:red-centre-support-lo4-hi5"]
    for X in CELLS[1:]:
        d = cell_of(X[0])
        for p in X:
            marginal[key(p, 0, d)] = ["attached:red-own-cell-lo3-hi5"]
            for Y in CELLS[1:]:
                if Y is not X:
                    marginal[key(p, 0, cell_of(Y[0]))] = [
                        "attached:red-cross-cell-hi5"]
    # Root-template pins give every non-red colour 4/5 inside A, for U and T
    # and every palette, so their <=5 instances need no new counter.
    template = {}
    for p in A:
        for f in (1, 2, 3):
            template[key(p, f, 0)] = ["attached:root-template-pins-4-or-5"]
    return marginal, template


def all_records():
    marginal, template = attached_cap_records()
    lows = lower_records()
    records = {}
    for p in range(1, N):
        for e in range(4):
            for f in range(4):
                if f == e:
                    continue
                k = key(p, f, e)
                existing = marginal.get(k, []) + template.get(k, [])
                low = lows.get(k)
                r = {"p": p, "star_colour": f, "root_cell": e,
                     "vertices": vertices(p, e), "hi": 5,
                     "existing_cap": existing, "lo": None,
                     "lower_orientation": None}
                if low is not None:
                    r["lo"] = low["lo"]
                    r["lower_orientation"] = low["orientation"]
                    # Identify exactly the lower bounds already present.
                    if k in template:
                        r["existing_lower"] = ["attached:root-template-pins-4-or-5"]
                    elif k in marginal and any("lo" in s for s in marginal[k]):
                        r["existing_lower"] = marginal[k]
                    else:
                        r["existing_lower"] = []
                else:
                    r["existing_lower"] = []
                records[k] = r
    return records


def missing_records(cap_only=False):
    ans = []
    for r in all_records().values():
        if r["existing_cap"]:
            assert r["existing_lower"] or r["lo"] is None, r
            continue
        if cap_only and r["lo"] is not None:
            continue
        ans.append(r)
    return sorted(ans, key=lambda r: (r["p"], r["root_cell"], r["star_colour"]))


def extend_attached(f, tier="endpoint"):
    """Add physical edge-literal counters to an attached pb58w.F object.

    tier='endpoint': all 210 missing lower bounds and their matching caps.
    tier='cap-only': the other 258 missing mixture caps.
    tier='all': both families.  No base, case pin or witness is changed.
    Returns the semantic records added; f.card supplies projection-equivalent
    sequential-counter auxiliaries in the same manner as the attachment.
    """
    if tier not in ("endpoint", "cap-only", "all"):
        raise ValueError(tier)
    todo = missing_records(cap_only=(tier == "cap-only"))
    if tier == "endpoint":
        todo = [r for r in todo if r["lo"] is not None]
    added = []
    for r in todo:
        lits = [f.e(r["p"], z, r["star_colour"]) for z in r["vertices"]]
        f.card(lits, lo=r["lo"], hi=r["hi"])
        added.append(r)
    return added


def selftest():
    assert [len(X) for X in CELLS] == [15, 14, 14, 14]
    assert sorted(ROOT for X in CELLS for ROOT in X) == list(range(1, 58))
    f = pb58w.F(N)
    for a, b in itertools.combinations(range(N), 2):
        for c in range(4):
            assert edge_lit(a, b, c) == f.e(a, b, c)
    # Both root templates have the asserted 4/5 non-red internal degrees.
    for k in "UT":
        for p in range(15):
            for c in (1, 2, 3):
                assert sum(pb58w.T15[k][p][z] + 1 == c for z in range(15) if z != p) in (4, 5)
    records = all_records()
    assert len(records) == 684
    assert sum(r["lo"] is not None for r in records.values()) == 342
    assert sum(bool(r["existing_cap"]) for r in records.values()) == 216
    assert sum(r["lo"] is not None and bool(r["existing_lower"])
               for r in records.values()) == 132
    missing = missing_records()
    assert len(missing) == 468
    assert sum(r["lo"] is not None for r in missing) == 210
    assert sum(r["lo"] is None for r in missing) == 258
    assert not any(r["existing_cap"] for r in missing)
    # Deliberately wrong strengthening is not arithmetically equivalent.
    r = next(r for r in missing if r["lo"] == 3)
    bits = [False] * len(r["vertices"])
    bits[:3] = [True] * 3
    assert 3 <= sum(bits) <= 5 and not (4 <= sum(bits) <= 5)
    return records


def main():
    records = selftest()
    missing = missing_records()
    d = os.path.dirname(os.path.abspath(__file__))
    sources = {}
    for name in ("pb58c.py", "pb58w.py", "pb58w_run.py"):
        with open(os.path.join(ATTACH, name), "rb") as h:
            sources[name] = hashlib.sha256(h.read()).hexdigest()
    with open(os.path.join(d, "BalancedGlobal.lean"), "rb") as h:
        lean_sha = hashlib.sha256(h.read()).hexdigest()
    doc = {
        "schema": "k58-pb58-root-support-bank-v1",
        "semantics": "count colour star_colour edges (p,z) for z in vertices; lo may be null; hi=5",
        "root": 0, "cells": CELLS, "colours": {"red": 0, "ordinary": [1, 2, 3]},
        "proof_file": "BalancedGlobal.lean", "proof_sha256": lean_sha,
        "attachment_sha256": sources,
        "summary": {
            "all_mixture_caps": len(records),
            "all_endpoint_lowers": 342,
            "existing_caps": 216,
            "existing_lowers": 132,
            "new_records": len(missing),
            "new_endpoint_lo_hi": sum(r["lo"] is not None for r in missing),
            "new_cap_only": sum(r["lo"] is None for r in missing)
        },
        "records": missing,
    }
    payload = json.dumps(doc, indent=2, sort_keys=True) + "\n"
    with open(os.path.join(d, "root_support_bank.json"), "w") as h:
        h.write(payload)
    print(json.dumps(doc["summary"], sort_keys=True))
    print("root_support_bank.json sha256", hashlib.sha256(payload.encode()).hexdigest())


if __name__ == "__main__":
    main()
