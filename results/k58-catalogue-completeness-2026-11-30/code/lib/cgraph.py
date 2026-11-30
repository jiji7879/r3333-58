"""Exact coloured-graph isomorphism and class collection.

A coloured graph is three adjacency bitmasks (colours 0,1,2) on n vertices -- for
our use a good 3-colouring of K_n, i.e. a partition of the pairs of an n-set into
three triangle-free classes.

`iso` is a complete isomorphism test: partition refinement done jointly on the two
graphs (so cells correspond), then an individualisation search with no
heuristic cut-off.  `classes` quotients a list of coloured graphs by the full
S_n x S_3 action.  The invariant `key` is used only to bucket, never to decide
equality, and it is sound: isomorphic coloured graphs get equal keys.
"""

from itertools import permutations

COLOUR_PERMS = list(permutations((0, 1, 2)))


def _bits(mask):
    while mask:
        u = (mask & -mask).bit_length() - 1
        mask &= mask - 1
        yield u


class CG:
    """3-coloured complete graph on n vertices; adj[c][v] is a bitmask."""

    __slots__ = ('n', 'adj', '_key')

    def __init__(self, n, adj):
        self.n = n
        self.adj = adj
        self._key = None

    # ---------- constructors ----------
    @staticmethod
    def from_string(s):
        """Parse '0','1','2' over pairs (i,j), i<j in lexicographic order."""
        n = 1
        while n * (n - 1) // 2 < len(s):
            n += 1
        assert n * (n - 1) // 2 == len(s), (n, len(s))
        adj = [[0] * n, [0] * n, [0] * n]
        k = 0
        for j in range(1, n):
            for i in range(j):
                c = ord(s[k]) - 48
                assert 0 <= c <= 2, s[k]
                k += 1
                adj[c][i] |= 1 << j
                adj[c][j] |= 1 << i
        return CG(n, adj)

    @staticmethod
    def from_matrix(m):
        n = len(m)
        adj = [[0] * n, [0] * n, [0] * n]
        for i in range(n):
            for j in range(i + 1, n):
                c = m[i][j]
                adj[c][i] |= 1 << j
                adj[c][j] |= 1 << i
        return CG(n, adj)

    def string(self):
        return ''.join(str(self.colour(i, j))
                       for j in range(1, self.n) for i in range(j))

    def colour(self, i, j):
        b = 1 << j
        for c in range(3):
            if self.adj[c][i] & b:
                return c
        raise AssertionError(('no colour', i, j))

    # ---------- basic checks ----------
    def degtriples(self):
        d = [[bin(a).count('1') for a in cl] for cl in self.adj]
        return [tuple(d[c][v] for c in range(3)) for v in range(self.n)]

    def good(self, maxdeg=5, mindeg=0):
        """Every colour class triangle-free; every colour degree in [mindeg,maxdeg]."""
        n = self.n
        d = self.degtriples()
        for t in d:
            for x in t:
                if x > maxdeg or x < mindeg:
                    return False
        for c in range(3):
            for v in range(n):
                nb = self.adj[c][v]
                for u in _bits(nb):
                    if self.adj[c][u] & nb:
                        return False
        return True

    def permuted_colours(self, pi):
        """Relabel colour c as pi[c] (pi a permutation of (0,1,2))."""
        out = [None, None, None]
        for c in range(3):
            out[pi[c]] = list(self.adj[c])
        return CG(self.n, out)

    def relabelled(self, sigma):
        """Vertex permutation: v -> sigma[v]."""
        n = self.n
        out = [[0] * n, [0] * n, [0] * n]
        for c in range(3):
            for v in range(n):
                m = 0
                for u in _bits(self.adj[c][v]):
                    m |= 1 << sigma[u]
                out[c][sigma[v]] = m
        return CG(n, out)

    # ---------- sound invariant ----------
    def key(self):
        if self._key is None:
            best = None
            for pi in COLOUR_PERMS:
                g = self if pi == (0, 1, 2) else self.permuted_colours(pi)
                sig = _signature_of_stable_partition(g)
                if best is None or sig < best:
                    best = sig
            self._key = best
        return self._key


# ---------------- partition refinement ----------------

def _refine(adj, cells):
    """Refine once. Returns (cells, sigs) with cell i having signature sigs[i]."""
    n = len(adj[0])
    cellof = [0] * n
    for idx, cell in enumerate(cells):
        for v in cell:
            cellof[v] = idx
    sig = []
    for v in range(n):
        s = [cellof[v]]
        for c in range(3):
            cnt = {}
            for u in _bits(adj[c][v]):
                cnt[cellof[u]] = cnt.get(cellof[u], 0) + 1
            s.append(tuple(sorted(cnt.items())))
        sig.append(tuple(s))
    order = sorted(set(sig))
    idx = {s: i for i, s in enumerate(order)}
    new = [[] for _ in order]
    for v in range(n):
        new[idx[sig[v]]].append(v)
    return [frozenset(c) for c in new], order


def _initial(adj):
    n = len(adj[0])
    d = [[bin(adj[c][v]).count('1') for v in range(n)] for c in range(3)]
    bucket = {}
    for v in range(n):
        bucket.setdefault((d[0][v], d[1][v], d[2][v]), []).append(v)
    keys = sorted(bucket)
    return [frozenset(bucket[k]) for k in keys], keys


def _signature_of_stable_partition(g):
    cells, sigs = _initial(g.adj)
    while True:
        cells2, sigs2 = _refine(g.adj, cells)
        if len(cells2) == len(cells):
            break
        cells, sigs = cells2, sigs2
    n = g.n
    cellof = [0] * n
    for i, cell in enumerate(cells):
        for v in cell:
            cellof[v] = i
    prof = sorted((cellof[v], tuple(tuple(sorted(cellof[u] for u in _bits(g.adj[c][v])))
                                    for c in range(3)))
                  for v in range(n))
    return (len(cells), tuple(prof))


# ---------------- exact isomorphism ----------------

def _is_iso(A, B, sigma):
    n = A.n
    for c in range(3):
        for v in range(n):
            m = 0
            for u in _bits(A.adj[c][v]):
                m |= 1 << sigma[u]
            if m != B.adj[c][sigma[v]]:
                return False
    return True


def _extend(A, B, cellsA, cellsB):
    """Search for an isomorphism extending the cell correspondence."""
    while True:
        cellsA2, sigsA = _refine(A.adj, cellsA)
        cellsB2, sigsB = _refine(B.adj, cellsB)
        if sigsA != sigsB:
            return None                      # cell signatures must coincide
        stable = (len(cellsA2) == len(cellsA) and len(cellsB2) == len(cellsB))
        cellsA, cellsB = cellsA2, cellsB2
        if stable:
            break
    if len(cellsA) == A.n:
        sigma = [0] * A.n
        for ca, cb in zip(cellsA, cellsB):
            sigma[next(iter(ca))] = next(iter(cb))
        return sigma if _is_iso(A, B, sigma) else None
    j = next(i for i, c in enumerate(cellsA) if len(c) > 1)
    ca, cb = sorted(cellsA[j]), sorted(cellsB[j])
    v = ca[0]
    for w in cb:
        na = list(cellsA); nb = list(cellsB)
        na[j] = frozenset([v]); na.insert(j + 1, cellsA[j] - {v})
        nb[j] = frozenset([w]); nb.insert(j + 1, cellsB[j] - {w})
        r = _extend(A, B, na, nb)
        if r is not None:
            return r
    return None


def _iso_fixed_colours(A, B):
    cellsA, sigsA = _initial(A.adj)
    cellsB, sigsB = _initial(B.adj)
    if sigsA != sigsB:
        return None
    return _extend(A, B, cellsA, cellsB)


def iso(A, B):
    """Exact test over vertex permutations and colour permutations.

    Returns (sigma, pi) with A -> B mapping vertex v to sigma[v] and colour c to
    pi[c], or None.
    """
    if A.n != B.n:
        return None
    if A.key() != B.key():
        return None
    for pi in COLOUR_PERMS:
        Bp = B if pi == (0, 1, 2) else B.permuted_colours(pi)
        r = _iso_fixed_colours(A, Bp)
        if r is not None:
            # Bp.colour = pi(B.colour), so A_colour -> B_colour is pi^{-1}
            inv = tuple(pi.index(c) for c in range(3))
            return (r, inv)
    return None


def classes(cgs):
    """Quotient by S_n x S_3.  Returns (representatives, count)."""
    buckets = {}
    for g in cgs:
        buckets.setdefault(g.key(), []).append(g)
    reps = []
    for key in sorted(buckets):
        local = []
        for g in buckets[key]:
            if not any(iso(g, r) is not None for r in local):
                local.append(g)
        reps.extend(local)
    return reps, len(reps)


# ---------------- brute-force reference (tiny n only) ----------------

def brute_canonical(g):
    """Lexicographically least string over all S_n x S_3 images (n <= 7)."""
    n = g.n
    best = None
    for pi in COLOUR_PERMS:
        gp = g if pi == (0, 1, 2) else g.permuted_colours(pi)
        for sigma in permutations(range(n)):
            s = gp.relabelled(sigma).string()
            if best is None or s < best:
                best = s
    return best


def brute_classes(cgs):
    return sorted({brute_canonical(g) for g in cgs})
