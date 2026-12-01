"""My own encoder for the two-arm (14,k)+XT instance, on either K15 template.

Base families (all implied by the uniform fully-sending branch -- see REPORT.md):
 (1) cell: each slot x and position a in A gets exactly one colour in 0..3
     ('word' of x);  exactly five 0s                                        [m(x)=5]
 (2) M_f(x) is f-independent in the template, f=1,2,3                       [triangles a,a',x]
 (3) per-arm coverage: for an arm of >=14 slots, 4 <= |N_0(a) cap arm| <= 5;  for
     a shorter arm only <= 5                                                [mixture, u=r]
 (4) pair rule: for every pair x,y of slots an allowed colour f exists whose
     M_f-parts are disjoint                                                 [triangle a,x,y]
 (T) no monochromatic triple inside an arm
 (XT) no monochromatic triple with vertices in two different arms
EXTRA families (also implied by the branch; --extra):
 (E1) |M_f(x)| <= 5, f=1,2,3   [alpha(class f in the template)=5]
 (E2) d_f(x) <= 16: |M_f(x)| + |N_f(x) cap X| <= 16  (cardinality over A-parts and
      X-pairs of colour f per f)                                            [R(3,3,3)=17]
 (E3) d_f(a) <= 16 for a in A, f ordinary: |N_f(a) cap X| <= 16 - deg_f^A(a)
 (E4) |N_0(a) cap arm_B| + |N_0(a) cap arm_C| >= k-5   (third arm D supplies <=5
      and the truncated tail of C supplies <= 14-k)
"""
import itertools, json
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool, CNF

ART = "/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/artifacts/"


def load(p):
    t = open(p).read().split()
    n, k = int(t[0]), int(t[1])
    v = list(map(int, t[2:2 + n * n]))
    return [v[i * n:(i + 1) * n] for i in range(n)]


def build(template, sizes, xt=True, module=True, rowdeg=True, extra=False,
          degcap=True, e4=True, e1=True, fix=None, out=None, sort=False,
          e3=True, d0cap=True, e5=True, e6=True, restrict=None, restrict_slots=None, sort_blocks=None):
    Tm = load(ART + template)
    ordmap = {0: 1, 1: 2, 2: 3}
    pool = IDPool()
    C = CNF()
    fam = []
    cum = [0]

    def mark(name):
        now = len(C.clauses)
        fam.append((name, now - cum[0]))
        cum[0] = now

    def c(x, a, f):
        return pool.id(('c', x, a, f))

    def q(x, y, f):
        if x > y:
            x, y = y, x
        return pool.id(('q', x, y, f))

    offs = []
    acc = 0
    for s in sizes:
        offs.append((acc, acc + s))
        acc += s
    N = acc

    def arm(x):
        for i, (lo, hi) in enumerate(offs):
            if lo <= x < hi:
                return i
        raise KeyError(x)

    def armcol(x):
        return arm(x) + 1

    def allowed(x, y):
        al = set(range(4))
        if x != y and arm(x) == arm(y):
            al.discard(armcol(x))
        return sorted(al)

    # (1) cells + exactly five zeros
    for x in range(N):
        for a in range(15):
            C.append([c(x, a, f) for f in range(4)])
            for f, g in itertools.combinations(range(4), 2):
                C.append([-c(x, a, f), -c(x, a, g)])
        C.extend(CardEnc.equals([c(x, a, 0) for a in range(15)], bound=5,
                                vpool=pool, encoding=EncType.seqcounter).clauses)
    mark("(1) cells + exactly five zeros")
    # (2) ordinary-part independence in the template
    for x in range(N):
        for a, b in itertools.combinations(range(15), 2):
            f = ordmap[Tm[a][b]]
            C.append([-c(x, a, f), -c(x, b, f)])
    mark("(2) ordinary-part independence")
    # (3) per-arm coverage
    if rowdeg:
        for i, (lo, hi) in enumerate(offs):
            for a in range(15):
                col = [c(x, a, 0) for x in range(lo, hi)]
                C.extend(CardEnc.atmost(col, bound=5, vpool=pool,
                                        encoding=EncType.seqcounter).clauses)
                if hi - lo >= 14:
                    C.extend(CardEnc.atleast(col, bound=4, vpool=pool,
                                             encoding=EncType.seqcounter).clauses)
    mark("(3) per-arm coverage 4/5")
    # (4) pair rule
    for x, y in itertools.combinations(range(N), 2):
        al = allowed(x, y)
        for f in al:
            for a in range(15):
                C.append([-q(x, y, f), -c(x, a, f), -c(y, a, f)])
        C.append([q(x, y, f) for f in al])
    mark("(4) pair rule")
    # (T) inside an arm
    if module:
        for lo, hi in offs:
            slots = list(range(lo, hi))
            al = allowed(lo, lo + 1) if hi - lo >= 2 else [0, 2, 3]
            for x, y, z in itertools.combinations(slots, 3):
                for f in al:
                    C.append([-q(x, y, f), -q(y, z, f), -q(x, z, f)])
    mark("(T) arm triangle-freeness")
    # (XT)
    if xt:
        for (i1, (lo1, hi1)), (i2, (lo2, hi2)) in itertools.combinations(
                list(enumerate(offs)), 2):
            A1 = list(range(lo1, hi1))
            A2 = list(range(lo2, hi2))
            for x, y in itertools.combinations(A1, 2):
                for z in A2:
                    for f in range(4):
                        if f in allowed(x, y) and f in allowed(x, z) and f in allowed(y, z):
                            C.append([-q(x, y, f), -q(x, z, f), -q(y, z, f)])
            for y, z in itertools.combinations(A2, 2):
                for x in A1:
                    for f in range(4):
                        if f in allowed(y, z) and f in allowed(x, y) and f in allowed(x, z):
                            C.append([-q(y, z, f), -q(x, y, f), -q(x, z, f)])
    mark("(XT) cross-arm triangle-freeness")
    # ---- extras (all implied by the branch) ----
    if extra and e1:
        for x in range(N):
            for f in (1, 2, 3):
                C.extend(CardEnc.atmost([c(x, a, f) for a in range(15)], bound=5,
                                        vpool=pool, encoding=EncType.seqcounter).clauses)
    mark("(E1) |M_f(x)| <= 5")
    if extra and d0cap:
        # d_0(x) <= 16 and |M_0(x)| = 5  ==>  |N_0(x) cap X| <= 11
        for x in range(N):
            lits = [q(x, y, 0) for y in range(N) if y != x]
            if 11 < len(lits):
                C.extend(CardEnc.atmost(lits, bound=11, vpool=pool,
                                        encoding=EncType.seqcounter).clauses)
    mark("(E2) d_0(x) <= 16")
    if extra and degcap:
        # d_f(x) <= 16 : |M_f(x)| + |N_f(x) cap X| <= 16, f = 1,2,3
        for x in range(N):
            for f in (1, 2, 3):
                lits = [c(x, a, f) for a in range(15)] + \
                       [q(x, y, f) for y in range(N) if y != x]
                if 16 < len(lits):
                    C.extend(CardEnc.atmost(lits, bound=16, vpool=pool,
                                            encoding=EncType.seqcounter).clauses)
    mark("(E2b) d_f(x) <= 16")
    if extra and e3:
        # a in A, f ordinary: |N_f(a) cap X| <= 16 - deg_f^A(a)
        for a in range(15):
            for f in (1, 2, 3):
                dg = sum(1 for b in range(15) if b != a and ordmap[Tm[a][b]] == f)
                lits = [c(x, a, f) for x in range(N)]
                if 16 - dg < N:
                    C.extend(CardEnc.atmost(lits, bound=16 - dg, vpool=pool,
                                            encoding=EncType.seqcounter).clauses)
    mark("(E3) d_f(a) <= 16")
    if extra and e4 and len(sizes) >= 2:
        k = sizes[1]
        if k - 5 > 0:
            for a in range(15):
                lits = [c(x, a, 0) for x in range(0, N)]
                C.extend(CardEnc.atleast(lits, bound=k - 5, vpool=pool,
                                         encoding=EncType.seqcounter).clauses)
    mark("(E4) two-arm coverage floor")
    # (E5) intra-arm 4/5 split: K58.arm_part_le_five with u = r:
    #   a in N_g(r) and f != g  ==>  |N_f(a) cap N_g(r)| <= 5.
    if e5:
        for i, (lo, hi) in enumerate(offs):
            g = i + 1
            for x in range(lo, hi):
                for f in range(4):
                    if f == g:
                        continue
                    lits = [q(x, y, f) for y in range(lo, hi) if y != x]
                    if 5 < len(lits):
                        C.extend(CardEnc.atmost(lits, bound=5, vpool=pool,
                                                encoding=EncType.seqcounter).clauses)
    mark("(E5) intra-arm 4/5 split")
    # (E6) column form of mixture with u = r: for a in A and an arm of root colour g,
    #   f != g  ==>  |N_f(a) cap arm| <= 5.
    if e6:
        for a in range(15):
            for i, (lo, hi) in enumerate(offs):
                g = i + 1
                for f in range(4):
                    if f == g:
                        continue
                    if f == 0 and hi - lo >= 14:
                        continue          # already in (3) with the sharper lower bound
                    lits = [c(x, a, f) for x in range(lo, hi)]
                    if 5 < len(lits):
                        C.extend(CardEnc.atmost(lits, bound=5, vpool=pool,
                                                encoding=EncType.seqcounter).clauses)
    mark("(E6) column mixture with u = r")
    # (SORT) lexicographically non-decreasing words inside each arm.  Permuting the
    # slots of an arm is an automorphism of every family above, so this removes no
    # model up to relabelling; validated by pinning a known model's sorted words.
    if sort:
        for lo, hi in offs:
            for i in range(lo, hi - 1):
                x, y = i, i + 1
                prev = None
                for pos in range(15):
                    for val in range(4):
                        lits = [-c(x, pos, val)] + [c(y, pos, w) for w in range(val, 4)]
                        if prev is not None:
                            lits.append(-prev)
                        C.append(lits)
                    ea = pool.id(('eq', x, pos))
                    if prev is not None:
                        C.append([-ea, prev])
                    for val in range(4):
                        C.append([-ea, -c(x, pos, val), c(y, pos, val)])
                        C.append([-ea, -c(y, pos, val), c(x, pos, val)])
                        lits = [-c(x, pos, val), -c(y, pos, val), ea]
                        if prev is not None:
                            lits.append(-prev)
                        C.append(lits)
                    prev = ea
    if sort_blocks:
        # lexicographic non-decreasing words inside each listed slot interval.
        # Sound: permuting slots inside one such interval is an automorphism of every
        # family above (all of them are slot-symmetric), so no model class is lost.
        for lo, hi in sort_blocks:
            for i in range(lo, hi - 1):
                x, y = i, i + 1
                prev = None
                for pos in range(15):
                    for val in range(4):
                        lits = [-c(x, pos, val)] + [c(y, pos, w) for w in range(val, 4)]
                        if prev is not None:
                            lits.append(-prev)
                        C.append(lits)
                    ea = pool.id(('eb', x, pos))
                    if prev is not None:
                        C.append([-ea, prev])
                    for val in range(4):
                        C.append([-ea, -c(x, pos, val), c(y, pos, val)])
                        C.append([-ea, -c(y, pos, val), c(x, pos, val)])
                        lits = [-c(x, pos, val), -c(y, pos, val), ea]
                        if prev is not None:
                            lits.append(-prev)
                        C.append(lits)
                    prev = ea
    mark("(SORTB) block symmetry break")
    mark("(SORT) lex symmetry break")
    # (RESTRICT) restrict the words of one arm to an explicit list of words.
    # A restricted instance is a SUB-instance, so SAT of it proves SAT of the full
    # instance: this is used only to exhibit models, never to claim UNSAT.
    if restrict:
        for i, wl in restrict.items():
            lo, hi = (offs[i] if not isinstance(i, tuple) else i)
            for x in range(lo, hi):
                sel = []
                for j, w in enumerate(wl):
                    sj = pool.id(('sel', x, j))
                    sel.append(sj)
                    for a in range(15):
                        C.append([-sj, c(x, a, w[a])])
                C.append(sel)
    if restrict_slots:
        for x, wl in restrict_slots.items():
            sel = []
            for j, w in enumerate(wl):
                sj = pool.id(('rg', x, j))
                sel.append(sj)
                for a in range(15):
                    C.append([-sj, c(x, a, w[a])])
            C.append(sel)
    mark("(RESTRICT) slot words restricted to a list")
    if fix:
        for i, w in enumerate(fix):
            for a, f in enumerate(w):
                C.append([c(i, a, f)])
    mark("(FIX) pinned words")
    if out:
        C.to_file(out)
    C.families = fam
    return C, N, pool


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", default="k15_template_Uminus_aut10_m4.col")
    ap.add_argument("--slots", default="14,12")
    ap.add_argument("--no-xt", action="store_true")
    ap.add_argument("--extra", action="store_true")
    ap.add_argument("--sort", action="store_true")
    ap.add_argument("--no-e3", action="store_true")
    ap.add_argument("--no-d0cap", action="store_true")
    ap.add_argument("--no-degcap", action="store_true")
    ap.add_argument("--no-e5", action="store_true")
    ap.add_argument("--no-e6", action="store_true")
    ap.add_argument("--base", action="store_true")
    ap.add_argument("--fix", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sizes = [int(t) for t in a.slots.split(",")]
    import json
    fix = json.load(open(a.fix)) if a.fix else None
    C, N, pool = build(a.template, sizes, xt=not a.no_xt,
                       extra=(a.extra and not a.base), out=a.out,
                       sort=a.sort, e3=not a.no_e3, d0cap=not a.no_d0cap,
                       degcap=not a.no_degcap, fix=fix, e5=not a.no_e5,
                       e6=not a.no_e6)
    print(f"{a.out}: template={a.template} slots={sizes} N={N} vars={C.nv} clauses={len(C.clauses)}")
    for name, k in C.families:
        if k:
            print(f"    {k:7d}  {name}")
