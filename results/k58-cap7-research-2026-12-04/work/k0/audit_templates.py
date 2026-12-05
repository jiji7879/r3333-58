"""Audit data for the template layer (U15, T15 and their K_16 versions).

Computes, from the definitions in tools/basics.py (RULE/Trade construction):
  * no monochromatic triangle (K_15 and K_16)
  * colour class edge counts and colour-degree profiles
  * deficiency counts k_c = #{v : deg_c(v) = 4}
  * automorphism group order (vertex permutations preserving the colouring; no colour permutation)
  * "monochromatic 4-cycles with differently coloured diagonals", several definitions
  * whether U15 and T15 are isomorphic as coloured graphs (vertex perm x colour perm)
  * which K_15 colourings arise by deleting a vertex of U16 / T16
"""
import itertools, json
N15, N16 = 15, 16
RULE = (0,0,1,1,2,2,2,1,0,2,0,1,0,1,2,0)
TRADE = {21,22,28,31,37,38,44,47,88,91,104,107,140,143,188,191}

def k16(kind):
    M = [[0]*N16 for _ in range(N16)]
    for i, j in itertools.combinations(range(N16), 2):
        c = RULE[i ^ j]
        if kind == 'T' and (16*i + j) in TRADE and c in (1, 2):
            c = 3 - c
        M[i][j] = M[j][i] = c
    return M

def bad_tri(M, n):
    return sum(1 for i, j, k in itertools.combinations(range(n), 3)
               if M[i][j] == M[i][k] == M[j][k])

def degs(M, n):
    return [[sum(1 for w in range(n) if w != v and M[v][w] == c) for c in range(3)] for v in range(n)]

def colour_class_data(M, n):
    out = []
    for c in range(3):
        E = [(i, j) for i, j in itertools.combinations(range(n), 2) if M[i][j] == c]
        out.append(len(E))
    return out

def mono4(M, n):
    """Monochromati 4-cycles with differently coloured diagonals.

    A 4-cycle on a 4-set {a,b,c,d} is the complement of a perfect matching; its two
    diagonals are exactly the two edges of that matching.  (An earlier version of this
    function used the fixed pair (a,c),(b,d) for all three cycles, which is wrong for two
    of them: that was a bug, not a discrepancy with the kit.)
    Returns (count_any_diagonal_colours, count_diagonals_also_off_cycle_colour, count_all_mono4).
    """
    tot = 0; tot_off = 0; allmono = 0
    for a, b, c, d in itertools.combinations(range(n), 4):
        edges = [(a,b),(a,c),(a,d),(b,c),(b,d),(c,d)]
        for mat in ([(a,b),(c,d)], [(a,c),(b,d)], [(a,d),(b,c)]):
            cyc = [e for e in edges if e not in mat]
            assert len(cyc) == 4
            cols = [M[x][y] for x, y in cyc]
            if len(set(cols)) == 1:
                allmono += 1
                diag = [M[x][y] for x, y in mat]
                if diag[0] != diag[1]:
                    tot += 1
                    if diag[0] != cols[0] and diag[1] != cols[0]:
                        tot_off += 1
    return tot, tot_off, allmono

def aut_order(M, n):
    """order of the colour-preserving automorphism group (vertex perms only)."""
    d = degs(M, n)
    cand = [[w for w in range(n) if d[w] == d[v]] for v in range(n)]
    order = sorted(range(n), key=lambda v: len(cand[v]))
    perm = {}; used = set(); total = 0
    def bt(i):
        nonlocal total
        if i == n:
            total += 1
            return
        v = order[i]
        for w in cand[v]:
            if w in used:
                continue
            if all(M[v][u] == M[w][perm[u]] for u in order[:i]):
                perm[v] = w; used.add(w)
                bt(i + 1)
                used.discard(w); del perm[v]
    bt(0)
    return total

def iso_colourings(M1, M2, n):
    """is there a vertex permutation and colour permutation carrying M1 to M2?"""
    d1 = degs(M1, n); d2 = degs(M2, n)
    for cp in itertools.permutations(range(3)):
        dc = [[d1[v][cp[c]] for c in range(3)] for v in range(n)]
        if sorted(map(tuple, dc)) != sorted(map(tuple, d2)):
            continue
        cand = [[w for w in range(n) if d2[w] == dc[v]] for v in range(n)]
        order = sorted(range(n), key=lambda v: len(cand[v]))
        perm = {}; used = set()
        def bt(i):
            if i == n:
                return True
            v = order[i]
            for w in cand[v]:
                if w in used:
                    continue
                if all(cp[M1[v][u]] == M2[w][perm[u]] for u in order[:i]):
                    perm[v] = w; used.add(w)
                    if bt(i + 1):
                        return True
                    used.discard(w); del perm[v]
            return False
        if bt(0):
            return True
    return False


def common_nbhd_sizes(M, n):
    """For every (pair {y,z}, colour c with M(y,z) != c): the size of N_c(y) cap N_c(z),
    and whether that set is 2-coloured (it must be, with the colours != c).
    Returns (size histogram, max size, number of sets that use two colours)."""
    from collections import Counter
    hist = Counter(); mx = 0; two = 0; tot = 0
    for y, z in itertools.combinations(range(n), 2):
        cp = M[y][z]
        for c in range(3):
            if c == cp:
                continue
            W = [u for u in range(n) if u != y and u != z and M[y][u] == c and M[z][u] == c]
            hist[len(W)] += 1
            mx = max(mx, len(W))
            cols = {M[u1][u2] for u1, u2 in itertools.combinations(W, 2)}
            if len(cols) > 1:
                two += 1
            tot += 1
    return dict(sorted(hist.items())), mx, two, tot
