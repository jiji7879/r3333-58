"""Build the 19 arm-B-pinned instances of L6 exactly as tools/fixB.py does.

fixB.solve_fixedB writes  out/fixB.cnf = encoder output + 301 unit clauses
(14*15 cell pins, then the 91 internal pair-colour pins in lexicographic order).
This script writes one file per pool model and hashes it, and it can be checked
against the committed artefact results/two-arm-interface/fixB_m1.cnf, whose pin
is the pool model of seed 2 (deficiency {0,1,2,13,14}).
"""
import hashlib
import itertools
import json
import sys

sys.path.insert(0, "tools")
from enc import build                                     # noqa: E402

N = 15
ALL_FAM = {"Z", "I", "C1", "C1sum", "pair", "pairuniq", "C2", "armT", "crossT", "C3"}


def build_pin(mB):
    cnf, cell, q, slots, idx, armour = build(14, 14, ALL_FAM, None, None)
    body = [" ".join(map(str, cl)) + " 0\n" for cl in cnf.clauses]
    units = []
    for k in range(14):
        v = slots[k]
        w = mB["words"][k]
        for a in range(N):
            units.append(f"{cell[v, a, w[a]]} 0\n")
    for i, j in itertools.combinations(range(14), 2):
        f = mB["pairs"][f"{i},{j}"]
        x, y = slots[i], slots[j]
        units.append(f"{q[min(x, y), max(x, y), f]} 0\n")
    return body, units, cnf.nv, len(cnf.clauses), len(units)


def main():
    pool = json.load(open("out/pool.json"))
    todo = [int(a) for a in sys.argv[1:]] or list(range(len(pool)))
    for k in todo:
        mB = pool[k]
        body, units, nv, nb, nu = build_pin(mB)
        path = f"out/pin_{k:02d}.cnf"
        with open(path, "w") as fh:
            fh.write(f"p cnf {nv} {nb + nu}\n")
            fh.writelines(body)
            fh.writelines(units)
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        print(k, mB["seed"], mB["def"], nv, nb, nu, h, flush=True)


if __name__ == "__main__":
    main()
