"""Evaluate every encoder clause under a given witness: the exactness test.

Builds the CNF exactly as `enc.build` does, maps the witness (words + pair
colours) to the primary variables, and reports the falsified clauses per family.
Clauses that mention auxiliary variables (the cardinality counters) are counted
separately, since a witness does not assign them.
"""
import itertools
import sys

from enc import build
from model import read_witness


def main(path, families=None, design=None, nB=14, nC=14):
    fam = None if families == "all" else set(families.split(","))
    cnf, cell, q, slots, idx, armour = build(nB, nC, fam, design)
    tpl, arms, words, pairs = read_witness(path)
    ids = {v: k for k, v in enumerate(slots)}
    truth = {}
    for v in slots:
        k = ids[v]
        w = words[k]
        for a in range(15):
            for f in range(4):
                truth[cell[v, a, f]] = (w[a] == f)
    for (x, y, f), var in q.items():
        truth[var] = (pairs.get((ids[x], ids[y])) == f)
    naux = cnf.nv - len(truth)
    bad = {}
    aux_skipped = {}
    for cl in cnf.clauses:
        if any(abs(l) not in truth for l in cl):
            continue
        if not any(truth[abs(l)] == (l > 0) for l in cl):
            # find the family by re-deriving: we do not store it, so report the
            # clause itself
            bad.setdefault(len(cl), []).append(cl)
    print(f"primary vars {len(truth)}, auxiliary vars {naux}")
    tot = sum(len(v) for v in bad.values())
    print(f"falsified clauses: {tot}")
    for size in sorted(bad):
        print(f"  size {size}: {len(bad[size])}  e.g. {bad[size][:3]}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("wit")
    ap.add_argument("--families", default="I,pair,pairuniq,armT,crossT")
    ap.add_argument("--design", default=None)
    a = ap.parse_args()
    design = None
    if a.design:
        design = [tuple(map(int, l.split())) for l in open(a.design) if l.strip()]
    main(a.wit, a.families, design)
