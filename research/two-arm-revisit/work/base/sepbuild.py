"""Build two-arm words with separated 1-parts (so every cross pair admits
colour 1), then let the pair stage decide the colouring.

  arm B words: M_1 inside P         arm C words: M_1 inside A \\ P
  (optionally also  M_3 inside R for B and inside A \\ R for C, disjoint P, R)

Then check the pair stage with pairstage.solve, which includes the arm modules,
the 2+1 cross-arm modules, the C2 caps and the six-set clauses.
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


def completions(zero_mask, one_allowed=None, three_allowed=None):
    key = (zero_mask, one_allowed, three_allowed)
    if key in _CACHE:
        return _CACHE[key]
    rest = [v for v in range(N) if not (zero_mask >> v & 1)]
    out = []
    st = [0, 0, 0]

    def bt(i):
        if i == len(rest):
            out.append(tuple(st))
            return
        v = rest[i]
        bit = 1 << v
        if (one_allowed is None or one_allowed >> v & 1) and not (ADJ[1][v] & st[0]):
            st[0] |= bit
            bt(i + 1)
            st[0] &= ~bit
        if not (ADJ[2][v] & st[1]):
            st[1] |= bit
            bt(i + 1)
            st[1] &= ~bit
        if (three_allowed is None or three_allowed >> v & 1) and not (ADJ[3][v] & st[2]):
            st[2] |= bit
            bt(i + 1)
            st[2] &= ~bit
    bt(0)
    _CACHE[key] = out
    return out


def word_of(zero_mask, comp):
    w = [0] * N
    for f, m in ((1, comp[0]), (2, comp[1]), (3, comp[2])):
        mm = m
        while mm:
            v = (mm & -mm).bit_length() - 1
            w[v] = f
            mm &= mm - 1
    return tuple(w)


def masks_of(xs):
    m = 0
    for v in xs:
        m |= 1 << v
    return m


def design_from_blocks(rng, allowed, target, tries=3000):
    for _ in range(tries):
        cov = [0] * N
        blocks = []
        ok = True
        for _ in range(14):
            best, score = None, None
            for b in allowed:
                if any(cov[v] >= target[v] for v in b):
                    continue
                s = sum(target[v] - cov[v] for v in b) + rng.random()
                if score is None or s > score:
                    best, score = b, s
            if best is None:
                ok = False
                break
            blocks.append(best)
            for v in best:
                cov[v] += 1
        if ok and cov == list(target):
            return blocks
    return None


def attempt(seed=1, sep3=False, verbose=True):
    rng = random.Random(seed)
    pts = list(range(N))
    rng.shuffle(pts)
    P = masks_of(pts[:5])
    R = masks_of(pts[5:10]) if sep3 else None
    ALL = (1 << N) - 1
    cP = ALL & ~P
    cR = (ALL & ~R) if sep3 else None
    # block vocabularies
    blocksB, blocksC = [], []
    for z in itertools.combinations(range(N), 5):
        zm = sum(1 << v for v in z)
        if completions(zm, P, R):
            blocksB.append(z)
        if completions(zm, cP, cR):
            blocksC.append(z)
    if verbose:
        print(f"blocks: B {len(blocksB)}, C {len(blocksC)}")
    rng.shuffle(pts)
    defB, defC = set(pts[:5]), set(pts[5:10])
    tB = [4 if a in defB else 5 for a in range(N)]
    tC = [4 if a in defC else 5 for a in range(N)]
    bB = design_from_blocks(rng, blocksB, tB)
    bC = design_from_blocks(rng, blocksC, tC)
    if verbose:
        print("design B:", "ok" if bB else "FAIL", " design C:", "ok" if bC else "FAIL")
    if bB is None or bC is None:
        return None
    for attempt_i in range(60):
        words = {}
        for k, b in enumerate(bB):
            zm = sum(1 << v for v in b)
            words[k] = word_of(zm, rng.choice(completions(zm, P, R)))
        for k, b in enumerate(bC):
            zm = sum(1 << v for v in b)
            words[14 + k] = word_of(zm, rng.choice(completions(zm, cP, cR)))
        arms = {1: list(range(14)), 2: list(range(14, 28))}
        res = solve(arms, words, ("C2", "armT", "crossT", "C3"), timelimit=10)
        if verbose:
            print(f"  attempt {attempt_i}: "
                  f"{'SAT' if res not in (None, 'UNKNOWN') else ('UNSAT' if res is None else 'UNKNOWN')}",
                  flush=True)
        if res not in (None, "UNKNOWN"):
            bad = check_two_arm(M, arms, words, res)
            if not bad:
                return arms, words, res
            print("   check failures:", len(bad), bad[:3])
    return None


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--sep3", action="store_true")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    r = attempt(a.seed, a.sep3)
    if r is None:
        print("no model")
        sys.exit(1)
    arms, words, pairs = r
    if a.out:
        with open(a.out, "w") as fh:
            fh.write("# separated-1-part construction\n")
            fh.write("template lean-template-15-twisted=true\n")
            for c, vs in arms.items():
                fh.write(f"arm {c} " + " ".join(map(str, vs)) + "\n")
            for v in sorted(words):
                fh.write(f"word {v} " + " ".join(map(str, words[v])) + "\n")
            for (x, y) in sorted(pairs):
                fh.write(f"pair {x} {y} {pairs[(x, y)]}\n")
        print("wrote", a.out)
