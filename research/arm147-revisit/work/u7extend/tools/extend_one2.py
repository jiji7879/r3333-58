"""Complete definition-level test: can a verified (14,k) witness be extended by ONE
more short-arm word (same 14 B-words, same k C'-words)?

  n0 = valid words (W1 + W2, from the template, 254088 on U)
  n1 = also column-legal for a (k+1)-word short arm (C1 caps; E6: f != armcol <= 5)
  n2 = also pair-compatible with every one of the 20 existing words
  n3 = pair rule + no monochromatic triple (T, XT) on the resulting 21 words : SAT
  n4 = also E5-consistent (intra-arm 4/5 split on pair colours)              : SAT

Every test is exact; a SAT at n4 is a model of the *definition*.  The exact CNF is
checked afterwards by pinning the words.

usage: extend_one.py <wit.json> <knew> [tag]
"""
import sys, os, json, itertools, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from deflib import load, masks, pairstage, ART
from pysat.solvers import Glucose3
from pysat.card import CardEnc, EncType

TEMPL = 'k15_template_Uminus_aut10_m4.col'


def e5_ok(words, sizes, Tm, extra_e5=True):
    """pair rule + T + XT + (optionally) E5, from scratch, with a fresh variable pool."""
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
    nv = len(var)
    for x, y, z in itertools.combinations(range(N), 3):
        for f in range(4):
            ks = [(x, y, f), (x, z, f), (y, z, f)]
            if all(t in var for t in ks):
                cls.append([-var[t] for t in ks])
    if extra_e5:
        for i, (lo, hi) in enumerate(offs):
            g = i + 1
            for x in range(lo, hi):
                for f in range(4):
                    if f == g:
                        continue
                    lits = [var[x, y, f] for y in range(lo, hi)
                            if y != x and (x, y, f) in var]
                    if len(lits) > 5:
                        cc = CardEnc.atmost(lits, bound=5, top_id=nv,
                                            encoding=EncType.seqcounter)
                        cls.extend(cc.clauses)
                        nv = cc.nv
    with Glucose3(bootstrap_with=cls) as s:
        if not s.solve():
            return None
        return [l for l in s.get_model() if l > 0][:nv]


def main():
    witf, knew = sys.argv[1], int(sys.argv[2])
    tag = sys.argv[3] if len(sys.argv) > 3 else os.path.basename(witf).replace('.json', '')
    W = json.load(open(witf))
    words = W['words']
    sizes = [14, knew + 1]                      # the EXTENDED sizes
    print(f"witness {witf}: base sizes={W['sizes']} nwords={len(words)} -> test sizes {sizes}")
    Tm = load(ART + TEMPL)
    Wl = json.load(open('wit/words_U.json'))['words']
    arr = np.array([[masks(w)[f] for f in range(4)] for w in Wl], dtype=np.int32)
    old = np.array([[masks(w)[f] for f in range(4)] for w in words], dtype=np.int32)
    n0 = len(Wl)
    t0 = time.time()
    if pairstage(words, W['sizes'], Tm) is None:
        raise SystemExit("witness itself fails the pair stage -- machinery bug")
    print(f"witness pair stage SAT; words enumerated: {n0} ({time.time()-t0:.1f}s)")

    keep = np.ones(n0, dtype=bool)
    cnt = [[0] * 4 for _ in range(15)]
    for x in range(14, 14 + knew):
        for a in range(15):
            cnt[a][words[x][a]] += 1
    for a in range(15):
        for f in range(4):
            if f != 2 and cnt[a][f] >= 5:
                keep &= ((arr[:, f] >> a) & 1) == 0
    n1 = int(keep.sum())
    okd = np.zeros((n0, len(words)), dtype=bool)
    for f in range(4):
        okd |= (arr[:, f][:, None] & old[:, f][None, :]) == 0
    keep &= okd.all(axis=1)
    n2 = int(keep.sum())
    print(f"n1 column-legal {n1}   n2 pair-compatible-with-all {n2}")

    idx = np.nonzero(keep)[0]
    n3 = []
    for i in idx:
        if pairstage(words + [Wl[int(i)]], sizes, Tm) is not None:
            n3.append(int(i))
    print(f"n3 pair rule + T + XT: {len(n3)}   ({time.time()-t0:.1f}s)")
    n4 = []
    for i in n3:
        if e5_ok(words + [Wl[int(i)]], sizes, Tm, True) is not None:
            n4.append(i)
    print(f"n4 also E5: {len(n4)}")
    for i in n4[:20]:
        print(f"   candidate {i}: {''.join(map(str, Wl[i]))}")
    json.dump({'witness': witf, 'base_sizes': W['sizes'], 'sizes': sizes,
               'n0': n0, 'n1': n1, 'n2': n2, 'n3': len(n3), 'n4': len(n4),
               'hit_indices': n4, 'n3_indices': n3,
               'secs': round(time.time() - t0, 1)},
              open(f'out/extend1_{tag}.json', 'w'))


main()
