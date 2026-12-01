"""Cube over the two arms' internal 3-colourings.

Given a triangle-free 3-colouring gamma of K_14 (colours = the three colours
allowed inside that arm), pin every same-arm pair colour to gamma and let the
solver find the 28 words and the cross pair colours.  Everything else -- Z, I,
C1, the per-arm and cross pair rules, the cross-arm modules, C2, C3 -- is kept,
so a SAT answer is a model of the full two-arm instance.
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
FAM = {"Z", "I", "C1", "C1sum", "pair", "pairuniq", "C2", "crossT", "C3"}


def template_gamma(rng, palette, twisted=True):
    """A triangle-free 3-colouring of K_14: a T15/U15 template with one vertex
    deleted, colours relabelled onto `palette`, vertices randomly permuted."""
    from model import template_colours
    T = template_colours(15, twisted)
    drop = rng.randrange(15)
    keep = [v for v in range(15) if v != drop][:]
    rng.shuffle(keep)
    n = 14
    g = [[None] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            c = T[keep[i]][keep[j]]
            g[i][j] = g[j][i] = palette[c - 1]
    return g


def main(sweep=40, cap=30, seed0=1, outdir=".", fam=None):
    cnf, cell, q, slots, idx, armour = build(14, 14, fam or FAM, None, None)
    body = [" ".join(map(str, cl)) + " 0\n" for cl in cnf.clauses]
    nv, nb = cnf.nv, len(cnf.clauses)
    stats = {"SAT": 0, "UNSAT": 0, "UNKNOWN": 0, "nogamma": 0}
    for t in range(sweep):
        rng = random.Random(seed0 * 7919 + t)
        gB = template_gamma(rng, (0, 2, 3), twisted=(t % 2 == 0))
        gC = template_gamma(rng, (0, 1, 3), twisted=(t % 3 == 0))
        if gB is None or gC is None:
            stats["nogamma"] += 1
            continue
        units = []
        vsB = [s for s in slots if s[0] == "B"]
        vsC = [s for s in slots if s[0] == "C"]
        for vs, g in ((vsB, gB), (vsC, gC)):
            for i, j in itertools.combinations(range(len(vs)), 2):
                x, y = vs[i], vs[j]
                units.append(f"{q[min(x, y), max(x, y), g[i][j]]} 0\n")
        inst = os.path.join(outdir, "cube2_inst.cnf")
        with open(inst, "w") as fh:
            fh.write(f"p cnf {nv} {nb + len(units)}\n")
            fh.writelines(body)
            fh.writelines(units)
        p = subprocess.run([KISSAT, f"--time={cap}", inst], capture_output=True, text=True)
        out = p.stdout
        if "s SATISFIABLE" in out:
            stats["SAT"] += 1
            print(f"trial {t}: SAT", flush=True)
            model = os.path.join(outdir, "cube2_sat.model")
            with open(model, "w") as fh:
                for line in out.splitlines():
                    if line.startswith("v"):
                        fh.write(line[1:].strip() + " ")
                fh.write("\n")
            return stats, model, (cell, q, slots)
        if "s UNSATISFIABLE" in out:
            stats["UNSAT"] += 1
            print(f"trial {t}: UNSAT", flush=True)
        else:
            stats["UNKNOWN"] += 1
            print(f"trial {t}: UNKNOWN", flush=True)
    return stats, None, None


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep", type=int, default=40)
    ap.add_argument("--cap", type=int, default=30)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=None)
    ap.add_argument("--families", default=None)
    a = ap.parse_args()
    fam = None if not a.families else set(a.families.split(","))
    stats, model, maps = main(a.sweep, a.cap, a.seed, fam=fam)
    print("stats:", stats)
    if model is not None:
        from decode import read_model
        cell, q, slots = maps
        true = read_model(model)
        ids = {v: k for k, v in enumerate(slots)}
        words, pairs = {}, {}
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
                fh.write("# cube over the arm colourings\n")
                fh.write("template lean-template-15-twisted=true\n")
                for c, vs in arms.items():
                    fh.write(f"arm {c} " + " ".join(map(str, vs)) + "\n")
                for v in sorted(words):
                    fh.write(f"word {v} " + " ".join(map(str, words[v])) + "\n")
                for (x, y) in sorted(pairs):
                    fh.write(f"pair {x} {y} {pairs[(x, y)]}\n")
            print("wrote", a.out)
