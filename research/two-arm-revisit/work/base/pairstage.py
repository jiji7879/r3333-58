"""Pair stage with the words fixed.

Given 28 words (14 slots in arm 1, 14 in arm 2) the remaining problem is only
to give every pair a colour: the "pair stage".  With the words fixed the
coverage law C1 and the word constraints Z, I are already decided, so what is
left is

  pair rule (G5)   the chosen colour f has M_f(x) cap M_f(y) = empty, and is
                   not the shared arm colour
  C2 caps (G6)     at most five colour-0 partners per slot inside each arm
  arm modules (G7) no monochromatic triangle inside an arm
  cross modules    no monochromatic 2+1 triangle
  C3 (G9)          no six-set of an arm is f-free

so the oracle is small: one variable per (pair, admissible colour).  `solve`
returns a list of (pair, colour) or None.
"""
import itertools
import os
import subprocess
import tempfile

from model import template_colours, template_edges

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../")
KISSAT = os.path.join(R, ".scratch/satcheck/bin/kissat")
CADICAL = "/opt/lean/bin/cadical"


def pair_domains(M, arms, words, family=("C2", "armT", "crossT", "C3")):
    """Admissible colours per pair, from the words alone."""
    E = template_edges(M)
    n = len(M)
    X = sorted(words)
    armour = {v: c for c, vs in arms.items() for v in vs}
    dom = {}
    for x, y in itertools.combinations(X, 2):
        d = []
        for f in range(4):
            if armour[x] == armour[y] == f:
                continue
            Mf = {a for a in range(n) if words[x][a] == f}
            Mg = {a for a in range(n) if words[y][a] == f}
            if not (Mf & Mg):
                d.append(f)
        dom[(x, y)] = d
    return dom


class PairCNF:
    def __init__(self):
        self.nv = 0
        self.cl = []

    def new(self):
        self.nv += 1
        return self.nv

    def add(self, *c):
        self.cl.append(tuple(c))

    def at_most(self, lits, k):
        n = len(lits)
        if k >= n:
            return
        if k == 0:
            for l in lits:
                self.add(-l)
            return
        s = [[self.new() for _ in range(k + 1)] for _ in range(n)]
        self.add(-lits[0], s[0][1])
        for j in range(2, k + 1):
            self.add(-s[0][j])
        for i in range(1, n):
            self.add(-lits[i], s[i][1])
            self.add(-s[i - 1][1], s[i][1])
            for j in range(2, k + 1):
                self.add(-lits[i], -s[i - 1][j - 1], s[i][j])
                self.add(-s[i - 1][j], s[i][j])
            self.add(-lits[i], -s[i - 1][k])

    def write(self, path):
        with open(path, "w") as fh:
            fh.write(f"p cnf {self.nv} {len(self.cl)}\n")
            fh.write("".join(" ".join(map(str, c)) + " 0\n" for c in self.cl))


def build_pair(slots_arms, words, dom, family=("C2", "armT", "crossT", "C3")):
    """slots_arms = {arm colour: [slots]}"""
    cnf = PairCNF()
    X = sorted(words)
    armour = {v: c for c, vs in slots_arms.items() for v in vs}
    q = {}
    for (x, y), d in dom.items():
        if not d:
            return None, None            # infeasible by the words alone
        for f in d:
            q[x, y, f] = cnf.new()
        cnf.add(*[q[x, y, f] for f in d])
        for f, g in itertools.combinations(d, 2):
            cnf.add(-q[x, y, f], -q[x, y, g])
    if "C2" in family:
        for v in X:
            for c, vs in slots_arms.items():
                lits = [q[min(u, v), max(u, v), 0] for u in vs
                        if u != v and 0 in dom[(min(u, v), max(u, v))]]
                cnf.at_most(lits, 5)
    if "armT" in family:
        for c, vs in slots_arms.items():
            for tri in itertools.combinations(vs, 3):
                allowed = [0, 1, 2, 3]
                for f in allowed:
                    lits = [q.get((min(u, v), max(u, v), f))
                            for u, v in itertools.combinations(tri, 2)]
                    if any(l is None for l in lits):
                        continue
                    cnf.add(*[-l for l in lits])
    if "crossT" in family:
        for a1, a2 in ((1, 2), (2, 1)):
            vs1, vs2 = slots_arms.get(a1) or [], slots_arms.get(a2) or []
            for u, v in itertools.combinations(vs1, 2):
                for y in vs2:
                    for f in range(4):
                        lits = [q.get((min(u, v), max(u, v), f)),
                                q.get((min(u, y), max(u, y), f)),
                                q.get((min(v, y), max(v, y), f))]
                        if any(l is None for l in lits):
                            continue
                        cnf.add(-lits[0], -lits[1], -lits[2])
    if "C3" in family:
        for c, vs in slots_arms.items():
            for S in itertools.combinations(vs, 6):
                for f in range(4):
                    lits = [q.get((min(u, v), max(u, v), f))
                            for u, v in itertools.combinations(S, 2)]
                    if any(l is None for l in lits):
                        continue
                    cnf.add(*lits)
    return cnf, q


def solve(slots_arms, words, family=("C2", "armT", "crossT", "C3"), solver="kissat",
          timelimit=20, workdir=None):
    """Returns dict {(x,y): colour} or None (infeasible) or 'UNKNOWN'."""
    M = template_colours(15, twisted=True)
    dom = pair_domains(M, slots_arms, words)
    cnf, q = build_pair(slots_arms, words, dom, family)
    if cnf is None:
        return None
    d = workdir or tempfile.mkdtemp(prefix="ps", dir=".")
    path = os.path.join(d, "pair.cnf")
    cnf.write(path)
    if solver == "kissat":
        cmd = [KISSAT, f"--time={timelimit}", path]
        out = subprocess.run(cmd, capture_output=True, text=True).stdout
    else:
        cmd = [CADICAL, "-t", str(timelimit), path]
        out = subprocess.run(cmd, capture_output=True, text=True).stdout
    if "s SATISFIABLE" in out:
        true = set()
        for line in out.splitlines():
            if line.startswith("v"):
                for tok in line.split()[1:]:
                    val = int(tok)
                    if val > 0:
                        true.add(val)
        res = {}
        for (x, y, f), var in q.items():
            if var in true:
                res[(x, y)] = f
        for (x, y) in itertools.combinations(sorted(words), 2):
            if (x, y) not in res:
                return None
        return res
    if "s UNSATISFIABLE" in out:
        return None
    return "UNKNOWN"


if __name__ == "__main__":
    import argparse
    from model import check_two_arm, read_witness

    ap = argparse.ArgumentParser()
    ap.add_argument("wit")
    ap.add_argument("--families", default="C2,armT,crossT,C3")
    a = ap.parse_args()
    tpl, arms, words, pairs = read_witness(a.wit)
    fam = tuple(a.families.split(","))
    print("slots:", {c: len(v) for c, v in arms.items()}, "families:", fam)
    bad = check_two_arm(template_colours(15, True), arms, words, pairs)
    print("witness as given:", len(bad), "failures;  first:", bad[:3])
    res = solve(arms, words, fam)
    print("pair stage:", "UNSAT" if res is None else
          ("UNKNOWN" if res == "UNKNOWN" else f"SAT ({len(res)} pairs)"))
    if res not in (None, "UNKNOWN"):
        bad2 = check_two_arm(template_colours(15, True), arms, words, res)
        print("with the solved pair stage:", len(bad2), "failures; first:", bad2[:3])
