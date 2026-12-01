"""Structured attempt at L4/L6: give each arm's *irrelevant* colour the large part.

Inside arm B only colours 0,2,3 exist (colour 1 is the arm colour), so a B-word
with |M_1| = 5 leaves only 5 points to be split between M_2 and M_3 -- the two
colours the arm's internal colouring can actually use.  Symmetrically a C-word
with |M_2| = 5.  Cross pairs (B,C) can then use colour 1 on the B side and 2 on
the C side, which is where the disjointness comes from.

This file samples such words (with the exact coverage law), checks the two
per-arm internal colourings and the 196 cross domains, and hands survivors to
the pair stage.
"""
import itertools
import random
import sys

from model import check_two_arm, template_colours
from pairstage import solve

M = template_colours(15, twisted=True)
N = 15
ADJ = {f: [0] * N for f in (1, 2, 3)}
for a in range(N):
    for b in range(a + 1, N):
        ADJ[M[a][b]][a] |= 1 << b
        ADJ[M[a][b]][b] |= 1 << a

_C = {}


def completions_sizes(zero_mask, sizes):
    """Completions whose part sizes are exactly `sizes` = (|M_1|,|M_2|,|M_3|)."""
    key = (zero_mask, sizes)
    if key in _C:
        return _C[key]
    rest = [v for v in range(N) if not (zero_mask >> v & 1)]
    out = []
    st = [0, 0, 0]

    def bt(i):
        if i == len(rest):
            if tuple(bin(x).count("1") for x in st) == sizes:
                out.append(tuple(st))
            return
        v = rest[i]
        bit = 1 << v
        for f in (1, 2, 3):
            if bin(st[f - 1]).count("1") >= sizes[f - 1]:
                continue
            if not (ADJ[f][v] & st[f - 1]):
                st[f - 1] |= bit
                bt(i + 1)
                st[f - 1] &= ~bit
    bt(0)
    _C[key] = out
    return out


def blocks_with_profile(sizes):
    out = []
    for z in itertools.combinations(range(N), 5):
        zm = sum(1 << v for v in z)
        if completions_sizes(zm, sizes):
            out.append(z)
    return out


def design(rng, blocks, target, tries=3000):
    for _ in range(tries):
        cov = [0] * N
        chosen = []
        ok = True
        for _ in range(14):
            best, score = None, None
            for b in blocks:
                if any(cov[v] >= target[v] for v in b):
                    continue
                s = sum(target[v] - cov[v] for v in b) + rng.random()
                if score is None or s > score:
                    best, score = b, s
            if best is None:
                ok = False
                break
            chosen.append(best)
            for v in best:
                cov[v] += 1
        if ok and cov == list(target):
            return chosen
    return None


def word_of(zero, comp):
    w = [0] * N
    for f, m in ((1, comp[0]), (2, comp[1]), (3, comp[2])):
        mm = m
        while mm:
            v = (mm & -mm).bit_length() - 1
            w[v] = f
            mm &= mm - 1
    return tuple(w)


def attempt(seed, sizesB=(5, 2, 3), sizesC=(2, 5, 3), tries=200):
    rng = random.Random(seed)
    bB = blocks_with_profile(sizesB)
    bC = blocks_with_profile(sizesC)
    pts = list(range(N))
    rng.shuffle(pts)
    tB = [4 if a in pts[:5] else 5 for a in range(N)]
    tC = [4 if a in pts[5:10] else 5 for a in range(N)]
    dB = design(rng, bB, tB)
    dC = design(rng, bC, tC)
    if dB is None or dC is None:
        return None
    for t in range(tries):
        words = {}
        for k, b in enumerate(dB):
            zm = sum(1 << v for v in b)
            words[k] = word_of(zm, rng.choice(completions_sizes(zm, sizesB)))
        for k, b in enumerate(dC):
            zm = sum(1 << v for v in b)
            words[14 + k] = word_of(zm, rng.choice(completions_sizes(zm, sizesC)))
        arms = {1: list(range(14)), 2: list(range(14, 28))}
        # internal colourings first (cheap, no cross module involved)
        ok = True
        for arm, pal in ((1, (0, 2, 3)), (2, (0, 1, 3))):
            sub = {arm: arms[arm]}
            r = solve({1: arms[arm]}, {v: words[v] for v in arms[arm]},
                      ("armT",), timelimit=10)
            if r in (None, "UNKNOWN"):
                ok = False
                break
        if not ok:
            continue
        res = solve(arms, words, ("C2", "armT", "crossT", "C3"), timelimit=15)
        if res not in (None, "UNKNOWN"):
            bad = check_two_arm(M, arms, words, res)
            if not bad:
                return arms, words, res
    return None


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=20)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    for s in range(a.seeds):
        r = attempt(s)
        print(f"seed {s}: {'MODEL' if r else 'no model'}", flush=True)
        if r:
            arms, words, pairs = r
            if a.out:
                with open(a.out, "w") as fh:
                    fh.write("# structured profile construction\n")
                    fh.write("template lean-template-15-twisted=true\n")
                    for c, vs in arms.items():
                        fh.write(f"arm {c} " + " ".join(map(str, vs)) + "\n")
                    for v in sorted(words):
                        fh.write(f"word {v} " + " ".join(map(str, words[v])) + "\n")
                    for (x, y) in sorted(pairs):
                        fh.write(f"pair {x} {y} {pairs[(x, y)]}\n")
                print("WROTE", a.out)
            break
