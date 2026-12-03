"""verify_six.py -- self-contained re-verification of the six fixed-exterior exclusions
in K58_14b_global_red_certificate.zip (placement 38d/120:14b/111).

No archive code is imported.  Inputs (relative to the certificate directory):
  support_certificates.json.gz  graph.json  comparison.json  placement_inputs.json.gz

Prints one PASS/FAIL line per claim and exits non-zero on any FAIL.

Claims checked
  A. structural: each row graph is 15-regular, symmetric, triangle-free, root 0 has
     red neighbourhood {1..15}, N(1),N(2),N(3) are the placement's prescribed
     supports A,B,C, and every mark's support splits 4+5+5 over the three cells.
  B. bank: the complete enumeration of red-independent 14-sets S in O with
     |S & cell| <= 5 and the two codegree filters reproduces the recorded bank_size.
  C. weak bank: dropping both codegree filters (the only ones that are not theorems)
     gives a larger bank; the (x,Q) property still holds there.
  D. counting: needed = 15 - |N(x) & O| - #{h in 1,2,3 : x in N(h)} equals the number
     of free marks red-adjacent to x; fixed_misses are the prescribed marks with
     N(h) & Q empty; |Q| + needed + |fixed_misses| >= 17.
  E. conclusion: Q u fixed_misses u {free marks adjacent to x} is red-independent.
     The archive's supports.py checks only the count (D), never (E).
  F. sharpness: the much weaker statement "some red-independent set, of any size
     <= 14, containing x and a q in Q, with <=5 per cell" is FALSE at size 13:
     for every q in Q non-adjacent to x there is such a 13-set.  So the exclusion
     is exact at the boundary and needs the marks' red degree to be exactly 15.
  G. certificate maximum: val(E) = max over x,Q of |Q| + needed(x) + misses(Q) >= 17
     for the six exteriors; val(E) = 16 for the two surviving clean graphs.
"""
import gzip
import json
import sys
from itertools import combinations

O = list(range(16, 58))
CELLS = [list(range(i, i + 14)) for i in (16, 30, 44)]
MARKS = list(range(1, 16))
FAILS = []


def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ') + name + (('  ' + extra) if extra else ''), flush=True)
    if not cond:
        FAILS.append(name)


def cell_sets(g, cell, cap=5):
    out = []
    cell = sorted(cell)

    def rec(i, cur):
        out.append(tuple(cur))
        if len(cur) == cap:
            return
        for j in range(i, len(cell)):
            v = cell[j]
            if all(u not in g[v] for u in cur):
                cur.append(v)
                rec(j + 1, cur)
                cur.pop()

    rec(0, [])
    return out


def enumerate_bank(g, codegree):
    """All red-independent 14-sets in O with <=5 per cell, plus optional codegree filters."""
    lists = [cell_sets(g, c) for c in CELLS]
    out = []

    def cross(A, B):
        return all(v not in g[u] for u in A for v in B)

    for A in lists[0]:
        for B in lists[1]:
            if len(A) + len(B) > 14 or not cross(A, B):
                continue
            need = 14 - len(A) - len(B)
            if not 0 <= need <= 5:
                continue
            for C in lists[2]:
                if len(C) != need or not cross(A, C) or not cross(B, C):
                    continue
                S = frozenset(A) | frozenset(B) | frozenset(C)
                if codegree:
                    if any(len(S & g[h]) > 11 for h in (1, 2, 3)):
                        continue
                    if any(len(S & g[x]) > 12 for x in O):
                        continue
                out.append(S)
    return out


def alpha(g, verts):
    verts = sorted(verts)
    idx = {v: i for i, v in enumerate(verts)}
    adj = [0] * len(verts)
    for v in verts:
        for u in g[v]:
            if u in idx:
                adj[idx[v]] |= 1 << idx[u]
    memo = {}

    def solve(s):
        if not s:
            return 0
        if s in memo:
            return memo[s]
        t, best, bd = s, -1, -1
        while t:
            b = t & -t
            v = b.bit_length() - 1
            d = (s & adj[v]).bit_count()
            if d > bd:
                bd, best = d, v
            t -= b
        rest = s ^ (1 << best)
        val = max(solve(rest), 1 + solve(rest & ~adj[best]))
        memo[s] = val
        return val

    return solve((1 << len(verts)) - 1)


def max_with_fixed(g, forced, cap=5, witness=False):
    """Largest red-independent S with forced subset S and <=cap per cell."""
    forced = set(forced)
    counts = [0, 0, 0]
    of = {}
    for i, c in enumerate(CELLS):
        for v in c:
            of[v] = i
    for v in forced:
        counts[of[v]] += 1
    pool = [v for v in O if v not in forced and all(v not in g[u] for u in forced)]
    best = [len(forced), list(forced)]

    def rec(i, cur):
        if len(cur) + sum(cap - counts[c] for c in range(3)) <= best[0]:
            return
        if i == len(pool):
            if len(cur) > best[0]:
                best[0] = len(cur)
                best[1] = list(forced) + list(cur)
            return
        v = pool[i]
        c = of[v]
        rec(i + 1, cur)
        if counts[c] < cap:
            counts[c] += 1
            cur.append(v)
            rec(i + 1, cur)
            cur.pop()
            counts[c] -= 1

    rec(0, [])
    return (best[0], sorted(best[1])) if witness else best[0]


def main(d='.'):
    rows = json.loads(gzip.decompress(open(f'{d}/support_certificates.json.gz', 'rb').read()))
    pi = json.loads(gzip.decompress(open(f'{d}/placement_inputs.json.gz', 'rb').read()))
    prow = pi['rows']['38d/120:14b/111']
    A, B, C = set(pi['A']), set(prow['B']), set(prow['C'])
    check('six saved exteriors present', len(rows) == 6, str([r['source'] for r in rows]))
    outs = []
    for r in rows:
        src = r['source']
        g = list(map(set, r['graph']))
        Q, x = set(r['Q']), r['x']
        check(f'[{src}] 15-regular on 58 labels', all(len(g[v]) == 15 for v in range(58)))
        check(f'[{src}] triangle-free', all(not (g[a] & g[b]) for a in range(58) for b in g[a]))
        check(f'[{src}] root neighbourhood is 1..15', g[0] == set(MARKS))
        check(f'[{src}] prescribed supports are A,B,C', g[1] == A and g[2] == B and g[3] == C)
        check(f'[{src}] all 15 supports split 4,5,5',
              all(sorted(len(g[h] & set(c)) for c in CELLS) == [4, 5, 5] for h in MARKS))
        W = enumerate_bank(g, codegree=False)
        F = enumerate_bank(g, codegree=True)
        check(f'[{src}] archive bank_size reproduced (codegree filters)', len(F) == r['bank_size'],
              f'{len(F)} == {r["bank_size"]}')
        check(f'[{src}] weak bank is a superset', len(W) >= len(F) and set(F) <= set(W),
              f'{len(W)} >= {len(F)}')
        check(f'[{src}] (x,Q) property holds in the archive bank', not any(x in S and (S & Q) for S in F))
        check(f'[{src}] (x,Q) property holds WITHOUT the codegree filters',
              not any(x in S and (S & Q) for S in W))
        check(f'[{src}] Q is red-independent and inside O',
              Q <= set(O) and all(v not in g[u] for u, v in combinations(sorted(Q), 2)))
        needed = 15 - len(g[x] & set(O)) - sum(x in g[h] for h in (1, 2, 3))
        free_adj = [h for h in range(4, 16) if x in g[h]]
        check(f'[{src}] needed count = free marks adjacent to x', needed == len(free_adj),
              f'{needed} == {len(free_adj)}')
        fm = [h for h in (1, 2, 3) if not (g[h] & Q)]
        check(f'[{src}] fixed_misses recorded correctly', fm == r['fixed_misses'], str(fm))
        total = len(Q) + needed + len(fm)
        check(f'[{src}] total >= 17', total >= 17, f'{len(Q)}+{needed}+{len(fm)} = {total}')
        U = Q | set(fm) | set(free_adj)
        ind = all(v not in g[u] for u, v in combinations(sorted(U), 2))
        check(f'[{src}] the claimed 17-set is red-independent (not checked by the archive)', ind,
              f'|U| = {len(U)}')
        # sharpness witnesses at size 13
        wit = []
        for q in sorted(Q):
            if q in g[x]:
                continue
            m, S = max_with_fixed(g, {x, q}, witness=True)
            wit.append((q, m, S))
        check(f'[{src}] sharpness: max size with x,q in S and caps is exactly 13 for all such q',
              all(m == 13 for _, m, _ in wit), str([(q, m) for q, m, _ in wit]))
        agex = alpha(g, range(58))
        check(f'[{src}] alpha(red) >= 17 on this completion', agex >= 17, f'alpha={agex}')
        outs.append(dict(source=src, bank_full=len(F), bank_weak=len(W), Q=sorted(Q), x=x,
                         needed=needed, fixed_misses=fm, total=total, alpha=agex,
                         sharpness=[(q, m) for q, m, _ in wit]))
    # G: certificate maximum for the two surviving clean graphs
    for nm, want in (('graph.json', 16), ('comparison.json', 16)):
        g = list(map(set, json.loads(open(f'{d}/{nm}').read())))
        W = enumerate_bank(g, codegree=False)
        best = -1
        for x in O:
            Bad = set()
            for S in W:
                if x in S:
                    Bad |= S
            need = 15 - len(g[x] & set(O)) - sum(x in g[h] for h in (1, 2, 3))
            for T in range(8):
                dom = set(O) - Bad
                t = 0
                for i in range(3):
                    if T >> i & 1:
                        dom -= g[1 + i]
                        t += 1
                best = max(best, alpha(g, dom) + t + need)
        check(f'[{nm}] alpha = 16 (archive invariant)', alpha(g, range(58)) == 16)
        check(f'[{nm}] (x,Q) certificate maximum is 16, one short of 17', best == 16, f'val={best}')
    json.dump(outs, open(f'{d}/six_exclusion_certificate.json', 'w'), indent=1)
    print()
    print(('ALL CHECKS PASS' if not FAILS else f'{len(FAILS)} FAILURES: {FAILS}'))
    return 0 if not FAILS else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else '.'))
