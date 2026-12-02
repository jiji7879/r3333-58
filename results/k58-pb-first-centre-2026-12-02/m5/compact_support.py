"""Exact fixed-(kind, palette, root-position) K15 red-link witness bank.

This is a downstream branch encoder, not an arbitrary root canonicalization.
It uses the same physical edge literals and allocation API as pb58w.F.  The
attached root-cell pin E(a,0,red) and the three 14-vertex cell partitions are
preconditions; no SAT solving is done here.
"""
from itertools import combinations

DIFFERENCE_COLORS = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = {21, 22, 28, 31, 37, 38, 44, 47, 88, 91, 104, 107, 140, 143, 188, 191}


def template15(kind):
    def colour(u, v):
        c = DIFFERENCE_COLORS[u ^ v]
        if kind == "T" and 16 * min(u, v) + max(u, v) in TRADE:
            c = (0, 2, 1)[c]
        return c
    return tuple(tuple(colour(u, v) for v in range(15)) for u in range(15))


T15 = {k: template15(k) for k in "UT"}
# Same lexical order as pb58w.PERMS = list(itertools.permutations(range(3))).
PERMS = ((0, 1, 2), (0, 2, 1), (1, 0, 2),
         (1, 2, 0), (2, 0, 1), (2, 1, 0))


def fixed_layout(kind, palette, root, cells):
    """Return candidate host lists for the 14 non-root template positions.

    cells is the attached [A,X1,X2,X3]; each Xi must have 14 vertices and
    exclude host 0.  Position i belongs in X_{PERMS[palette][T[root][i]]+1}.
    """
    assert kind in "UT" and 0 <= palette < 6 and 0 <= root < 15
    assert len(cells) == 4 and all(len(X) == 14 for X in cells[1:])
    outside = [v for X in cells[1:] for v in X]
    assert len(set(outside)) == 42 and 0 not in outside
    M = T15[kind]
    candidates = {}
    for i in range(15):
        if i == root:
            continue
        raw = M[root][i]
        candidates[i] = tuple(cells[PERMS[palette][raw] + 1])
    assert sorted(map(len, candidates.values())) == [14] * 14
    assert sorted(sum(1 for i, vs in candidates.items() if vs == X)
                  for X in {tuple(v) for v in candidates.values()}) == [4, 5, 5]
    return candidates


def add_fixed_witness(f, a, cells, kind, palette, root):
    """Add the exact branch-local witness and return its decoder metadata.

    Projection equivalence (given the base root/cell pins) is in both directions:
    every old embedding with host 0 at (kind,palette,root) yields a valuation of
    these y variables; every satisfying valuation here yields that old embedding.
    No kind/palette/root selector or template-colour variable is needed because
    those quantities are fixed branch data.
    """
    candidates = fixed_layout(kind, palette, root, cells)
    M = T15[kind]
    pi = PERMS[palette]
    outside = [v for X in cells[1:] for v in X]
    assert a not in outside and a != 0

    # Only cell-compatible mapping variables exist: 14 positions times 14 hosts.
    y = {(v, i): f.new() for i, vs in candidates.items() for v in vs}
    placements = {root: 0}
    by_host = {v: [] for v in outside}
    for (v, i), lit in y.items():
        by_host[v].append((i, lit))
        f.cl.append([-lit, f.e(a, v, 0)])                 # mapped -> red

    for v in outside:
        entries = by_host[v]
        assert len(entries) in (4, 5)
        # red -> mapped; together with the reverse binary clauses this is exact.
        f.cl.append([-f.e(a, v, 0)] + [lit for _, lit in entries])
        for (_, x), (_, z) in combinations(entries, 2):  # host has <=1 position
            f.cl.append([-x, -z])

    for i, vs in candidates.items():
        row = [y[v, i] for v in vs]
        f.cl.append(row)                                  # every position mapped
        for x, z in combinations(row, 2):                 # position has <=1 host
            f.cl.append([-x, -z])

    # Every non-root template edge is fixed data in this branch.  Root-star
    # implications are omitted only because candidate restriction + cell pins
    # already say exactly the same colour.
    for i, j in combinations(range(15), 2):
        if root in (i, j):
            continue
        colour = pi[M[i][j]] + 1
        for v in candidates[i]:
            for w in candidates[j]:
                if v != w:
                    f.cl.append([-y[v, i], -y[w, j], f.e(v, w, colour)])

    return {
        "kind": kind, "palette": palette, "root": root,
        "y": y, "candidates": candidates, "placements": placements,
        "centre": a, "cells": cells,
    }


def decode(meta, positive):
    """Reconstruct p_i from a full/partial iterable of positive DIMACS literals."""
    positive = set(positive)
    place = dict(meta["placements"])
    for (v, i), lit in meta["y"].items():
        if lit in positive:
            assert i not in place, (i, place[i], v)
            place[i] = v
    assert set(place) == set(range(15))
    assert len(set(place.values())) == 15
    return tuple(place[i] for i in range(15))


def expected_counts():
    # Independent arithmetic, also asserted by controls.py after construction.
    return {
        "aux_vars": 196,
        "mapped_to_red": 196,
        "red_to_mapped": 42,
        "host_at_most_one": 14 * (6 + 10 + 10),
        "position_at_least_one": 14,
        "position_at_most_one": 14 * 91,
        "same_cell_gluing": 26 * 14 * 13,
        "cross_cell_gluing": 65 * 14 * 14,
        "clauses": 19362,
    }
