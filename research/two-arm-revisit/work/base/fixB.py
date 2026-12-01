"""Cube: fix arm B completely (words + internal colouring) and let the solver
find arm C, the cross pair colours and everything else.

This is a restriction of the two-arm instance, so SAT gives a model of the full
instance (verified by model.check_two_arm); UNSAT only says this particular
arm B does not extend.
"""
import itertools
import os
import subprocess
import sys

from enc import build
from glue2 import one_arm_models
from model import check_two_arm, template_colours

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../")
KISSAT = os.path.join(R, ".scratch/satcheck/bin/kissat")
CADICAL = "/opt/lean/bin/cadical"
N = 15
ALL_FAM = {"Z", "I", "C1", "C1sum", "pair", "pairuniq", "C2", "armT", "crossT", "C3"}


def solve_fixedB(mB, cap=60, outdir=".", solver="kissat", fam=None):
    cnf, cell, q, slots, idx, armour = build(14, 14, fam or ALL_FAM, None, None)
    body = [" ".join(map(str, cl)) + " 0\n" for cl in cnf.clauses]
    units = []
    for k in range(14):
        v = slots[k]
        w = mB["words"][k]
        for a in range(N):
            units.append(f"{cell[v, a, w[a]]} 0\n")
    # arm B's internal pair colours
    for i, j in itertools.combinations(range(14), 2):
        f = mB["pairs"].get((i, j))
        if f is None:
            return None, "missing internal pair colour"
        x, y = slots[i], slots[j]
        units.append(f"{q[min(x, y), max(x, y), f]} 0\n")
    inst = os.path.join(outdir, "fixB.cnf")
    famtag = ""
    with open(inst, "w") as fh:
        fh.write(f"p cnf {cnf.nv} {len(cnf.clauses) + len(units)}\n")
        fh.writelines(body)
        fh.writelines(units)
    if solver == "kissat":
        p = subprocess.run([KISSAT, f"--time={cap}", inst], capture_output=True, text=True)
    else:
        p = subprocess.run([CADICAL, "-t", str(cap), inst], capture_output=True, text=True)
    return p.stdout, (cell, q, slots)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool", type=int, default=4)
    ap.add_argument("--cap", type=int, default=40)
    ap.add_argument("--out", default=None)
    ap.add_argument("--families", default=None)
    a = ap.parse_args()
    M = template_colours(15, True)
    pool = one_arm_models(a.pool, a.cap)
    print(f"arm-B pool: {len(pool)}")
    for t, mB in enumerate(pool):
        print(f"--- arm B model {t}, deficiency {sorted(mB['def'])}", flush=True)
        fam = None if not a.families else set(a.families.split(","))
        out, maps = solve_fixedB(mB, a.cap, fam=fam)
        if out is None:
            print("   ", maps)
            continue
        if "s SATISFIABLE" in out:
            print("   SAT", flush=True)
            cell, q, slots = maps
            true = set()
            for line in out.splitlines():
                if line.startswith("v"):
                    for tok in line.split()[1:]:
                        v = int(tok)
                        if v > 0:
                            true.add(v)
            ids = {v: k for k, v in enumerate(slots)}
            words, pairs = {}, {}
            for v in slots:
                row = []
                for ai in range(N):
                    got = [f for f in range(4) if cell[v, ai, f] in true]
                    assert len(got) == 1
                    row.append(got[0])
                words[ids[v]] = tuple(row)
            for (x, y, f), var in q.items():
                if var in true:
                    pairs[(ids[x], ids[y])] = f
            arms = {1: list(range(14)), 2: list(range(14, 28))}
            bad = check_two_arm(M, arms, words, pairs)
            print("   check failures:", len(bad), bad[:3])
            if not bad and a.out:
                with open(a.out, "w") as fh:
                    fh.write("# arm B fixed, solver built the rest\n")
                    fh.write("template lean-template-15-twisted=true\n")
                    for c, vs in arms.items():
                        fh.write(f"arm {c} " + " ".join(map(str, vs)) + "\n")
                    for v in sorted(words):
                        fh.write(f"word {v} " + " ".join(map(str, words[v])) + "\n")
                    for (x, y) in sorted(pairs):
                        fh.write(f"pair {x} {y} {pairs[(x, y)]}\n")
                print("WROTE", a.out)
                sys.exit(0)
        elif "s UNSATISFIABLE" in out:
            print("   UNSAT (this arm B does not extend)", flush=True)
        else:
            print("   UNKNOWN", flush=True)
    print("done")
