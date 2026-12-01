"""Cube-and-conquer over C1-exact designs.

A design is the 28 five-sets M_0(x) (one per slot).  C1 is a condition on the
design alone, and the remaining data (the word completions and the 378 pair
colours) is what the solver has to find.  The base CNF is built once; each
design contributes exactly 700 unit clauses appended after it, so one build
serves every design in the sweep.  A SAT answer is a model of the two-arm
instance and is checked by model.check_two_arm.
"""
import itertools
import os
import random
import subprocess
import sys

from enc import build
from model import check_two_arm, template_colours

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../")
KISSAT = os.path.join(R, ".scratch/satcheck/bin/kissat")
N = 15
FAM = {"I", "pair", "pairuniq", "armT", "crossT", "C2"}


def design_any(rng):
    """28 arbitrary five-sets: no coverage condition at all (a relaxation)."""
    out = []
    for _ in range(28):
        out.append(tuple(sorted(rng.sample(range(N), 5))))
    return out


def design_c1(rng, tries=400):
    """28 blocks: arm B and arm C each cover every point 4 or 5 times and the
    two deficient sets (covered 4 times) are disjoint."""
    pts = list(range(N))
    for _ in range(tries):
        rng.shuffle(pts)
        defB, defC = set(pts[:5]), set(pts[5:10])
        tB = [4 if a in defB else 5 for a in range(N)]
        tC = [4 if a in defC else 5 for a in range(N)]
        out = []
        ok = True
        for target in (tB, tC):
            cov = [0] * N
            blocks = []
            for _ in range(14):
                best, score = None, None
                for b in itertools.combinations(range(N), 5):
                    if any(cov[v] >= target[v] for v in b):
                        continue
                    s = sum(target[v] - cov[v] for v in b) + rng.random()
                    if score is None or s > score:
                        best, score = b, s
                if best is None:
                    ok = False
                    break
                blocks.append(best)
                for v in best:
                    cov[v] += 1
            if not ok or cov != list(target):
                ok = False
                break
            out.extend(blocks)
        if ok:
            return out
    return None


def main(sweep=200, cap=20, seed0=1, verbose=True, outdir=".", noc1=False):
    cnf, cell, q, slots, idx, armour = build(14, 14, FAM, None)
    body = [" ".join(map(str, cl)) + " 0\n" for cl in cnf.clauses]
    nv = cnf.nv
    nb = len(cnf.clauses)
    cnf_path = os.path.join(outdir, "cube_base.body")
    with open(cnf_path, "w") as fh:
        fh.writelines(body)
    stats = {"SAT": 0, "UNSAT": 0, "UNKNOWN": 0, "nodesign": 0}
    for t in range(sweep):
        rng = random.Random(seed0 * 100003 + t)
        design = design_any(rng) if noc1 else design_c1(rng)
        if design is None:
            stats["nodesign"] += 1
            continue
        units = []
        for k, v in enumerate(slots):
            zero = set(design[k])
            for a in range(N):
                if a in zero:
                    for f in (1, 2, 3):
                        units.append(f"{-cell[v, a, f]} 0\n")
                else:
                    units.append(f"{-cell[v, a, 0]} 0\n")
        inst = os.path.join(outdir, "cube_inst.cnf")
        with open(inst, "w") as fh:
            fh.write(f"p cnf {nv} {nb + len(units)}\n")
            fh.writelines(body)
            fh.writelines(units)
        with open(os.devnull, "w") as devnull:
            p = subprocess.run([KISSAT, f"--time={cap}", inst],
                               capture_output=True, text=True)
        out = p.stdout
        if "s SATISFIABLE" in out:
            stats["SAT"] += 1
            print(f"trial {t}: SAT", flush=True)
            model = os.path.join(outdir, "cube_sat.model")
            with open(model, "w") as fh:
                for line in out.splitlines():
                    if line.startswith("v"):
                        fh.write(line[1:].strip() + " ")
                fh.write("\n")
            return stats, design, model, (cell, q, slots, idx)
        elif "s UNSATISFIABLE" in out:
            stats["UNSAT"] += 1
            if verbose:
                print(f"trial {t}: UNSAT", flush=True)
        else:
            stats["UNKNOWN"] += 1
            print(f"trial {t}: UNKNOWN", flush=True)
    return stats, None, None, None


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep", type=int, default=200)
    ap.add_argument("--cap", type=int, default=20)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=None)
    ap.add_argument("--noc1", action="store_true")
    a = ap.parse_args()
    stats, design, model, maps = main(a.sweep, a.cap, a.seed, noc1=a.noc1)
    print("stats:", stats)
    if design is not None:
        cell, q, slots, idx = maps
        from decode import read_model
        true = read_model(model)
        words, pairs = {}, {}
        ids = {v: k for k, v in enumerate(slots)}
        for v in slots:
            row = []
            for ai in range(N):
                got = [f for f in range(4) if cell[v, ai, f] in true]
                assert len(got) == 1, (v, ai, got)
                row.append(got[0])
            words[ids[v]] = tuple(row)
        for (x, y, f), var in q.items():
            if var in true:
                pairs[(ids[x], ids[y])] = f
        arms = {1: [], 2: []}
        for v in slots:
            arms[v[1]].append(ids[v])
        bad = check_two_arm(template_colours(15, True), arms, words, pairs)
        print("check failures:", len(bad), bad[:5])
        if a.out and not bad:
            with open(a.out, "w") as fh:
                fh.write("# cube-and-conquer model\n")
                fh.write("template lean-template-15-twisted=true\n")
                for c, vs in arms.items():
                    fh.write(f"arm {c} " + " ".join(map(str, vs)) + "\n")
                for v in sorted(words):
                    fh.write(f"word {v} " + " ".join(map(str, words[v])) + "\n")
                for (x, y) in sorted(pairs):
                    fh.write(f"pair {x} {y} {pairs[(x, y)]}\n")
            print("wrote", a.out)
