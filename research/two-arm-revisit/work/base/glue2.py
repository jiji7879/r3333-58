"""Assemble a two-arm model from two one-arm models.

A one-arm model (arm B alone) is: 14 words with coverage 4/5 at every arm point,
a 3-colouring of K_14 with no monochromatic triangle, every internal pair
admissible, and the C2 caps.  Two such models (one for each arm) can be glued
into a two-arm model of the full instance provided

  (i)  the two deficiency sets (the five points covered 4 times) are disjoint
       -- this is exactly C1 with the sum in {9,10},
  (ii) every cross pair admits some colour, and
  (iii) the pair stage with the cross-arm modules is satisfiable.

So: generate a pool of one-arm models per arm, cross them, and run the pair
stage on the survivors.
"""
import itertools
import os
import subprocess
import sys

from enc import build
from model import check_two_arm, template_colours
from pairstage import solve

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../")
KISSAT = os.path.join(R, ".scratch/satcheck/bin/kissat")
N = 15
ONE_FAM = {"Z", "I", "C1", "pair", "pairuniq", "C2", "armT", "C3"}
ALL_FAM = {"Z", "I", "C1", "C1sum", "pair", "pairuniq", "C2", "armT", "crossT", "C3"}


def one_arm_models(count, cap=60, outdir="."):
    cnf, cell, q, slots, idx, armour = build(14, 0, ONE_FAM, None, None)
    body = [" ".join(map(str, cl)) + " 0\n" for cl in cnf.clauses]
    nv, nb = cnf.nv, len(cnf.clauses)
    inst = os.path.join(outdir, "one_arm.cnf")
    with open(inst, "w") as fh:
        fh.write(f"p cnf {nv} {nb}\n")
        fh.writelines(body)
    models = []
    for t in range(count):
        p = subprocess.run([KISSAT, f"--time={cap}", f"--seed={t + 1}", inst],
                           capture_output=True, text=True)
        out = p.stdout
        if "s SATISFIABLE" not in out:
            print(f"one-arm {t}: no model", flush=True)
            continue
        true = set()
        for line in out.splitlines():
            if line.startswith("v"):
                for tok in line.split()[1:]:
                    v = int(tok)
                    if v > 0:
                        true.add(v)
        words = {}
        for v in slots:
            row = []
            for a in range(N):
                got = [f for f in range(4) if cell[v, a, f] in true]
                if len(got) != 1:
                    row = None
                    break
                row.append(got[0])
            words[idx[v]] = tuple(row) if row else None
        if any(w is None for w in words.values()):
            continue
        pairs = {}
        for (x, y, f), var in q.items():
            if var in true:
                pairs[(idx[x], idx[y])] = f
        cov = [sum(1 for k in range(14) if words[k][a] == 0) for a in range(N)]
        models.append({"words": [words[k] for k in range(14)], "pairs": pairs,
                       "cov": cov, "def": frozenset(a for a in range(N) if cov[a] == 4)})
        print(f"one-arm {t}: model, deficiency {sorted(models[-1]['def'])}", flush=True)
    return models


def glue(mB, mC):
    words = {}
    for k in range(14):
        words[k] = mB["words"][k]
    for k in range(14):
        words[14 + k] = mC["words"][k]
    arms = {1: list(range(14)), 2: list(range(14, 28))}
    # cross domains must all be non-empty
    from pairstage import pair_domains
    M = template_colours(15, True)
    dom = pair_domains(M, arms, words)
    if any(not d for d in dom.values()):
        return None
    r = solve(arms, words, ("C2", "armT", "crossT", "C3"), timelimit=20)
    return r, arms, words


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--pool", type=int, default=8)
    ap.add_argument("--cap", type=int, default=40)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    M = template_colours(15, True)
    poolB = one_arm_models(a.pool, a.cap)
    # for arm C, the palette differs (colour 1 vs 2 allowed inside), so build a
    # C-flavoured one-arm pool by mirroring: use the same generator on the C arm
    cnf, cell, q, slots, idx, armour = build(0, 14, ONE_FAM, None, None)
    body = [" ".join(map(str, cl)) + " 0\n" for cl in cnf.clauses]
    inst = os.path.join(".", "one_armC.cnf")
    with open(inst, "w") as fh:
        fh.write(f"p cnf {cnf.nv} {len(cnf.clauses)}\n")
        fh.writelines(body)
    poolC = []
    for t in range(a.pool):
        p = subprocess.run([KISSAT, f"--time={a.cap}", f"--seed={t + 1}", inst],
                           capture_output=True, text=True)
        out = p.stdout
        if "s SATISFIABLE" not in out:
            print(f"one-armC {t}: no model", flush=True)
            continue
        true = set()
        for line in out.splitlines():
            if line.startswith("v"):
                for tok in line.split()[1:]:
                    v = int(tok)
                    if v > 0:
                        true.add(v)
        words = {}
        for v in slots:
            row = []
            for ai in range(N):
                got = [f for f in range(4) if cell[v, ai, f] in true]
                if len(got) != 1:
                    row = None
                    break
                row.append(got[0])
            words[idx[v]] = tuple(row) if row else None
        if any(w is None for w in words.values()):
            continue
        pairs = {}
        for (x, y, f), var in q.items():
            if var in true:
                pairs[(idx[x], idx[y])] = f
        cov = [sum(1 for k in range(14) if words[k][ai] == 0) for ai in range(N)]
        poolC.append({"words": [words[k] for k in range(14)], "pairs": pairs,
                      "cov": cov, "def": frozenset(ai for ai in range(N) if cov[ai] == 4)})
        print(f"one-armC {t}: model, deficiency {sorted(poolC[-1]['def'])}", flush=True)
    print(f"pools: B {len(poolB)}, C {len(poolC)}")
    tried = 0
    for mB, mC in itertools.product(poolB, poolC):
        if mB["def"] & mC["def"]:
            continue
        tried += 1
        print(f"gluing B-def {sorted(mB['def'])} with C-def {sorted(mC['def'])}", flush=True)
        r = glue(mB, mC)
        if r is None:
            print("   empty cross domain", flush=True)
            continue
        res, arms, words = r
        verdict = "SAT" if res not in (None, "UNKNOWN") else ("UNSAT" if res is None else "UNKNOWN")
        print("   pair stage:", verdict, flush=True)
        if res not in (None, "UNKNOWN"):
            bad = check_two_arm(M, arms, words, res)
            print("   check failures:", len(bad), bad[:3])
            if not bad and a.out:
                with open(a.out, "w") as fh:
                    fh.write("# assembled from two one-arm models\n")
                    fh.write("template lean-template-15-twisted=true\n")
                    for c, vs in arms.items():
                        fh.write(f"arm {c} " + " ".join(map(str, vs)) + "\n")
                    for v in sorted(words):
                        fh.write(f"word {v} " + " ".join(map(str, words[v])) + "\n")
                    for (x, y) in sorted(res):
                        fh.write(f"pair {x} {y} {res[(x, y)]}\n")
                print("WROTE", a.out)
                sys.exit(0)
    print("combinations tried:", tried)
