"""Ablation on one separated-words instance: which family makes the pair stage
UNSAT?  Prints domain statistics and the verdict per family subset."""
import itertools
import random

from model import template_colours
from pairstage import pair_domains, solve
from sepbuild import completions, design_from_blocks, masks_of, word_of

M = template_colours(15, twisted=True)
N = 15
ALL = (1 << N) - 1


def build(seed=1, sep3=False):
    rng = random.Random(seed)
    pts = list(range(N))
    rng.shuffle(pts)
    P = masks_of(pts[:5])
    R = masks_of(pts[5:10]) if sep3 else None
    cP = ALL & ~P
    cR = (ALL & ~R) if sep3 else None
    blocksB = [z for z in itertools.combinations(range(N), 5)
               if completions(sum(1 << v for v in z), P, R)]
    blocksC = [z for z in itertools.combinations(range(N), 5)
               if completions(sum(1 << v for v in z), cP, cR)]
    rng.shuffle(pts)
    defB, defC = set(pts[:5]), set(pts[5:10])
    tB = [4 if a in defB else 5 for a in range(N)]
    tC = [4 if a in defC else 5 for a in range(N)]
    bB = design_from_blocks(rng, blocksB, tB)
    bC = design_from_blocks(rng, blocksC, tC)
    words = {}
    for k, b in enumerate(bB):
        zm = sum(1 << v for v in b)
        words[k] = word_of(zm, rng.choice(completions(zm, P, R)))
    for k, b in enumerate(bC):
        zm = sum(1 << v for v in b)
        words[14 + k] = word_of(zm, rng.choice(completions(zm, cP, cR)))
    arms = {1: list(range(14)), 2: list(range(14, 28))}
    return arms, words


if __name__ == "__main__":
    arms, words = build(1)
    dom = pair_domains(M, arms, words)
    same = [d for (x, y), d in dom.items() if arms[1].count(x) + arms[2].count(x) == 1
            and ((x in arms[1]) == (y in arms[1]))]
    cross = [d for (x, y), d in dom.items() if (x in arms[1]) != (y in arms[1])]
    for name, ds in (("same-arm", same), ("cross", cross)):
        hist = {}
        for d in ds:
            hist[len(d)] = hist.get(len(d), 0) + 1
        print(name, "domain sizes:", dict(sorted(hist.items())),
              " empty:", sum(1 for d in ds if not d))
        # how often is colour 0 available?
        print("   colour frequencies:",
              {f: sum(1 for d in ds if f in d) for f in range(4)})
    for fam in (("armT",), ("armT", "C2"), ("armT", "crossT"),
                ("armT", "crossT", "C2"), ("armT", "crossT", "C2", "C3")):
        r = solve(arms, words, fam, timelimit=20)
        print("families", fam, "->", "SAT" if r not in (None, "UNKNOWN")
              else ("UNSAT" if r is None else "UNKNOWN"))
