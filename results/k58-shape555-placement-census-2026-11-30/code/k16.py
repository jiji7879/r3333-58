"""From-scratch exhaustive enumerator of good 3-colourings of K16 with pinned edges.

A "good 3-colouring" of a 16-set here means: every edge gets one of three local colours 0,1,2
(global 0,2,3 in the row), every vertex has exactly 5 neighbours in each local colour (forced by
R(3,3)=6: at most 5, and 5+5+5 = 15 = n-1), and there is no monochromatic triangle.

The search is exhaustive: at every node the only actions are (a) assigning a colour to an
uncoloured edge, (b) rejecting a colour that would close a monochromatic triangle or overflow a
degree quota.  Both are sound (any completion must avoid them), so the enumeration is complete
with no truncation, no catalogue, and no raw degree-profile prefilter.
"""


def enumerate_colourings(n, forced, keep_max=None, node_cap=None, count_only=False):
    """All good 3-colourings of K(n) with the given forced edge colours.

    forced: {(i, j): c} with i < j, c in {0,1,2}.
    Returns (colourings, stats).  colourings is a list of dicts {(i,j): c}.
    node_cap: abort (raising) if exceeded -- used only so a runaway test cannot hang.
    """
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    fidx = {}
    for k, e in enumerate(pairs):
        fidx[e] = k
    for (i, j), c in forced.items():
        if not (0 <= c <= 2):
            return [], {"impossible": "forced colour out of range"}
        if i >= j:
            return [], {"impossible": "bad pair"}
    nbr = [[0, 0, 0] for _ in range(n)]
    quota = [[5, 5, 5] for _ in range(n)]
    colour = {}
    for (i, j), c in forced.items():
        nbr[i][c] |= 1 << j
        nbr[j][c] |= 1 << i
        quota[i][c] -= 1
        quota[j][c] -= 1
        if quota[i][c] < 0 or quota[j][c] < 0:
            return [], {"impossible": "quota overflow forced"}
        colour[(i, j)] = c
    for v in range(n):
        for c in range(3):
            x = nbr[v][c]
            while x:
                low = x & -x
                u = low.bit_length() - 1
                x ^= low
                if nbr[u][c] & nbr[v][c]:
                    return [], {"impossible": "triangle in forced data"}

    free = [e for e in pairs if e not in colour]
    # static order: edges touching vertices with the least remaining freedom first
    def key(e):
        i, j = e
        return (sum(quota[i]), sum(quota[j]), -max(quota[i]), -max(quota[j]))
    free.sort(key=key)

    out = []
    stats = {"nodes": 0, "leaves": 0, "aborted": False}
    m = len(free)

    def allowed(i, j):
        qi, qj = quota[i], quota[j]
        ni0, ni1, ni2 = nbr[i]
        nj0, nj1, nj2 = nbr[j]
        r = []
        if qi[0] and qj[0] and not (ni0 & nj0):
            r.append(0)
        if qi[1] and qj[1] and not (ni1 & nj1):
            r.append(1)
        if qi[2] and qj[2] and not (ni2 & nj2):
            r.append(2)
        return r

    def rec(pos):
        stats["nodes"] += 1
        if node_cap is not None and stats["nodes"] > node_cap:
            raise RuntimeError("node cap exceeded")
        while pos < m and free[pos] in colour:
            pos += 1
        if pos == m:
            stats["leaves"] += 1
            if count_only:
                out.append(None)
            else:
                out.append(dict(colour))
            return keep_max is None or len(out) < keep_max
        best = None
        besta = None
        for t in range(pos, m):
            e = free[t]
            if e in colour:
                continue
            a = allowed(*e)
            if not a:
                return True
            if besta is None or len(a) < len(besta):
                best, besta = t, a
                if len(a) == 1:
                    break
        e = free[best]
        free[pos], free[best] = free[best], free[pos]
        i, j = e
        for c in besta:
            colour[e] = c
            nbr[i][c] |= 1 << j
            nbr[j][c] |= 1 << i
            quota[i][c] -= 1
            quota[j][c] -= 1
            ok = rec(pos + 1)
            quota[i][c] += 1
            quota[j][c] += 1
            nbr[i][c] &= ~(1 << j)
            nbr[j][c] &= ~(1 << i)
            del colour[e]
            if not ok:
                free[pos], free[best] = free[best], free[pos]
                return False
        free[pos], free[best] = free[best], free[pos]
        return True

    try:
        rec(0)
    except RuntimeError:
        stats["aborted"] = True
    return out, stats
