"""Feasibility of the "cross pairs are all colour 1" construction.

Plan: every word of arm B has its 1-part inside a fixed P subset A, every word
of arm C has its 1-part inside A \\ P.  Then every cross pair admits colour 1,
and if all 196 cross pairs take colour 1 and neither arm's internal colouring
uses colour 1, there is no monochromatic 2+1 cross triangle (a triangle with
two vertices in B would need a colour-1 edge inside B, one with two in C would
need a colour-1 edge inside C).  So the instance reduces to: a coverage-exact
design whose blocks admit completions with the 1-part on the right side, plus
two internal 3-colourings with no monochromatic triangle.

This file answers: for which |P| does the block vocabulary exist, and is a
coverage-exact design available from it?
"""
import itertools
import random
import sys

from model import template_colours

M = template_colours(15, twisted=True)
N = 15
ADJ = {f: [0] * N for f in (1, 2, 3)}
for a in range(N):
    for b in range(a + 1, N):
        ADJ[M[a][b]][a] |= 1 << b
        ADJ[M[a][b]][b] |= 1 << a


def indep(f, mask):
    m = mask
    while m:
        v = (m & -m).bit_length() - 1
        if ADJ[f][v] & m:
            return False
        m &= m - 1
    return True


def completions(zero_mask, one_allowed, cap=10 ** 9):
    """Yield (m1,m2,m3) partitions of the complement, m_f f-independent,
    m1 inside one_allowed."""
    rest = [v for v in range(N) if not (zero_mask >> v & 1)]
    out = []
    state = [0, 0, 0]          # m1, m2, m3
    # place points one by one
    order = sorted(rest, key=lambda v: -(bin(ADJ[1][v]).count("1")
                                         + bin(ADJ[2][v]).count("1")
                                         + bin(ADJ[3][v]).count("1")))
    def bt(i):
        if len(out) >= cap:
            return
        if i == len(order):
            out.append((state[0], state[1], state[2]))
            return
        v = order[i]
        bit = 1 << v
        if (one_allowed >> v & 1) and not (ADJ[1][v] & state[0]):
            state[0] |= bit
            bt(i + 1)
            state[0] &= ~bit
        if not (ADJ[2][v] & state[1]):
            state[1] |= bit
            bt(i + 1)
            state[1] &= ~bit
        if not (ADJ[3][v] & state[2]):
            state[2] |= bit
            bt(i + 1)
            state[2] &= ~bit
    bt(0)
    return out


def has_completion(zero_mask, one_allowed):
    return bool(completions(zero_mask, one_allowed, cap=1))


def design_feasible(blocks, trials=200, seed=0):
    """Greedy/randomized selection of 14 blocks with every point covered 4-5."""
    rng = random.Random(seed)
    for t in range(trials):
        cov = [0] * N
        chosen = []
        ok = True
        pool = list(blocks)
        rng.shuffle(pool)
        for _ in range(14):
            best = None
            bestscore = None
            for b in pool:
                if b in chosen:
                    continue
                if any(cov[v] + 1 > 5 for v in b):
                    continue
                # prefer blocks covering the least covered points
                score = sum(-cov[v] for v in b) + rng.random()
                if bestscore is None or score > bestscore:
                    best, bestscore = b, score
            if best is None:
                ok = False
                break
            chosen.append(best)
            for v in best:
                cov[v] += 1
        if ok and all(4 <= c <= 5 for c in cov):
            return True, chosen, cov
    return False, None, None


if __name__ == "__main__":
    for p in (5, 6, 7, 8, 9):
        P = 0
        for v in range(p):
            P |= 1 << v
        comp = ((1 << N) - 1) & ~P
        nb, nc = 0, 0
        blocksB, blocksC = [], []
        for z in itertools.combinations(range(N), 5):
            zm = sum(1 << v for v in z)
            if has_completion(zm, P):
                nb += 1
                blocksB.append(z)
            if has_completion(zm, comp):
                nc += 1
                blocksC.append(z)
        okB, chB, covB = design_feasible(blocksB)
        okC, chC, covC = design_feasible(blocksC)
        print(f"|P|={p}: blocks with a B-completion {nb}, with a C-completion {nc}; "
              f"design feasible: B {okB}, C {okC}")
        if okB:
            print("     B coverage:", covB)
        if okC:
            print("     C coverage:", covC)
