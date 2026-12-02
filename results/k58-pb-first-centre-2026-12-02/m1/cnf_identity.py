#!/usr/bin/env python3
"""Rebuild and hash one exact nwit=6 CNF by two separate implementations.

No DIMACS or solver is needed: the receipt hashes canonical DIMACS bytes streamed
from the clause lists. Run `attached', `independent', then `compare'.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import os
from pathlib import Path
import resource
import sys
import time

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit as ind

from pysat.card import CardEnc, EncType

CASE = ("U", ("U", 0, 0), 6)


class IndependentFormula:
    def __init__(self):
        self.top = 4 * len(ind.PAIRS)
        self.cl = []
        self.e = ind.e

    def new(self):
        self.top += 1
        return self.top

    def base(self):
        for a, b in ind.PAIRS:
            self.cl.append([self.e(a, b, c) for c in range(4)])
            for c1 in range(4):
                for c2 in range(c1 + 1, 4):
                    self.cl.append([-self.e(a, b, c1), -self.e(a, b, c2)])
        for a in range(ind.N):
            for b in range(a + 1, ind.N):
                for c in range(b + 1, ind.N):
                    for colour in range(4):
                        self.cl.append([-self.e(a, b, colour), -self.e(a, c, colour),
                                        -self.e(b, c, colour)])

    def card(self, lits, lo=None, hi=None):
        if hi is not None and hi < len(lits):
            enc = CardEnc.atmost(lits, bound=hi, top_id=self.top,
                                 encoding=EncType.seqcounter)
            self.top = max(self.top, enc.nv)
            self.cl.extend([list(clause) for clause in enc.clauses])
        if lo is not None and lo > 0:
            enc = CardEnc.atleast(lits, bound=lo, top_id=self.top,
                                  encoding=EncType.seqcounter)
            self.top = max(self.top, enc.nv)
            self.cl.extend([list(clause) for clause in enc.clauses])

    def witness(self, a, cands):
        # One of twelve kind/palette choices.
        sel = {}
        for kind in "UT":
            for pi in range(6):
                sel[kind, pi] = self.new()
        values = list(sel.values())
        self.cl.append(values)
        for x_index, x in enumerate(values):
            for y in values[x_index + 1:]:
                self.cl.append([-x, -y])

        tc = {}
        for i in range(15):
            for j in range(i + 1, 15):
                for colour in range(3):
                    tc[i, j, colour] = self.new()
        for (kind, pi), selector in sel.items():
            m = ind.T[kind]
            for i in range(15):
                for j in range(i + 1, 15):
                    self.cl.append([-selector, tc[i, j, ind.PERMS[pi][m[i][j]]]])
        for i in range(15):
            for j in range(i + 1, 15):
                for c1 in range(3):
                    for c2 in range(c1 + 1, 3):
                        self.cl.append([-tc[i, j, c1], -tc[i, j, c2]])

        # A bijection between the 15 local points and all red neighbours in
        # cands. The two directions y->red and red->some-y are both explicit.
        y = {(v, i): self.new() for v in cands for i in range(15)}
        for v in cands:
            red = self.e(a, v, 0)
            for i in range(15):
                self.cl.append([-y[v, i], red])
            self.cl.append([-red] + [y[v, i] for i in range(15)])
            for i in range(15):
                for j in range(i + 1, 15):
                    self.cl.append([-y[v, i], -y[v, j]])
        for i in range(15):
            self.cl.append([y[v, i] for v in cands])
            for v_index, v in enumerate(cands):
                for w in cands[v_index + 1:]:
                    self.cl.append([-y[v, i], -y[w, i]])

        # Both directions of template recognition are captured by selector ->
        # tc and by mapped pair + tc -> the corresponding physical colour.
        for i in range(15):
            for j in range(i + 1, 15):
                for v in cands:
                    for w in cands:
                        if v == w:
                            continue
                        for local_colour in range(3):
                            physical_colour = local_colour + 1
                            self.cl.append([-y[v, i], -y[w, j],
                                            -tc[i, j, local_colour],
                                            self.e(v, w, physical_colour)])


def independent_build(root, case, nwit):
    assert (root, case, nwit) == CASE
    kind, pi, i0 = case
    f = IndependentFormula()
    f.base()
    for ci, X in enumerate(ind.CELLS):
        for x in X:
            f.cl.append([f.e(0, x, ci)])
    m = ind.T[root]
    for i in range(15):
        for j in range(i + 1, 15):
            f.cl.append([f.e(1 + i, 1 + j, m[i][j] + 1)])
    # Root and the first 162 root units were added above. Add only the 133 case
    # units after the cardinality stream, preventing duplicated root pins.
    all_units = ind.expected_units(root, kind, pi, i0)
    assert all_units[:162] == [cl for cl in f.cl[-162:]]
    for lits, lo, hi in ind.expected_cards():
        f.card(lits, lo, hi)
    f.cl.extend([list(cl) for cl in all_units[162:]])
    for a in ind.A[1:1+nwit]:
        f.witness(a, ind.OUTSIDE)
    return f


def receipt(f, implementation, elapsed):
    counts = {}
    h = hashlib.sha256()
    h.update(f"p cnf {f.top} {len(f.cl)}\n".encode())
    for clause in f.cl:
        counts[len(clause)] = counts.get(len(clause), 0) + 1
        assert clause and 0 not in clause
        h.update((" ".join(map(str, clause)) + " 0\n").encode())
    assert max(abs(lit) for clause in f.cl for lit in clause) == f.top
    return {
        "schema": "pb58c-canonical-cnf-identity/v1",
        "implementation": implementation,
        "root_kind": CASE[0], "centre_case": CASE[1], "nwit": CASE[2],
        "variables": f.top, "clauses": len(f.cl),
        "clauses_by_width": {str(k): counts[k] for k in sorted(counts)},
        "canonical_dimacs_sha256": h.hexdigest(),
        "canonical_dimacs_format": "p cnf TOP COUNT\\n, then literals in generated order separated by one space and ' 0\\n'",
        "build_and_hash_wall_seconds": elapsed,
        "maxrss_kb_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "solver_calls": 0,
    }


def main():
    which = sys.argv[1]
    start = time.monotonic()
    if which == "attached":
        _, c = ind.load_attached()
        f = c.build(*CASE)
    elif which == "independent":
        f = independent_build(*CASE)
    elif which == "compare":
        a = json.loads((HERE / "identity_attached.json").read_text())
        b = json.loads((HERE / "identity_independent.json").read_text())
        fields = ("variables", "clauses", "clauses_by_width", "canonical_dimacs_sha256")
        assert all(a[k] == b[k] for k in fields), {k: (a[k], b[k]) for k in fields}
        result = {"exact_clause_stream_identity": True, "matching_fields": list(fields),
                  "variables": a["variables"], "clauses": a["clauses"],
                  "canonical_dimacs_sha256": a["canonical_dimacs_sha256"],
                  "solver_calls": 0}
        (HERE / "identity_comparison.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
        return
    else:
        raise SystemExit("attached|independent|compare")
    r = receipt(f, which, time.monotonic() - start)
    (HERE / f"identity_{which}.json").write_text(json.dumps(r, indent=2) + "\n")
    print(json.dumps(r, indent=2))


if __name__ == "__main__":
    main()
