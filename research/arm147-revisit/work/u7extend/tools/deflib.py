"""Definition-level machinery for the two-arm (14,k)+XT instance (no encoder).

Words: w in {0,1,2,3}^15 with exactly five 0s and M_f(w) independent in template
colour f-1 (f=1,2,3).  Pair stage: for each pair of slots an allowed colour f has
disjoint M_f parts (arm colour excluded inside an arm), and no triple is
monochromatic.

Nothing here shares code with enc.py: words are enumerated from the template
matrix and the pair stage is solved from scratch.
"""
import itertools, json, sys, time

ART = "/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/artifacts/"
from pysat.solvers import Glucose3


def load(p):
    t = open(p).read().split()
    n, k = int(t[0]), int(t[1])
    v = list(map(int, t[2:2 + n * n]))
    return [v[i * n:(i + 1) * n] for i in range(n)]


def valid_words(Tm, cache=None):
    """All words over 15 positions: exactly five 0s, M_f independent in colour f-1."""
    if cache:
        try:
            return json.load(open(cache))['words']
        except Exception:
            pass
    indep = []
    for f in range(3):
        S = []
        for mask in range(1 << 15):
            bits = [i for i in range(15) if mask >> i & 1]
            ok = True
            for i, j in itertools.combinations(bits, 2):
                if Tm[i][j] == f:
                    ok = False
                    break
            if ok:
                S.append(mask)
        indep.append(S)
    bysize = [[[] for _ in range(16)] for _ in range(3)]
    for f in range(3):
        for m in indep[f]:
            bysize[f][bin(m).count('1')].append(m)
    words = []
    for m1 in indep[0]:
        s1 = bin(m1).count('1')
        for m2 in indep[1]:
            if m1 & m2:
                continue
            need = 10 - s1 - bin(m2).count('1')
            if need < 0:
                continue
            for m3 in bysize[2][need]:
                if m3 & (m1 | m2):
                    continue
                w = [0] * 15
                for i in range(15):
                    if m1 >> i & 1:
                        w[i] = 1
                    elif m2 >> i & 1:
                        w[i] = 2
                    elif m3 >> i & 1:
                        w[i] = 3
                words.append(w)
    if cache:
        json.dump({'words': words}, open(cache, 'w'))
    return words


def masks(w):
    """(M_1, M_2, M_3, M_0) as bitmasks over the 15 positions."""
    m = [0, 0, 0, 0]
    for a, f in enumerate(w):
        m[f] |= 1 << a
    return m


def allowed_pair(Tm, wa, wb, same_arm=False, armcol=None):
    """Colours f with disjoint M_f parts; arm colour excluded inside an arm."""
    ma, mb = masks(wa), masks(wb)
    out = [f for f in range(4) if not (ma[f] & mb[f])]
    if same_arm:
        out = [f for f in out if f != armcol]
    return out


def pairstage(words, sizes, Tm, want_colouring=False):
    """Exact pair stage; returns None if UNSAT else {pair: colour} (or True)."""
    offs, acc = [], 0
    for s in sizes:
        offs.append((acc, acc + s))
        acc += s
    N = acc
    arm = [0] * N
    for i, (lo, hi) in enumerate(offs):
        for x in range(lo, hi):
            arm[x] = i
    M = [masks(w) for w in words]
    var, D = {}, {}
    for x, y in itertools.combinations(range(N), 2):
        al = [f for f in range(4) if not (M[x][f] & M[y][f])]
        if arm[x] == arm[y]:
            al = [f for f in al if f != arm[x] + 1]
        if not al:
            return None
        D[x, y] = al
        for f in al:
            var[x, y, f] = len(var) + 1
    cls = [[var[x, y, f] for f in D[x, y]] for x, y in D]
    for x, y, z in itertools.combinations(range(N), 3):
        for f in range(4):
            ks = [(x, y, f), (x, z, f), (y, z, f)]
            if all(t in var for t in ks):
                cls.append([-var[t] for t in ks])
    with Glucose3(bootstrap_with=cls) as s:
        if not s.solve():
            return None
        m = set(l for l in s.get_model() if l > 0)
    col = {}
    for (x, y, f), v in var.items():
        if v in m:
            col[(x, y)] = f
    if want_colouring:
        return col
    return True


def column_ok(words, sizes, extra=None, N=None):
    """C1 / E6 / (3) column caps: per arm, per position, per colour f != armcol and
    f=0 : count <= 5; a 14-arm additionally needs 4 <= count(f=0) <= 5."""
    allw = list(words) + ([extra] if extra else [])
    offs, acc = [], 0
    for s in sizes:
        offs.append((acc, acc + s))
        acc += s
    n = len(allw)
    for i, (lo, hi) in enumerate(offs):
        g = i + 1
        for a in range(15):
            cnt = {f: 0 for f in range(4)}
            for x in range(lo, min(hi, n)):
                cnt[allw[x][a]] += 1
            for f in range(4):
                if f == g:
                    continue
                if cnt[f] > 5:
                    return False
            if hi - lo >= 14 and cnt[0] < 4:
                return False
    return True
