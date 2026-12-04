"""Full enumeration of triangle-free 15-regular circulants on Z_58.
S must equal -S, |S|=15, so S = {29} + 7 pairs {x,58-x}, x=1..28.
Enumerate the C(28,7)=1184040 candidates with DFS pruning, keep sum-free ones.
"""
import sys, json, itertools, time
import numpy as np

N = 58
MASK = (1 << N) - 1
PAIRS = [(x, N - x) for x in range(1, 29)]  # x=1..28


def rotl(S, s):
    return ((S << s) | (S >> (N - s))) & MASK


def sumfree(S):
    """S is a bitmask, S closed under negation, no 0."""
    T = S
    while T:
        low = T & -T
        s = low.bit_length() - 1
        if rotl(S, s) & S:
            return False
        T ^= low
    return True


def full_sumfree(mask, added):
    """check sum-freeness incrementally for the newly added elements"""
    for s in added:
        if rotl(mask, s) & mask:
            return False
    return True


def enumerate_sumfree(limit=None):
    out = []
    base = 1 << 29
    assert sumfree(base)

    def dfs(i, mask, cnt, chosen):
        if cnt == 7:
            out.append(list(chosen))
            return
        if 7 - cnt > 28 - i:
            return
        # prune: remaining pairs
        for j in range(i, 28):
            x, y = PAIRS[j]
            new = mask | (1 << x) | (1 << y)
            if full_sumfree(new, (x, y)):
                chosen.append(x)
                dfs(j + 1, new, cnt + 1, chosen)
                chosen.pop()
            if limit and len(out) >= limit:
                return
        return

    dfs(0, base, 0, [])
    return out


if __name__ == '__main__':
    t0 = time.time()
    res = enumerate_sumfree(int(sys.argv[1]) if len(sys.argv) > 1 else None)
    t1 = time.time()
    print('sum-free 15-sets containing 29 (closed under negation):', len(res), 'time', round(t1 - t0, 1))
    json.dump(res, open('sumfree_circ.json', 'w'))
