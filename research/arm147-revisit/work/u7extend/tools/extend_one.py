"""Complete definition-level test: can a verified (14,k) witness be extended by ONE
more short-arm word (same 14 B-words, same k C'-words)?

Reported for every candidate w in the full valid-word domain:
  n0 = valid words (W1 + W2)
  n1 = also column-legal with the k existing C'-words (C1 / E6 caps, per arm)
  n2 = also pair-compatible with all 20 existing words (some colour disjoint)
  n3 = full pair stage on 21 words SAT  (an exact decision per candidate)

usage: extend_one.py <wit.json> <knew>
"""
import sys, os, json, itertools, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from deflib import load, masks, pairstage, ART

TEMPL = 'k15_template_Uminus_aut10_m4.col'


def main():
    witf, knew = sys.argv[1], int(sys.argv[2])
    W = json.load(open(witf))
    words = W['words']
    print(f"witness {witf}: sizes={W['sizes']} nwords={len(words)}")
    sizes = [14, knew]
    Tm = load(ART + TEMPL)
    Wl = json.load(open('wit/words_U.json'))['words']
    print(f"valid words: {len(Wl)}")
    arr = np.array([[masks(w)[f] for f in range(4)] for w in Wl], dtype=np.int32)
    old = np.array([[masks(w)[f] for f in range(4)] for w in words], dtype=np.int32)
    n0 = len(Wl)

    # sanity: the witness itself must pass column caps and the pair stage
    def column_ok_all(wl, sizes):
        offs, acc = [], 0
        for s in sizes:
            offs.append((acc, acc + s))
            acc += s
        for i, (lo, hi) in enumerate(offs):
            g = i + 1
            for a in range(15):
                cnt = {f: 0 for f in range(4)}
                for x in range(lo, min(hi, len(wl))):
                    cnt[wl[x][a]] += 1
                if hi - lo >= 14:
                    if cnt[0] < 4 or cnt[0] > 5:
                        return f"C1 arm{i} a={a} {cnt[0]}"
                for f in range(4):
                    if f != g and cnt[f] > 5:
                        return f"cap arm{i} a={a} f={f} {cnt[f]}"
        return None

    bad = column_ok_all(words, sizes)
    print("witness column caps:", bad or "OK")
    t0 = time.time()
    base = pairstage(words, sizes, Tm)
    print("witness pair stage:", "SAT" if base else "UNSAT", f"({time.time()-t0:.1f}s)")
    if base is None:
        raise SystemExit("witness itself fails the pair stage -- machinery bug")

    # n1: column caps with the extra word  (short arm has knew+1 words)
    keep = np.ones(n0, dtype=bool)
    cnt = [[0] * 4 for _ in range(15)]
    for x in range(14, 14 + knew):
        for a in range(15):
            cnt[a][words[x][a]] += 1
    for a in range(15):
        for f in range(4):
            if f != 2 and cnt[a][f] >= 5:      # short arm root colour is 2
                keep &= (arr[:, f] >> a & 1) == 0
    n1 = int(keep.sum())
    print(f"n1 column-legal: {n1}")

    # n2: pair-compatible with every existing word
    keep2 = keep.copy()
    for f in range(4):
        ov = ((arr[:, f][:, None] & old[:, f][None, :]) != 0).any(axis=1)
        keep2 &= ~ov
    # note: keep2 == words having some f disjoint from ALL existing -- wrong test.
    # correct test: for each existing word, some f is disjoint (f may differ per word)
    keep2 = keep.copy()
    disj = []
    for f in range(4):
        d = (arr[:, f][:, None] & old[:, f][None, :]) == 0    # (n0, n_old)
        disj.append(d)
    ok = np.zeros(n0, dtype=bool)
    okd = np.zeros((n0, len(words)), dtype=bool)
    for f in range(4):
        okd |= disj[f]
    keep2 &= okd.all(axis=1)
    n2 = int(keep2.sum())
    print(f"n2 pair-compatible with all existing: {n2}")

    # n3: exact pair stage per candidate
    idx = np.nonzero(keep2)[0]
    hits, t0 = [], time.time()
    for i in idx:
        cand = Wl[int(i)]
        if pairstage(words + [cand], sizes, Tm) is not None:
            hits.append(int(i))
            print(f"HIT word index {int(i)}: {''.join(map(str, cand))}")
    print(f"n3 pair-stage SAT: {len(hits)}   ({time.time()-t0:.1f}s for {len(idx)} exact solves)")
    json.dump({'witness': witf, 'sizes': sizes, 'n0': n0, 'n1': n1, 'n2': n2,
               'n3': len(hits), 'hit_indices': hits,
               'candidates_tested': [int(i) for i in idx]},
              open(f'out/extend1_{os.path.basename(witf).replace(".json","")}.json', 'w'))


main()
