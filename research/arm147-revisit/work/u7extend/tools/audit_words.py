"""Direct definition-level audit of a candidate word list + a colouring: which of
W1/W2/C1/E6/PAIR/T/XT/E5 hold?  Reports the first violations with coordinates.

usage: audit_words.py <words.json> [--solve-e5]
"""
import sys, os, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deflib import load, masks, pairstage, ART

import sys as _s
TEMPL = 'k15_template_' + (_s.argv[2] if len(_s.argv) > 2 else 'Uminus_aut10_m4') + '.col'


def main():
    W = json.load(open(sys.argv[1]))
    words, sizes = W['words'], W['sizes']
    N = sum(sizes)
    Tm = load(ART + TEMPL)
    offs, acc = [], 0
    for s in sizes:
        offs.append((acc, acc + s))
        acc += s
    arm = [0] * N
    for i, (lo, hi) in enumerate(offs):
        for x in range(lo, hi):
            arm[x] = i
    fails = []

    for x in range(N):
        w = words[x]
        if sum(1 for f in w if f == 0) != 5:
            fails.append(f"W1 x={x} zeros={sum(1 for f in w if f == 0)}")
        for f in (1, 2, 3):
            M = [a for a in range(15) if w[a] == f]
            for a, b in itertools.combinations(M, 2):
                if Tm[a][b] == f - 1:
                    fails.append(f"W2 x={x} f={f} edge {a}{b}")
    for i, (lo, hi) in enumerate(offs):
        g = i + 1
        for a in range(15):
            cnt = {f: 0 for f in range(4)}
            for x in range(lo, hi):
                cnt[words[x][a]] += 1
            if hi - lo >= 14:
                if cnt[0] < 4 or cnt[0] > 5:
                    fails.append(f"C1 arm{i} a={a} zeros={cnt[0]}")
            for f in range(4):
                if f != g and cnt[f] > 5:
                    fails.append(f"E6 arm{i} a={a} f={f} cnt={cnt[f]}")
    col = pairstage(words, sizes, Tm, want_colouring=True)
    if col is None:
        fails.append("PAIR STAGE UNSAT (pair rule + T + XT)")
    else:
        # T/XT are in the pair stage; E5 is not
        for i, (lo, hi) in enumerate(offs):
            g = i + 1
            for x in range(lo, hi):
                for f in range(4):
                    if f == g:
                        continue
                    c = sum(1 for y in range(lo, hi)
                            if y != x and col.get((min(x, y), max(x, y))) == f)
                    if c > 5:
                        fails.append(f"E5 arm{i} x={x} f={f} count={c}")
    print(f"words={N} sizes={sizes}")
    counts = {}
    for m in fails:
        key = m.split()[0]
        counts[key] = counts.get(key, 0) + 1
    print("violations by family:", counts or "none")
    for m in fails[:12]:
        print("  ", m)


main()
