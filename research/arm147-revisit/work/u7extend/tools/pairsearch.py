"""Word-space search at (14,k)+XT.

The 14-arm's per-position coverage depends only on the 14-arm's own words, so we
fix those (taken from a verified (14,k0) witness, which satisfies the 4..5 profile)
and search only the short arm's words.  For each candidate short-arm word tuple the
pair stage is solved from scratch (the same from-scratch CNF as check.py).  A SAT
answer is a full model of the instance, verified afterwards by check.py.
"""
import sys, json, itertools, random, time
from pysat.solvers import Glucose3

ART = "/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/artifacts/"


def load(p):
    t = open(p).read().split()
    n, k = int(t[0]), int(t[1])
    v = list(map(int, t[2:2 + n * n]))
    return [v[i * n:(i + 1) * n] for i in range(n)]


def build_words(Tm):
    """all valid words (the enumeration validated by word counts 254628 / 254088)."""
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
            if need < 0 or need > 15:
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
    return words


def pairstage(words, sizes, Tm):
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

    D = {}
    for x, y in itertools.combinations(range(N), 2):
        al = set(range(4))
        if arm(x) == arm(y):
            al.discard(arm(x) + 1)
        fs = [f for f in al if all(not (words[x][a] == f and words[y][a] == f)
                                   for a in range(15))]
        if not fs:
            return None
        D[x, y] = fs
    var = {}
    for p, fs in D.items():
        for f in fs:
            var[p[0], p[1], f] = len(var) + 1
    cls = [[var[p[0], p[1], f] for f in fs] for p, fs in D.items()]
    for x, y, z in itertools.combinations(range(N), 3):
        for f in range(4):
            ks = [(x, y, f), (x, z, f), (y, z, f)]
            if all(t in var for t in ks):
                cls.append([-var[t] for t in ks])
    with Glucose3(bootstrap_with=cls) as s:
        if not s.solve():
            return None
        m = set(l for l in s.get_model() if l > 0)
    return {p: [f for f in fs if var[p[0], p[1], f] in m] for p, fs in D.items()}


def main():
    templ, kS, wf, budget = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
    sizes = [14, kS]
    Tm = load(ART + templ)
    W = json.load(open(wf))['words']
    Bwords = W[:14]
    Cwords0 = W[14:]
    t0 = time.time()
    WORDS = build_words(Tm)
    print(f"valid words: {len(WORDS)}   build {time.time()-t0:.1f}s")
    rng = random.Random(12345)
    # acceptable short-arm words: at most 5 of the k in each colour at every position
    best = None
    tries = 0
    hits = 0
    while time.time() - t0 < budget:
        k = kS
        C = [rng.choice(WORDS) for _ in range(k - len(Cwords0))] + list(Cwords0) if False else None
        # build a random short-arm word list that passes E5/E6-style counts
        C = []
        ok = True
        for j in range(k):
            for attempt in range(60):
                w = rng.choice(WORDS)
                good = True
                for a in range(15):
                    for f in range(4):
                        if f == 2:
                            continue
                        if sum(1 for u in C if u[a] == f) + (1 if w[a] == f else 0) > 5:
                            good = False
                            break
                    if not good:
                        break
                if good:
                    C.append(w)
                    break
            else:
                ok = False
                break
        if not ok:
            continue
        tries += 1
        res = pairstage(Bwords + C, sizes, Tm)
        if res is not None:
            hits += 1
            print(f"HIT after {tries} tries ({time.time()-t0:.1f}s)")
            json.dump({'template': templ, 'sizes': sizes, 'words': Bwords + C,
                       'paircols': [[p[0], p[1], fs[0]] for p, fs in res.items() if fs]},
                      open(f"wit/search_{templ.split('_')[2]}_{kS}.json", "w"))
            return
    print(f"no hit in {tries} tries / {time.time()-t0:.1f}s")


if __name__ == '__main__':
    main()
