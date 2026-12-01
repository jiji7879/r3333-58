"""A from-the-definitions encoder for the two-arm instance, written from the
branch definition alone (member m4, direction D4, swarm smx4t4hl6).

NOTHING here is copied from .ultramath/smwrmwgf7/m8/tools/enc.py.  Variables are
symbolic from the start:

    ('w', x, a, f)   the edge {x, a} (x a slot, a in the 15-arm A) has colour f
    ('q', x, y, f)   the edge {x, y} (x<y slots) has colour f

and the clause set is built from these definitions only:

  The object.  A triangle-free 4-edge-colouring of K_58, with a root r whose
  colour class sizes are (15,14,14,14):
      A = N_0(r),  |A| = 15;   B = N_1(r), C = N_2(r), D = N_3(r), |.| = 14.
  Branch hypotheses used by the two-arm instance (the "uniform fully-sending"
  child): every point of A is 0-critical, and m(x) = |N_0(x) cap A| <= 5 for
  every x outside; with |V| = 58 these force m(x) = 5 and d_0(a) = 15
  (kernel lemma K58.uniform_child; re-derived in covlaw.py).

  Consequences, one per family:
    T0  one colour per edge                                  -> onehot
    Z   m(x) = 5                                              -> Z
    I   if a,a' in A are joined by colour f and x sees colour f at both, then
        a-x-a' is a monochromatic f-triangle                   -> I
    P   the colour of an edge x,y is a single colour; it is not the arm colour
        when x,y share an arm (r would close a triangle), and its f-part is
        disjoint from the other's f-part (a-x-y would be a triangle)
                                                              -> pair, pairuniq
    C1  s_P(a) = |N_0(a) cap P| <= 5 by mixture |N_f(x) cap N_g(u)| <= 5 with
        u = r, f = 0, g = arm colour; s_B+s_C+s_D = 14 because d_0(a) = 15 and
        no 0-edge in A; hence s_B, s_C, s_D in {4,5} and s_B+s_C in {9,10}
                                                              -> C1, C1sum
    C2  t_P(x) = |N_0(x) cap P| <= 5, the same mixture bound  -> C2
    T   no monochromatic triangle inside an arm (f != the arm's root colour)
        and none of shape 2+1 across two arms                 -> armT, crossT
    C3  a 6-set of an arm with no edge of colour f (f != the arm colour) is
        2-coloured, so R(3,3)=6 gives a monochromatic triangle  -> C3
"""
import itertools


def build(nB, nC, M, fam=None):
    """Return (clauses, card, meta).

    clauses: list of (tag, tuple of signed symbolic literals)
    card:    list of (tag, tuple of symbolic literals, k) meaning "at most k"
    meta:    dict
    """
    allf = {"onehot", "Z", "I", "pair", "pairuniq", "C1", "C1sum", "C2",
            "armT", "crossT", "C3"}
    fam = allf if fam is None else set(fam)
    nA = len(M)
    A = list(range(nA))
    slots = [("B", i) for i in range(nB)] + [("C", i) for i in range(nC)]
    arm = {s: (1 if s[0] == "B" else 2) for s in slots}
    Aedges = {f: [(a, b) for a in A for b in A if a < b and M[a][b] == f]
              for f in (1, 2, 3)}

    def w(x, a, f):
        return ("w", x, a, f)

    def q(x, y, f):
        assert x != y
        return ("q", min(x, y), max(x, y), f)

    def lit(sym, pos=1):
        return sym if pos else ("-",) + sym

    def allow(x, y):
        """colours an edge x,y may carry: everything but its shared arm colour"""
        return [f for f in range(4) if not (arm.get(x) == arm.get(y) == f)]

    cl = []
    card = []

    def add(tag, lits):
        cl.append((tag, tuple(lits)))

    # T0: exactly one colour per (slot, arm point)
    if "onehot" in fam:
        for x in slots:
            for a in A:
                add("onehot", [lit(w(x, a, f)) for f in range(4)])
                for f, g in itertools.combinations(range(4), 2):
                    add("onehot", [lit(w(x, a, f), 0), lit(w(x, a, g), 0)])

    # Z: exactly five zeros per word
    if "Z" in fam:
        for x in slots:
            L = tuple(lit(w(x, a, 0)) for a in A)
            card.append(("Z>=5", L, len(L) - 5))     # at least 5
            card.append(("Z<=5", L, 5))

    # I: the f-part of a word is f-independent in the template
    if "I" in fam:
        for x in slots:
            for f in (1, 2, 3):
                for a, b in Aedges[f]:
                    add("I", [lit(w(x, a, f), 0), lit(w(x, b, f), 0)])

    # C1: per-arm coverage in {4,5}; the exact sum law at 14+14
    if "C1" in fam:
        for a in A:
            colB = tuple(lit(w(x, a, 0)) for x in slots if x[0] == "B")
            colC = tuple(lit(w(x, a, 0)) for x in slots if x[0] == "C")
            for tag, col, size in (("C1B", colB, nB), ("C1C", colC, nC)):
                if size == 0:
                    continue
                card.append((tag + "<=5", col, min(5, size)))
                # the lower bound 4 is implied only for a COMPLETE arm
                if size >= 5:
                    card.append((tag + ">=4", col, len(col) - 4))
            if nB == 14 and nC == 14 and "C1sum" in fam:
                tot = tuple(lit(w(x, a, 0)) for x in slots)
                card.append(("C1sum<=10", tot, 10))
                card.append(("C1sum>=9", tot, len(tot) - 9))

    # pair colours: one colour per pair from the admissible set, disjoint parts
    for x, y in itertools.combinations(slots, 2):
        if "pair" in fam:
            add("pair", [lit(q(x, y, f)) for f in allow(x, y)])
            for f in allow(x, y):
                for a in A:
                    add("pair", [lit(q(x, y, f), 0),
                                 lit(w(x, a, f), 0), lit(w(y, a, f), 0)])
        if "pairuniq" in fam:
            for f, g in itertools.combinations(allow(x, y), 2):
                add("pairuniq", [lit(q(x, y, f), 0), lit(q(x, y, g), 0)])

    # C2: colour-0 degree of a slot inside an arm
    if "C2" in fam:
        for x in slots:
            for P in ("B", "C"):
                L = tuple(lit(q(x, u, 0)) for u in slots if u[0] == P and u != x)
                if L:
                    card.append(("C2", L, 5))

    # T: arm modules (f != the arm's root colour)
    if "armT" in fam:
        for P, col in (("B", 1), ("C", 2)):
            vs = [x for x in slots if x[0] == P]
            for tri in itertools.combinations(vs, 3):
                for f in [f for f in range(4) if f != col]:
                    add("armT", [lit(q(u, v, f), 0)
                                 for u, v in itertools.combinations(tri, 2)])

    # T: 2+1 monochromatic triangles across two arms
    if "crossT" in fam:
        for P, P2 in (("B", "C"), ("C", "B")):
            vs1 = [x for x in slots if x[0] == P]
            vs2 = [x for x in slots if x[0] == P2]
            for x, y in itertools.combinations(vs1, 2):
                for z in vs2:
                    for f in allow(x, y):
                        add("crossT", [lit(q(x, y, f), 0),
                                       lit(q(x, z, f), 0),
                                       lit(q(y, z, f), 0)])

    # C3: no f-free six-set inside an arm (R(3,3) = 6)
    if "C3" in fam:
        for P, col in (("B", 1), ("C", 2)):
            vs = [x for x in slots if x[0] == P]
            for S in itertools.combinations(vs, 6):
                for f in [f for f in range(4) if f != col]:
                    add("C3", [lit(q(u, v, f)) for u, v in itertools.combinations(S, 2)])

    meta = dict(nA=nA, slots=slots, arm=arm, slotset=set(slots))
    return cl, card, meta
