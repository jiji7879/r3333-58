"""Placement enumeration for vertex 17's colour-1 neighbourhood.

Given a case, the clique W = N1(17) (order 15 or 16) carries a colouring by
{0,2,3} with no monochromatic triangle.  By the (independently proved) catalogue
completeness, every such colouring is the image of a catalogue template
r333_n.mc under a vertex bijection W -> template and a palette permutation of
{0,2,3}; this module enumerates *all* images that agree with the pinned edges of
the row, with no symmetry reduction and no degree-profile prefilter.

A "raw placement" is a distinct colouring of the pairs of W (not a distinct
bijection): two different bijections giving the same colouring count once.
"""
from itertools import combinations, permutations

COLOURS = (0, 2, 3)
PALETTES = list(permutations(COLOURS))


def pins_inside(pos, W):
    S = set(W)
    out = {}
    for (a, b) in combinations(sorted(W), 2):
        c = pos.get((a, b))
        if c is not None:
            assert c in (0, 2, 3), ('pin colour outside {0,2,3}', (a, b), c)
            out[(a, b)] = c
    return out


def enumerate_placements(W, pins, templates, stats=None):
    """All colourings of the pairs of W agreeing with `pins`.

    templates: list of n x n matrices with entries in {0,1,2} (catalogue order)
    Returns (set of colouring tuples over sorted-pair order, list of bijections).
    """
    W = tuple(sorted(W))
    n = len(W)
    pairs = list(combinations(W, 2))
    pindex = {p: i for i, p in enumerate(pairs)}
    # pin constraints per W-position
    pinat = [[] for _ in range(n)]      # pinat[i] = [(j, colour)] with j < i
    wpos = {v: i for i, v in enumerate(W)}
    for (a, b), c in pins.items():
        i, j = wpos[a], wpos[b]
        if i < j:
            i, j = j, i
        pinat[i].append((j, c))
    colourings = set()
    maps = []
    npins = len(pins)
    nodes = [0]

    for template in templates:
        for pal in PALETTES:
            # pal maps template colour -> actual colour
            M = [[pal[x] for x in row] for row in template]
            phi = [-1] * n
            used = [False] * n

            def rec(i):
                if i == n:
                    arr = tuple(M[phi[a]][phi[b]] for a, b in
                                ((wpos[x], wpos[y]) for x, y in pairs))
                    colourings.add(arr)
                    maps.append((tuple(phi), pal))
                    return
                for s in range(n):
                    if used[s]:
                        continue
                    ok = True
                    for (j, c) in pinat[i]:
                        if M[s][phi[j]] != c:
                            ok = False
                            break
                    if not ok:
                        continue
                    phi[i] = s
                    used[s] = True
                    nodes[0] += 1
                    rec(i + 1)
                    used[s] = False
                    phi[i] = -1

            rec(0)
    if stats is not None:
        stats['nodes'] = nodes[0]
        stats['pins'] = npins
        stats['raw_maps'] = len(maps)
    return colourings, maps


def orbits_under(colourings, W, groups):
    """Exact orbits of the twin group (a product of symmetric groups on `groups`)
    acting on the given set of placements; returns a list of sorted orbits."""
    from itertools import product
    W = tuple(sorted(W))
    pairs = list(combinations(W, 2))
    choices = [list(permutations(sorted(g))) if len(g) > 1 else [tuple(sorted(g))]
               for g in groups]
    perms = []
    for combo in product(*choices):
        perm = {}
        for g, p in zip(groups, combo):
            for v, w in zip(sorted(g), p):
                perm[v] = w
        perms.append(perm)

    def apply(col, perm):
        col = dict(zip(pairs, col))
        out = []
        for (a, b) in pairs:
            x, y = perm.get(a, a), perm.get(b, b)
            out.append(col[(min(x, y), max(x, y))])
        return tuple(out)

    S = set(colourings)
    remaining = set(S)
    orbits = []
    while remaining:
        c = min(remaining)
        orb = {apply(c, perm) for perm in perms} & S
        orbits.append(sorted(orb))
        remaining -= orb
    return orbits
