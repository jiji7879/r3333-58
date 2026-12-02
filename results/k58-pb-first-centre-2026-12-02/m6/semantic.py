"""Independent existential semantics for the attached K15 near-copy witness.

No encoder or SAT package is imported. External colours are 0=red and 1,2,3
for the three template colours. A placement is indexed by template position
and its entries are host vertices. The two enumerators below intentionally
have different search algorithms; ``brute_force=True`` is used on small cases.
"""
from itertools import permutations

PALETTES = tuple(permutations(range(3)))
DC = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = frozenset((21, 22, 28, 31, 37, 38, 44, 47,
                   88, 91, 104, 107, 140, 143, 188, 191))


def template15(kind):
    """Return the U/T matrix, independently from the attached Python module."""
    assert kind in "UT"
    m = [[None] * 15 for _ in range(15)]
    for u in range(15):
        m[u][u] = 0
        for v in range(u + 1, 15):
            c = DC[u ^ v]
            if kind == "T" and 16 * u + v in TRADE:
                c = (0, 2, 1)[c]
            m[u][v] = m[v][u] = c
    return tuple(tuple(row) for row in m)


T15 = {k: template15(k) for k in "UT"}


def edge(colours, u, v):
    return colours[u][v]


def valid_embedding(t, palette, colours, centre, candidates, placement,
                    require_all_red_candidates=True):
    """Check the complete semantic predicate, including the reverse direction."""
    n = len(t)
    cands = frozenset(candidates)
    if len(placement) != n or len(frozenset(placement)) != n:
        return False
    if any(v not in cands or v == centre for v in placement):
        return False
    if any(edge(colours, centre, v) != 0 for v in placement):
        return False
    red_support = frozenset(v for v in cands if edge(colours, centre, v) == 0)
    if require_all_red_candidates and frozenset(placement) != red_support:
        return False
    for i in range(n):
        for j in range(i + 1, n):
            if edge(colours, placement[i], placement[j]) != 1 + palette[t[i][j]]:
                return False
    return True


def _brute_embeddings(t, palette, colours, centre, candidates, fixed, limit):
    n = len(t)
    support = tuple(sorted(v for v in candidates if edge(colours, centre, v) == 0))
    if len(support) != n:
        return
    count = 0
    for placement in permutations(support):
        if any(placement[i] != v for i, v in fixed.items()):
            continue
        if valid_embedding(t, palette, colours, centre, candidates, placement):
            yield placement
            count += 1
            if limit is not None and count >= limit:
                return


def _pruned_embeddings(t, palette, colours, centre, candidates, fixed, limit):
    """MRV backtracking; unlike the brute enumerator, usable for full K15."""
    n = len(t)
    support = tuple(sorted(v for v in candidates if edge(colours, centre, v) == 0))
    if len(support) != n:
        return
    if any(v not in support for v in fixed.values()):
        return
    if len(set(fixed.values())) != len(fixed):
        return
    assigned = {}
    used = set()
    emitted = 0

    def compatible(i, v):
        if v in used or (i in fixed and fixed[i] != v):
            return False
        if any(j != i and fixed.get(j) == v for j in range(n)):
            return False
        for j, w in assigned.items():
            if edge(colours, v, w) != 1 + palette[t[i][j]]:
                return False
        return True

    def visit():
        nonlocal emitted
        if limit is not None and emitted >= limit:
            return
        if len(assigned) == n:
            yield tuple(assigned[i] for i in range(n))
            emitted += 1
            return
        best = None
        best_options = None
        for i in range(n):
            if i in assigned:
                continue
            options = [v for v in support if compatible(i, v)]
            if not options:
                return
            key = (0 if i in fixed else 1, len(options), i)
            if best is None or key < best:
                best, best_options = key, (i, options)
        i, options = best_options
        for v in options:
            assigned[i] = v
            used.add(v)
            yield from visit()
            used.remove(v)
            del assigned[i]
            if limit is not None and emitted >= limit:
                return

    yield from visit()


def embeddings(t, palette, colours, centre, candidates, fixed=None,
               brute_force=False, limit=None):
    """Yield placements satisfying the full attached-witness predicate."""
    fixed = {} if fixed is None else dict(fixed)
    fn = _brute_embeddings if brute_force else _pruned_embeddings
    yield from fn(t, palette, colours, centre, tuple(candidates), fixed, limit)


def near_copy_embeddings(colours, centre, candidates, kinds="UT", palettes=None,
                         fixed=None, brute_force=False, limit_per_spec=1):
    """Yield (kind,palette-index,placement) for the attached disjunction."""
    if palettes is None:
        palettes = range(6)
    for kind in kinds:
        for pi in palettes:
            for p in embeddings(T15[kind], PALETTES[pi], colours, centre,
                                candidates, fixed=fixed, brute_force=brute_force,
                                limit=limit_per_spec):
                yield kind, pi, p


def isomorphisms(source, target, colour_permutation=None, fixed=None, limit=None):
    """Enumerate vertex maps q with target[q(i),q(j)] = p(source[i,j]).

    Separate from the red-support enumerator; used for palette realization and
    automorphism controls without encoder code.
    """
    n = len(source)
    if len(target) != n:
        raise ValueError("orders differ")
    p = tuple(range(3)) if colour_permutation is None else tuple(colour_permutation)
    fixed = {} if fixed is None else dict(fixed)
    # Ignore the diagonal: its conventional colour 0 is not permuted.
    source_sig = [tuple(sum(j != i and source[i][j] == c for j in range(n))
                        for c in range(3)) for i in range(n)]
    target_sig = [tuple(sum(j != i and target[i][j] == p[c] for j in range(n))
                        for c in range(3)) for i in range(n)]
    assigned, used = {}, set()
    emitted = 0

    def compatible(i, q):
        if q in used or (i in fixed and fixed[i] != q) or source_sig[i] != target_sig[q]:
            return False
        if any(j != i and fixed.get(j) == q for j in range(n)):
            return False
        return all(target[q][r] == p[source[i][j]] for j, r in assigned.items())

    def visit():
        nonlocal emitted
        if limit is not None and emitted >= limit:
            return
        if len(assigned) == n:
            yield tuple(assigned[i] for i in range(n))
            emitted += 1
            return
        choice = None
        for i in range(n):
            if i in assigned:
                continue
            options = [q for q in range(n) if compatible(i, q)]
            if not options:
                return
            key = (0 if i in fixed else 1, len(options), i)
            if choice is None or key < choice[0]:
                choice = (key, i, options)
        _, i, options = choice
        for q in options:
            assigned[i] = q
            used.add(q)
            yield from visit()
            used.remove(q)
            del assigned[i]
            if limit is not None and emitted >= limit:
                return

    yield from visit()


def case_colouring(rootkind, kind, pi, root_position):
    """Build a full-58 edge-colour assignment for a layout-consistent control.

    Pins from vertex 0 and the root arm are included. Other unpinned edges are
    filled deterministically with colour 3; this is a semantic witness control,
    not a claimed triangle-free K58 model.
    """
    assert rootkind in "UT" and kind in "UT" and 0 <= pi < 6
    assert 0 <= root_position < 15
    n = 58
    colours = [[0 if i == j else 3 for j in range(n)] for i in range(n)]

    def put(u, v, c):
        colours[u][v] = colours[v][u] = c

    cells = [tuple(range(1, 16)), tuple(range(16, 30)),
             tuple(range(30, 44)), tuple(range(44, 58))]
    for ci, cell in enumerate(cells):
        for v in cell:
            put(0, v, ci)
    root = T15[rootkind]
    for i in range(15):
        for j in range(i + 1, 15):
            put(1 + i, 1 + j, 1 + root[i][j])

    centre = 2
    candidates = (0,) + tuple(v for cell in cells[1:] for v in cell)
    place = [None] * 15
    place[root_position] = 0
    next_in_cell = {1: 0, 2: 0, 3: 0}
    for j in range(15):
        if j == root_position:
            continue
        ci = 1 + PALETTES[pi][T15[kind][root_position][j]]
        place[j] = cells[ci][next_in_cell[ci]]
        next_in_cell[ci] += 1
    assert sorted(next_in_cell.values()) == [4, 5, 5]
    image = frozenset(place)
    for v in candidates:
        put(centre, v, 0 if v in image else 1)
    for i in range(15):
        for j in range(i + 1, 15):
            required = 1 + PALETTES[pi][T15[kind][i][j]]
            current = edge(colours, place[i], place[j])
            if i == root_position or j == root_position:
                assert current == required, (i, j, current, required)
            else:
                put(place[i], place[j], required)
    return colours, centre, candidates, tuple(place), cells
