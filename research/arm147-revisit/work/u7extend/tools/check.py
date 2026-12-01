"""Independent definition-level checker for a two-arm (14,k)+XT model.

Takes a DIMACS model, decodes only the WORDS (the c-variables), and then re-solves
the pair-colouring stage with a CNF built from scratch here (no clause, variable or
cardinality encoding is shared with enc.py).  All branch families are then checked
against the definition:

  W1  exactly five 0s per word                                  [m(x) = 5]
  W2  M_f(x) f-independent in the template, f = 1,2,3
  C1  per-arm coverage: 4 <= |N_0(a) cap arm| <= 5 on a 14-arm, <= 5 on a short arm
      and, on a 14-arm, exactly ten 5s and five 4s
  P   a colour with disjoint M-parts on every pair, never the arm colour inside an arm
  T   no monochromatic triple inside an arm
  XT  no monochromatic triple with vertices in two arms
  E5  x in arm of root colour g, f != g  =>  |N_f(x) cap arm| <= 5   (arm_part_le_five)
  E6  a in A, arm of root colour g, f != g  =>  |N_f(a) cap arm| <= 5

usage: check.py <template.col> <sizes> <model-file> [<model-file>...]
"""
import sys, itertools, json
from pysat.solvers import Glucose3

ART = "/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/artifacts/"


def load(p):
    t = open(p).read().split()
    n, k = int(t[0]), int(t[1])
    v = list(map(int, t[2:2 + n * n]))
    return [v[i * n:(i + 1) * n] for i in range(n)]


def read_model(paths):
    val = {}
    for p in paths:
        for line in open(p):
            if not line.startswith('v'):
                continue
            for tok in line.split()[1:]:
                try:
                    l = int(tok)
                except ValueError:
                    continue
                if l:
                    val[abs(l)] = l > 0
    return val


def main():
    templ, sizes_s, *models = sys.argv[1:]
    sizes = [int(t) for t in sizes_s.split(',')]
    offs = []
    acc = 0
    for s in sizes:
        offs.append((acc, acc + s))
        acc += s
    N = acc
    Tm = load(ART + templ)
    ordmap = {0: 1, 1: 2, 2: 3}

    def arm(x):
        for i, (lo, hi) in enumerate(offs):
            if lo <= x < hi:
                return i
        raise KeyError(x)

    def armcol(x):
        return arm(x) + 1

    val = read_model(models)
    sys.path.insert(0, '.')
    import enc
    C, _N, pool = enc.build(templ, sizes, xt=True, out=None)

    def truth(name):
        v = pool.id(name)
        if v not in val:
            raise SystemExit(f"variable {name} not in model")
        return val[v]

    word = [[None] * 15 for _ in range(N)]
    for x in range(N):
        for a in range(15):
            cs = [f for f in range(4) if truth(('c', x, a, f))]
            assert len(cs) == 1, (x, a, cs)
            word[x][a] = cs[0]
    fails = []

    def chk(cond, msg):
        if not cond:
            fails.append(msg)

    # W1, W2
    for x in range(N):
        w = word[x]
        chk(sum(1 for f in w if f == 0) == 5, f"W1 x={x}")
        for f in (1, 2, 3):
            M = [a for a in range(15) if w[a] == f]
            for a, b in itertools.combinations(M, 2):
                chk(Tm[a][b] != f - 1, f"W2 x={x} f={f} {a}{b}")
    # C1
    cov = {}
    for i, (lo, hi) in enumerate(offs):
        for a in range(15):
            c = sum(1 for x in range(lo, hi) if word[x][a] == 0)
            cov[(i, a)] = c
            chk(c <= 5, f"C1>5 arm{i} a={a} c={c}")
            if hi - lo >= 14:
                chk(c >= 4, f"C1<4 arm{i} a={a} c={c}")
        if hi - lo >= 14:
            prof = sorted(cov[(i, a)] for a in range(15))
            chk(prof == [4] * 5 + [5] * 10, f"C1 profile arm{i} {prof}")
    # pair stage, from scratch
    D = {}
    for x, y in itertools.combinations(range(N), 2):
        al = set(range(4))
        if arm(x) == arm(y):
            al.discard(armcol(x))
        D[x, y] = sorted(f for f in al
                         if all(not (word[x][a] == f and word[y][a] == f)
                                for a in range(15)))
    var = {}
    for p in D:
        for f in D[p]:
            var[p[0], p[1], f] = len(var) + 1
    cls = []
    for p, fs in D.items():
        cls.append([var[p[0], p[1], f] for f in fs])       # some allowed colour
    for x, y, z in itertools.combinations(range(N), 3):
        for f in range(4):
            lits = []
            for (p, q) in (((x, y)), ((x, z)), ((y, z))):
                if (min(p, q), max(p, q), f) in var:
                    lits.append(var[min(p, q), max(p, q), f])
                else:
                    lits = None
                    break
            if lits:
                cls.append([-l for l in lits])
    with Glucose3(bootstrap_with=cls) as s:
        if not s.solve():
            fails.append("PAIR STAGE UNSAT under my own from-scratch encoding")
            col = {}
        else:
            m = set(l for l in s.get_model() if l > 0)
            col = {}
            for (x, y, f), v in var.items():
                if v in m:
                    col.setdefault((x, y), []).append(f)
    for p, fs in col.items():
        chk(len(fs) == 1, f"PAIR {p} got {fs}")
    col = {p: fs[0] for p, fs in col.items() if len(fs) == 1}
    # T, XT on the selection
    for x, y, z in itertools.combinations(range(N), 3):
        f = col.get((x, y))
        if f is not None and col.get((x, z)) == f and col.get((y, z)) == f:
            fails.append(f"TRI {x},{y},{z} f={f} arms {arm(x)}{arm(y)}{arm(z)}")
    # E5, E6 on the selection
    for i, (lo, hi) in enumerate(offs):
        g = i + 1
        for x in range(lo, hi):
            for f in range(4):
                if f == g:
                    continue
                c = sum(1 for y in range(lo, hi) if y != x and col.get((min(x, y), max(x, y))) == f)
                chk(c <= 5, f"E5 arm{i} x={x} f={f} c={c}")
        for a in range(15):
            for f in range(4):
                if f == g:
                    continue
                c = sum(1 for x in range(lo, hi) if word[x][a] == f)
                chk(c <= 5, f"E6 arm{i} a={a} f={f} c={c}")
    # coverage of X by pair colours (a statistic, not a constraint)
    cnt = {f: 0 for f in range(4)}
    for p, f in col.items():
        cnt[f] += 1
    print(f"template={templ} sizes={sizes} slots={N} pairstage_vars={len(var)}")
    print("  per-arm coverage profiles: " + "; ".join(
        f"arm{i}({hi-lo}) {sorted(cov[(i,a)] for a in range(15))}"
        for i, (lo, hi) in enumerate(offs)))
    print(f"  pair colours used: {cnt}")
    print(f"  failures: {len(fails)}")
    for m in fails[:25]:
        print("   ", m)
    if not fails:
        print("  ALL FAMILIES HOLD (checked from the definition, pair stage re-solved from scratch)")
        json.dump({'template': templ, 'sizes': sizes, 'words': word,
                   'paircols': [[p[0], p[1], f] for p, f in col.items()]},
                  open(f"wit/{templ.split('_')[2]}_{sizes_s}.json", 'w'))
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
