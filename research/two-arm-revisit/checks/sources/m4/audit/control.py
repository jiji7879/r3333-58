"""End-to-end control: does the CNF enc.py emits mean what the definitions say?

Rebuild the L3 instance (Z,I,C1,C1sum,pair,pairuniq,C2,C3 at 14+14) with enc.py,
solve it, decode the primary variables through enc.py's own cell/pairs dicts, and
then
  (1) evaluate MY from-the-definitions constraint set (defs.py) on the model --
      every clause and every bound must be satisfied;
  (2) evaluate the two families the instance omits (armT, crossT) and count the
      violations -- they must be non-zero (L3 without them is SAT, L6 is not);
  (3) hand the same model to m8's independent checker model.check_two_arm and
      compare its failure classification with (1) and (2).
A model that the encoder's CNF admits but the definitions reject would show up as
a failure of (1); a definitions-model the CNF rejects would show up as UNSAT.
"""
import collections
import io
import json
import os
import subprocess
import sys

import defs
import diffenc
from model import template_colours, check_two_arm

CADICAL = "/opt/lean/bin/cadical"
FAM = {"Z", "I", "C1", "C1sum", "pair", "pairuniq", "C2", "C3"}


def main():
    enc, cnf, cell, pairs, slots, idx, armour, log = diffenc.build_enc(14, 14, FAM)
    path = "rung3_rebuilt.cnf"
    cnf.write(path)
    import hashlib
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("instance: p cnf %d %d   sha256 %s" % (cnf.nv, len(cnf.clauses), h))
    print("census:", dict(sorted(cnf.census.items())))
    out = "rung3_rebuilt.out"
    with open(out, "wb") as fh:
        p = subprocess.run([CADICAL, "-t", "240", path], stdout=fh,
                           stderr=subprocess.STDOUT)
    text = open(out, errors="replace").read()
    print("cadical exit", p.returncode)
    for line in text.splitlines():
        if line.startswith("s ") or "conflicts" in line:
            print("   ", line.strip()[:160])
    assert p.returncode == 10, "expected SAT"
    true = set()
    for line in text.splitlines():
        if line.startswith("v"):
            for x in line[1:].split():
                if x not in ("0",):
                    true.add(int(x))
    print("model literals:", len(true))

    # decode through enc.py's own dicts
    words = {}
    arms = {1: [], 2: []}
    for x in slots:
        w = []
        for a in range(15):
            got = [f for f in range(4) if cell[(x, a, f)] in true]
            assert len(got) == 1, (x, a, got)
            w.append(got[0])
        words[diffenc.ns(x)] = tuple(w)
        arms[armour[x]].append(diffenc.ns(x))
    pc = {}
    for (x, y, f), v in pairs.items():
        if v in true:
            pc[(diffenc.ns(x), diffenc.ns(y))] = f
    print("decoded %d words, %d pair colours" % (len(words), len(pc)))

    M = template_colours(15, True)
    cl, card, meta = defs.build(14, 14, M, FAM)
    # (1) my clause set
    def true_lit(l):
        if l[0] == "-":
            return not true_lit(l[1:])
        kind = l[0]
        if kind == "w":
            _, x, a, f = l
            return words[x][a] == f
        _, x, y, f = l
        return pc[(x, y)] == f
    badc = [cl_ for tag, cl_ in cl if not any(true_lit(l) for l in cl_)]
    badcard = []
    for tag, L, k in card:
        cnt = sum(1 for l in L if true_lit(l))
        if cnt > k:
            badcard.append((tag, cnt, k))
    print("(1) my from-the-definitions constraints: clauses violated %d/%d, "
          "bounds violated %d/%d" % (len(badc), len(cl), len(badcard), len(card)))
    assert not badc and not badcard

    # (2) the two omitted families
    cl2, card2, _ = defs.build(14, 14, M, {"armT", "crossT"})
    v = collections.Counter()
    for tag, cl_ in cl2:
        if not any(true_lit(l) for l in cl_):
            v[tag] += 1
    print("(2) omitted families, violated constraints:", dict(v))

    # (3) m8's independent checker on the same model
    bad = check_two_arm(M, arms, words, pc)
    c = collections.Counter(b[0] if isinstance(b[0], str) else str(b[0]) for b in bad)
    print("(3) model.check_two_arm failures:", dict(c))
    json.dump({"sha256": h, "cnf": path}, open("control.json", "w"))


if __name__ == "__main__":
    main()
