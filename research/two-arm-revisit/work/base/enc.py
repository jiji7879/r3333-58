"""Encoder for the two-arm projection of the (15,14,14,14) branch.  Member m8.

Every clause family is printed with its count and the lemma it comes from, so
the clause set can be audited family by family (see REVIEW_WANTED in REPORT.md).
Use `--selftest` to check the cardinality encoding by exhaustive search.

The two-arm projection
----------------------
A genuine branch object has arms B, C, D of 14 slots.  Deleting all of D's
vertices keeps every constraint that refers to B u C only:
  words (Z), (I); pair colours and their rule; arm modules inside B and C;
  cross-arm modules between B and C; the per-slot colour-0 caps (C2).
What does *not* survive literally is the coverage law, because d_0(a) = 15
involves D.  But it survives as arithmetic, and this is the whole point of the
file: s_B(a) + s_C(a) = 14 - s_D(a) with 0 <= s_D(a) <= 5, so

        s_B(a) + s_C(a) in {9, 10},   and therefore s_B(a), s_C(a) in {4,5}.

So a genuine object with arms B, C *does* restrict to a model of this instance,
and UNSAT here refutes the uniform fully-sending branch.  (The earlier two-arm
instances only imposed s_B, s_C <= 5 or <= 14, which is why they came out SAT:
review/WALL_15141414_SWARM.md section 25 and the witness wit/a_14_14.wit, whose
coverage is 8..10.)
"""
import argparse
import itertools
import sys

from model import template_colours, template_edges


class CNF:
    def __init__(self):
        self.nv = 0
        self.clauses = []
        self.census = {}

    def new(self):
        self.nv += 1
        return self.nv

    def add(self, family, *cl):
        assert cl
        self.census[family] = self.census.get(family, 0) + 1
        self.clauses.append(tuple(cl))

    # --- Sinz sequential counter: at most k of lits -----------------------
    def at_most(self, family, lits, k):
        n = len(lits)
        if n == 0:
            if k < 0:                       # unsatisfiable by arithmetic
                v = self.new()
                self.add(family + "/empty", v)
                self.add(family + "/empty", -v)
            return
        if k >= n:
            return
        if k < 0:
            self.add(family + "/empty", lits[0])
            self.add(family + "/empty", -lits[0])
            return
        if k == 0:
            for l in lits:
                self.add(family, -l)
            return
        s = [[self.new() for _ in range(k + 1)] for _ in range(n)]
        self.add(family, -lits[0], s[0][1])
        for j in range(2, k + 1):
            self.add(family, -s[0][j])
        for i in range(1, n):
            self.add(family, -lits[i], s[i][1])
            self.add(family, -s[i - 1][1], s[i][1])
            for j in range(2, k + 1):
                self.add(family, -lits[i], -s[i - 1][j - 1], s[i][j])
                self.add(family, -s[i - 1][j], s[i][j])
            self.add(family, -lits[i], -s[i - 1][k])

    def at_least(self, family, lits, k):
        self.at_most(family, [-l for l in lits], len(lits) - k)

    def write(self, path):
        with open(path, "w") as fh:
            fh.write(f"p cnf {self.nv} {len(self.clauses)}\n")
            fh.write("".join(" ".join(map(str, cl)) + " 0\n" for cl in self.clauses))


# ------------------------------------------------------------------ builder

def build(nB, nC, fam=None, design=None, gammas=None):
    """fam: set of family tags to include.  Default: all sound families."""
    all_fam = {"Z", "I", "C1", "C1sum", "pair", "pairuniq", "C2", "armT", "crossT", "C3"}
    fam = all_fam if fam is None else fam
    M = template_colours(15, twisted=True)      # T^- template, campaign colours
    E = template_edges(M)
    A = list(range(15))
    slots = [("B", 1, i) for i in range(nB)] + [("C", 2, i) for i in range(nC)]
    idx = {s: k for k, s in enumerate(slots)}
    X = list(idx)
    armour = {s: s[1] for s in slots}

    cnf = CNF()
    cell = {(v, a, f): cnf.new() for v in X for a in A for f in range(4)}
    for v in X:
        for a in A:
            cnf.add("G1_onehot", *[cell[v, a, f] for f in range(4)])
            for f, g in itertools.combinations(range(4), 2):
                cnf.add("G1_onehot", -cell[v, a, f], -cell[v, a, g])
    if design is not None:
        # fix the zero-part of every slot: a cube.  Z and C1 are then decided
        # by propagation, so their cardinality machinery is switched off.
        assert len(design) == len(slots)
        for k, v in enumerate(slots):
            zero = set(design[k])
            assert len(zero) == 5, (k, zero)
            for a in A:
                if a in zero:
                    for f in (1, 2, 3):
                        cnf.add("G0_design", -cell[v, a, f])
                else:
                    cnf.add("G0_design", -cell[v, a, 0])
    if "Z" in fam and design is None:
        for v in X:
            cnf.at_most("G2_Z_atmost5", [cell[v, a, 0] for a in A], 5)
            cnf.at_least("G2_Z_atleast5", [cell[v, a, 0] for a in A], 5)
    if "I" in fam:
        for v in X:
            for f in (1, 2, 3):
                for a, b in E[f]:
                    cnf.add("G3_I_part", -cell[v, a, f], -cell[v, b, f])

    # coverage: s_B(a), s_C(a) in {4,5} and s_B(a)+s_C(a) in {9,10}
    if "C1" in fam and design is None:
        arms = {"B": [s for s in slots if s[0] == "B"],
                "C": [s for s in slots if s[0] == "C"]}
        for a in A:
            for arm, size in (("B", nB), ("C", nC)):
                if size == 0:
                    continue            # an absent arm imposes nothing
                lits = [cell[v, a, 0] for v in arms[arm]]
                hi = min(5, size)
                lo = max(0, 4) if size >= 4 else 0
                cnf.at_most("G4_C1_atmost5", lits, hi)
                cnf.at_least("G4_C1_atleast4", lits, lo)
            if nB == 14 and nC == 14 and "C1sum" in fam:
                tot = [cell[v, a, 0] for v in X]
                cnf.at_most("G4_C1_sum_atmost10", tot, 10)
                cnf.at_least("G4_C1_sum_atleast9", tot, 9)

    # pair colours
    pairs = {}
    for x, y in itertools.combinations(X, 2):
        allowed = [f for f in range(4) if not (armour[x] == armour[y] == f)]
        for f in allowed:
            pairs[x, y, f] = cnf.new()
        if "pair" in fam:
            cnf.add("G5_pair_exists", *[pairs[x, y, f] for f in allowed])
            for f in allowed:
                for a in A:
                    cnf.add("G5_pair_disjoint", -pairs[x, y, f], -cell[x, a, f],
                            -cell[y, a, f])
        if "pairuniq" in fam:
            for f, g in itertools.combinations(allowed, 2):
                cnf.add("G5_pair_unique", -pairs[x, y, f], -pairs[x, y, g])

    # optional cube: prescribe each arm's internal 3-colouring
    if gammas is not None:
        for arm, gamma in zip(("B", "C"), gammas):
            if gamma is None:
                continue
            vs = [s2 for s2 in slots if s2[0] == arm]
            for i, j in itertools.combinations(range(len(vs)), 2):
                x, y = vs[i], vs[j]
                f = gamma[i][j] if isinstance(gamma[0], (list, tuple)) else gamma[i][j]
                cnf.add("G11_gamma", pairs[min(x, y), max(x, y), f])

    # C2: colour-0 degree of a slot inside an arm is <= 5
    if "C2" in fam:
        for v in X:
            for arm, size in (("B", nB), ("C", nC)):
                lits = [pairs[min(u, v), max(u, v), 0]
                        for u in slots if u[0] == arm and u != v]
                cnf.at_most("G6_C2_zero_deg", lits, 5)

    # T: arm modules
    if "armT" in fam:
        for arm in ("B", "C"):
            vs = [s for s in slots if s[0] == arm]
            col = 1 if arm == "B" else 2
            allowed = [f for f in range(4) if f != col]
            for tri in itertools.combinations(vs, 3):
                for f in allowed:
                    cnf.add("G7_armT",
                            *[-pairs[min(u, v), max(u, v), f]
                              for u, v in itertools.combinations(tri, 2)])

    # T: cross-arm modules (two in one arm, one in the other)
    if "crossT" in fam:
        for a1, a2 in (("B", "C"), ("C", "B")):
            vs1 = [s for s in slots if s[0] == a1]
            vs2 = [s for s in slots if s[0] == a2]
            for u, v in itertools.combinations(vs1, 2):
                fuv = [f for f in range(4)
                       if not (armour[u] == armour[v] == f)]
                for y in vs2:
                    for f in fuv:
                        cnf.add("G8_crossT", -pairs[min(u, v), max(u, v), f],
                                -pairs[min(u, y), max(u, y), f],
                                -pairs[min(v, y), max(v, y), f])

    # C3: six-set clauses
    if "C3" in fam:
        for arm in ("B", "C"):
            vs = [s for s in slots if s[0] == arm]
            col = 1 if arm == "B" else 2
            allowed = [f for f in range(4) if f != col]
            for S in itertools.combinations(vs, 6):
                for f in allowed:
                    cnf.add("G9_C3_sixset",
                            *[pairs[min(u, v), max(u, v), f]
                              for u, v in itertools.combinations(S, 2)])

    # ERRATA guard: a cardinality bound that exceeds its guards manufactures a
    # formula that is UNSAT for no reason.  Refuse to emit one.
    bad = [k for k in cnf.census if k.endswith("/empty")]
    if bad:
        raise SystemExit(f"REFUSED: over-constrained cardinality in {bad}; "
                         f"this instance would be UNSAT by arithmetic alone")
    return cnf, cell, pairs, slots, idx, armour


# ------------------------------------------------------------------ selftest

def selftest():
    """Exhaustively check the cardinality encoding on small instances."""
    import itertools as it
    for n, k in ((4, 1), (5, 2), (5, 0), (4, 3)):
        cnf = CNF()
        lits = [cnf.new() for _ in range(n)]
        cnf.at_most("t", lits, k)
        aux = list(range(n + 1, cnf.nv + 1))
        for mask in range(1 << n):
            want = bin(mask).count("1") <= k
            fixed = {(lits[i] if mask >> i & 1 else -lits[i]) for i in range(n)}
            got = False
            for am in range(1 << len(aux)):
                val = set(fixed)
                for j, v in enumerate(aux):
                    val.add(v if am >> j & 1 else -v)
                if all(any((l in val) for l in cl) for cl in cnf.clauses):
                    got = True
                    break
            assert got == want, ("at_most", n, k, mask, got, want)
        print(f"at_most({n},{k}) OK")
    print("cardinality selftest OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--nB", type=int, default=14)
    ap.add_argument("--nC", type=int, default=14)
    ap.add_argument("--families", default="all")
    ap.add_argument("--out", default=None)
    ap.add_argument("--design-file", default=None)
    ap.add_argument("--gammaB", default=None)
    ap.add_argument("--gammaC", default=None)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        sys.exit(0)
    fam = None if a.families == "all" else set(a.families.split(","))
    design = None
    if a.design_file:
        design = [tuple(map(int, line.split())) for line in open(a.design_file) if line.strip()]
        fam = (fam or {"Z", "I", "C1", "C1sum", "pair", "pairuniq", "C2", "armT",
                       "crossT", "C3"}) - {"Z", "C1", "C1sum"}
    gammas = None
    if a.gammaB or a.gammaC:
        def loadg(p, n):
            if not p:
                return None
            M2 = [list(map(int, line.split())) for line in open(p) if line.strip()]
            assert len(M2) == n and all(len(r) == n for r in M2), (len(M2), n)
            return M2
        gammas = (loadg(a.gammaB, a.nB), loadg(a.gammaC, a.nC))
        fam = (fam or {"Z", "I", "C1", "C1sum", "pair", "pairuniq", "C2", "armT",
                       "crossT", "C3"}) - {"armT"}
    cnf, cell, pairs, slots, idx, armour = build(a.nB, a.nC, fam, design, gammas)
    print(f"{a.nB}+{a.nC} arms: p cnf {cnf.nv} {len(cnf.clauses)}")
    for k in sorted(cnf.census):
        print(f"   {k:24s} {cnf.census[k]}")
    if a.out:
        cnf.write(a.out)
        print("wrote", a.out)
