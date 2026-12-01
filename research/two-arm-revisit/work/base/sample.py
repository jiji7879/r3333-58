"""Random coverage-exact words, then the pair stage as oracle.

For each trial: pick 14 blocks for arm B and 14 for arm C with every point
covered 4 or 5 times and the two "deficient" point sets (the points covered only
4 times) disjoint -- that is exactly C1 -- give every block a random completion
(a valid word), and ask pairstage.solve for the pair colours.  A SAT answer is a
model of the two-arm instance; it is checked by model.check_two_arm.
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

_CACHE = {}


def completions(zero_mask, cap=400):
    if zero_mask in _CACHE:
        return _CACHE[zero_mask]
    rest = [v for v in range(N) if not (zero_mask >> v & 1)]
    out = []
    st = [0, 0, 0]

    def bt(i):
        if len(out) >= cap:
            return
        if i == len(rest):
            out.append((st[0], st[1], st[2]))
            return
        v = rest[i]
        bit = 1 << v
        for f in (1, 2, 3):
            if not (ADJ[f][v] & st[f - 1]):
                st[f - 1] |= bit
                bt(i + 1)
                st[f - 1] &= ~bit
    bt(0)
    _CACHE[zero_mask] = out
    return out


def word_of(zero_mask, comp):
    w = [0] * N
    for v in range(N):
        if zero_mask >> v & 1:
            w[v] = 0
    for f, m in ((1, comp[0]), (2, comp[1]), (3, comp[2])):
        mm = m
        while mm:
            v = (mm & -mm).bit_length() - 1
            w[v] = f
            mm &= mm - 1
    return tuple(w)


def sample_design(rng, target):
    """14 five-sets with vertex degrees exactly `target` (a list of 15 ints)."""
    for _ in range(2000):
        cov = [0] * N
        blocks = []
        ok = True
        for _ in range(14):
            best, score = None, None
            for b in itertools.combinations(range(N), 5):
                if any(cov[v] >= target[v] for v in b):
                    continue
                s = sum((target[v] - cov[v]) for v in b) + rng.random()
                if score is None or s > score:
                    best, score = b, s
            if best is None:
                ok = False
                break
            blocks.append(best)
            for v in best:
                cov[v] += 1
        if ok and cov == list(target):
            return blocks, cov
    return None, None


def main(trials=40, seed=1, family=("C2", "armT", "crossT", "C3"), out=None):
    rng = random.Random(seed)
    hits = 0
    pts = list(range(N))
    for t in range(trials):
        rng.shuffle(pts)
        defB = set(pts[:5])
        defC = set(pts[5:10])
        tB = [4 if a in defB else 5 for a in range(N)]
        tC = [4 if a in defC else 5 for a in range(N)]
        bB, covB = sample_design(rng, tB)
        if bB is None:
            print(t, "design B failed")
            continue
        bC, covC = sample_design(rng, tC)
        if bC is None:
            print(t, "design C failed")
            continue
        words = {}
        for k, b in enumerate(bB):
            zm = sum(1 << v for v in b)
            cs = completions(zm)
            words[k] = word_of(zm, rng.choice(cs))
        for k, b in enumerate(bC):
            zm = sum(1 << v for v in b)
            cs = completions(zm)
            words[14 + k] = word_of(zm, rng.choice(cs))
        arms = {1: list(range(14)), 2: list(range(14, 28))}
        res = solve(arms, words, family, timelimit=10)
        if res not in (None, "UNKNOWN"):
            bad = check_two_arm(M, arms, words, res)
            print(f"trial {t}: pair stage SAT, {len(bad)} check failures")
            if not bad:
                hits += 1
                if out:
                    with open(out, "w") as fh:
                        fh.write("# random design + pair stage\n")
                        fh.write("template lean-template-15-twisted=true\n")
                        for c, vs in arms.items():
                            fh.write(f"arm {c} " + " ".join(map(str, vs)) + "\n")
                        for v in sorted(words):
                            fh.write(f"word {v} " + " ".join(map(str, words[v])) + "\n")
                        for (x, y) in sorted(res):
                            fh.write(f"pair {x} {y} {res[(x, y)]}\n")
                    print("wrote", out)
                return True
        else:
            print(f"trial {t}: {'UNSAT' if res is None else 'UNKNOWN'}", flush=True)
    print("no model found in", trials, "trials")
    return False


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=None)
    ap.add_argument("--families", default="C2,armT,crossT,C3")
    a = ap.parse_args()
    main(a.trials, a.seed, tuple(a.families.split(",")), a.out)
