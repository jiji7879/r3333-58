#!/usr/bin/env python3
"""Finite symmetry audit for the supplied pb58c/pb58w first-centre split.

No SAT solver is used. All matrices and permutations are checked directly.
"""
from __future__ import annotations

import ast
import hashlib
import itertools
import json
import os
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE_DIR = Path(os.environ.get("K58_PB_ATTACHMENTS", ROOT / "attachments" / "see-what-you-can-qcx4"))
COLOURS = range(3)
PERMS = list(itertools.permutations(COLOURS))
IDENTITY = PERMS[0]


def compose(p, q):
    """p after q, with tuples denoting c |-> p[c]."""
    return tuple(p[q[c]] for c in COLOURS)


def inverse(p):
    out = [0] * 3
    for c in COLOURS:
        out[p[c]] = c
    return tuple(out)


def load_source_constants():
    """Read the data, not the encoder's orbit/similarity conclusions."""
    path = SOURCE_DIR / "pb58w.py"
    tree = ast.parse(path.read_text())
    wanted = {"DIFFERENCE_COLORS", "TRADE"}
    vals = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and target.id in wanted:
                vals[target.id] = ast.literal_eval(node.value)
    assert set(vals) == wanted
    return vals["DIFFERENCE_COLORS"], frozenset(vals["TRADE"])


DIFFERENCE_COLORS, TRADE = load_source_constants()


def template(size, kind):
    assert kind in "UT"
    def colour(u, v):
        rule = DIFFERENCE_COLORS[u ^ v]
        if kind == "T" and 16 * min(u, v) + max(u, v) in TRADE:
            return (0, 2, 1)[rule]
        return rule
    return tuple(tuple(colour(u, v) for v in range(size)) for u in range(size))


T15 = {k: template(15, k) for k in "UT"}


def check_matrix(m):
    n = len(m)
    assert n == 15 and all(len(row) == n for row in m)
    assert all(m[i][j] == m[j][i] for i in range(n) for j in range(n))
    for i in range(n):
        for j in range(n):
            assert m[i][j] in COLOURS


def extended_automorphisms(m):
    """All (e,p) with m[e(i)][e(j)] = p(m[i][j]), i != j.

    Independent backtracking over vertex maps; p is fixed during each search.
    The returned vertex tuple e maps old template positions to new positions.
    """
    n = len(m)
    answer = []
    for p in PERMS:
        partial = []
        unused = set(range(n))
        def extend():
            i = len(partial)
            if i == n:
                answer.append((tuple(partial), p))
                return
            for v in sorted(unused):
                if all(m[v][w] == p[m[i][j]]
                       for j, w in enumerate(partial)):
                    partial.append(v)
                    unused.remove(v)
                    extend()
                    unused.add(v)
                    partial.pop()
        extend()
    # Verify the complete definition again, independently of search pruning.
    for e, p in answer:
        assert sorted(e) == list(range(n))
        assert all(m[e[i]][e[j]] == p[m[i][j]]
                   for i in range(n) for j in range(n) if i != j)
    return answer


def count_palette_isomorphisms(source, target):
    """Exhaustive cross-template check, including every local palette."""
    n = len(source)
    assert len(target) == n
    count = 0
    for p in PERMS:
        partial = []
        unused = set(range(n))
        def extend():
            nonlocal count
            i = len(partial)
            if i == n:
                count += 1
                return
            for v in sorted(unused):
                if all(target[v][w] == p[source[i][j]]
                       for j, w in enumerate(partial)):
                    partial.append(v)
                    unused.remove(v)
                    extend()
                    unused.add(v)
                    partial.pop()
        extend()
    return count


def orbits(points, edges):
    """Connected components under the explicitly invertible supplied edges."""
    adj = {x: set() for x in points}
    for a, b in edges:
        assert a in adj and b in adj
        adj[a].add(b)
        adj[b].add(a)
    left = set(points)
    out = []
    while left:
        seed = min(left)
        component = {seed}
        queue = deque([seed])
        while queue:
            a = queue.popleft()
            for b in adj[a]:
                if b not in component:
                    component.add(b)
                    queue.append(b)
        left -= component
        out.append(sorted(component))
    return sorted(out, key=lambda o: o[0])


def basic_audit():
    for m in T15.values():
        check_matrix(m)
    extended = {k: extended_automorphisms(T15[k]) for k in "UT"}
    exact = {k: [(e, p) for e, p in extended[k] if p == IDENTITY]
             for k in "UT"}
    position_orbits = {}
    for k in "UT":
        position_orbits[k] = orbits(
            list(range(15)),
            [(i, e[i]) for e, p in exact[k] for i in range(15)])
    # Palette action without changing any global colour. If e realizes p,
    # source palette q becomes q p^-1 and source root i becomes e(i).
    case_orbits = {}
    for k in "UT":
        points = [(q, i) for q in range(6) for i in range(15)]
        edges = []
        for e, p in extended[k]:
            pinv = inverse(p)
            for q in range(6):
                target_q = PERMS.index(compose(PERMS[q], pinv))
                for i in range(15):
                    edges.append(((q, i), (target_q, e[i])))
        case_orbits[k] = orbits(points, edges)
    # Projection available in root A while fixing centre 1 (A-local 0)
    # and the numbered witness set centres 2..7 (A-local 1..6).
    root_projections = {}
    root_projections_all15 = {}
    root_maps6 = {}
    for rootkind in "UT":
        maps6 = []
        maps_all15 = []
        for h, p in extended[rootkind]:
            if h[0] == 0:
                if frozenset(h[i] for i in range(1, 7)) == frozenset(range(1, 7)):
                    maps6.append((h, p))
                maps_all15.append((h, p))
        root_maps6[rootkind] = maps6
        root_projections[rootkind] = sorted({p for h, p in maps6})
        root_projections_all15[rootkind] = sorted({p for h, p in maps_all15})
    return {
        "extended": extended,
        "exact": exact,
        "position_orbits": position_orbits,
        "case_orbits": case_orbits,
        "root_projections6": root_projections,
        "root_projections_all15": root_projections_all15,
        "root_maps6": root_maps6,
        "cross_kind_isomorphisms": count_palette_isomorphisms(T15["U"], T15["T"]),
    }


CELLS = (tuple(range(16, 30)), tuple(range(30, 44)), tuple(range(44, 58)))
OUTSIDE = (0,) + tuple(v for cell in CELLS for v in cell)


def canonical_layout(k, q, i0):
    """The place map and outer red-link set from pb58c, independently written."""
    m = T15[k]
    place = {i0: 0}
    following = {1: 0, 2: 0, 3: 0}
    for j in range(15):
        if j == i0:
            continue
        cell_index = PERMS[q][m[i0][j]]
        place[j] = CELLS[cell_index][following[cell_index + 1]]
        following[cell_index + 1] += 1
    assert sorted(following.values()) == [4, 5, 5]
    assert place[i0] == 0 and len(set(place.values())) == 15
    return place, frozenset(place.values()) - {0}


def edge(u, v):
    return (u, v) if u < v else (v, u)


def case_literals(k, q, i0):
    """Signed physical literals, excluding the common invariant base.

    A record (u,v,c,phase) means literal e(u,v,c) if phase, -e(u,v,c)
    otherwise. There are 42 red-link literals and 91 internal-link units.
    """
    m = T15[k]
    place, link = canonical_layout(k, q, i0)
    literals = set()
    for cell in CELLS:
        for w in cell:
            literals.add((1, w, 0, w in link))
    for i in range(15):
        for j in range(i + 1, 15):
            if i0 in (i, j):
                continue
            u, v = place[i], place[j]
            literals.add((*edge(u, v), PERMS[q][m[i][j]] + 1, True))
    assert len(literals) == 42 + 91
    return literals


def move_vertex(rho, v):
    return rho[v]


def move_literal(rho, literal):
    u, v, c, phase = literal
    return (*edge(move_vertex(rho, u), move_vertex(rho, v)), c, phase)


def transfer_permutation(k, q, i0, r, e):
    """Map the source canonical layout to its palette-0 representative.

    e realizes p=PERMS[q]: m[e(i),e(j)] = p(m[i,j]), and e(i0)=r.
    Consequently source colour q(m[i,j]) is target colour id(m[e(i),e(j)]).
    The extension is arbitrary on unused vertices, separately in each cell.
    """
    source, source_link = canonical_layout(k, q, i0)
    target, target_link = canonical_layout(k, 0, r)
    assert e[i0] == r
    rho = {v: v for v in range(16)}  # root 0 and A=1..15 are fixed
    for j in range(15):
        rho[source[j]] = target[e[j]]
    # The root-star colour of each template vertex forces its cell. Verify
    # that e preserves that physical cell before extending the partial map.
    m = T15[k]
    for j in range(15):
        if j == i0:
            continue
        source_cell = PERMS[q][m[i0][j]]
        target_cell = m[e[i0]][e[j]]
        assert source_cell == target_cell
        assert rho[source[j]] in CELLS[target_cell]
    for cell in CELLS:
        unused_source = [v for v in cell if v not in rho]
        unused_target = [v for v in cell if v not in set(rho.values())]
        assert len(unused_source) == len(unused_target)
        rho.update(zip(unused_source, unused_target))
    rho = tuple(rho[v] for v in range(58))
    assert sorted(rho) == list(range(58))
    assert rho[:16] == tuple(range(16))
    assert all(frozenset(rho[v] for v in cell) == frozenset(cell) for cell in CELLS)
    assert frozenset(rho[v] for v in OUTSIDE) == frozenset(OUTSIDE)
    source_literals = {move_literal(rho, x) for x in case_literals(k, q, i0)}
    target_literals = case_literals(k, 0, r)
    assert source_literals == target_literals
    # Independent nontriviality control: recolouring one target internal pin
    # must destroy the just-checked equality.
    sample = sorted(x for x in target_literals if x[0] != 1) [0]
    u, v, c, phase = sample
    bad_target = (target_literals - {sample}) | {(u, v, 1 + (c % 3), phase)}
    assert source_literals != bad_target
    return rho


def build_transfer_receipts(data):
    receipts = []
    for rootkind in "UT":
        for k in "UT":
            reps = [orbit[0] for orbit in data["position_orbits"][k]]
            for q in range(6):
                for i0 in reps:
                    matches = []
                    for r in reps:
                        for e, p in data["extended"][k]:
                            if p != PERMS[q] or e[i0] != r:
                                continue
                            # Every algebraic candidate must pass the physical
                            # pin check. Do not hide a failed transfer by
                            # treating it as a failed search branch.
                            rho = transfer_permutation(k, q, i0, r, e)
                            matches.append((r, e, rho))
                    assert matches, (rootkind, k, q, i0)
                    assert len({x[0] for x in matches}) == 1
                    r, e, rho = min(matches, key=lambda x: (x[0], x[1]))
                    receipts.append({
                        "rootkind": rootkind,
                        "centre_kind": k,
                        "source_palette": q,
                        "source_root_position": i0,
                        "target_palette": 0,
                        "target_root_position": r,
                        "extended_template_map": list(e),
                        "induced_palette": list(PERMS[q]),
                        "physical_vertex_map": list(rho),
                        "checked_case_literals": 133,
                        "witness_centres_fixed": [2, 3, 4, 5, 6, 7],
                    })
    assert len(receipts) == 144
    assert len({(x["rootkind"], x["centre_kind"], x["source_palette"],
                 x["source_root_position"]) for x in receipts}) == 144
    targets = {(x["rootkind"], x["centre_kind"], x["target_palette"],
                x["target_root_position"]) for x in receipts}
    assert len(targets) == 24
    target_counts = {target: 0 for target in targets}
    for receipt in receipts:
        target = (receipt["rootkind"], receipt["centre_kind"],
                  receipt["target_palette"], receipt["target_root_position"])
        target_counts[target] += 1
    assert set(target_counts.values()) == {6}
    return receipts


def reduced_case_list():
    return [
        {"rootkind": rootkind, "centre_kind": k, "palette": 0,
         "root_position": i0, "pb58c_case": [k, 0, i0]}
        for rootkind in "UT"
        for k in "UT"
        for i0 in {"U": (0, 1, 2),
                   "T": (0, 1, 2, 4, 5, 6, 7, 9, 12)}[k]
    ]


def counterfactual_orbits(data, rootkind, k, allowed_root_palettes):
    """Case orbits after adding global recolourings allowed by the root A pin.

    If e induces p and global colours are also permuted by p, the centre
    palette q stays q and its root moves by e. Without global recolouring,
    the action remains q -> q p^-1. Actual nwit=6 allows only p=id, so these
    add nothing. The all-15-witness sensitivity check permits more for U/U.
    """
    allowed = set(allowed_root_palettes)
    points = [(q, i) for q in range(6) for i in range(15)]
    edges = []
    for e, p in data["extended"][k]:
        pinv = inverse(p)
        for q in range(6):
            target_q = PERMS.index(compose(PERMS[q], pinv))
            for i in range(15):
                edges.append(((q, i), (target_q, e[i])))
                if p in allowed:
                    edges.append(((q, i), (q, e[i])))
    return orbits(points, edges)


def serializable_summary(data):
    extended = data["extended"]
    exact = data["exact"]
    case_orbits = data["case_orbits"]
    actual_orbits = {}
    all15_orbits = {}
    for rootkind in "UT":
        for k in "UT":
            actual = counterfactual_orbits(
                data, rootkind, k, data["root_projections6"][rootkind])
            all15 = counterfactual_orbits(
                data, rootkind, k, data["root_projections_all15"][rootkind])
            assert actual == case_orbits[k]
            actual_orbits[rootkind + "/" + k] = len(actual)
            all15_orbits[rootkind + "/" + k] = {
                "count": len(all15),
                "representatives": [list(o[0]) for o in all15],
                "sizes": [len(o) for o in all15],
            }
    assert data["cross_kind_isomorphisms"] == 0
    return {
        "palette_augmented_U_to_T_isomorphisms": data["cross_kind_isomorphisms"],
        "actual_case_orbit_counts_by_rootkind_and_centre_kind": actual_orbits,
        "all_15_witnesses_counterfactual_not_the_attached_formula": all15_orbits,
        "input_sha256": {
            name: hashlib.sha256((SOURCE_DIR / name).read_bytes()).hexdigest()
            for name in ("pb58c.py", "pb58w.py", "pb58w_run.py")
        },
        "perm_order": [list(p) for p in PERMS],
        "automorphism_orders": {
            k: {"colour_preserving": len(exact[k]), "palette_augmented": len(extended[k]),
                "induced_palettes": len({p for e, p in extended[k]})}
            for k in "UT"
        },
        "position_orbits": {
            k: {"count": len(data["position_orbits"][k]),
                "orbits": data["position_orbits"][k],
                "sizes": [len(o) for o in data["position_orbits"][k]]}
            for k in "UT"
        },
        "palette_position_orbits_without_global_recolouring": {
            k: {"count": len(case_orbits[k]),
                "representatives": [list(o[0]) for o in case_orbits[k]],
                "sizes": [len(o) for o in case_orbits[k]]}
            for k in "UT"
        },
        "root_A_projection_fixing_centre_and_witnesses_2_through_7": {
            k: [list(p) for p in data["root_projections6"][k]] for k in "UT"
        },
        "root_A_projection_fixing_centre_all_other_centres_witnessed": {
            k: [list(p) for p in data["root_projections_all15"][k]] for k in "UT"
        },
        "root_A_automorphism_counts_fixing_centre_and_witnesses_2_through_7": {
            k: len(data["root_maps6"][k]) for k in "UT"
        },
    }


if __name__ == "__main__":
    data = basic_audit()
    receipts = build_transfer_receipts(data)
    receipt_path = Path(__file__).with_name("case_transfers.json")
    receipt_path.write_text(json.dumps(receipts, indent=2, sort_keys=True) + "\n")
    summary = serializable_summary(data)
    targets = {(x["rootkind"], x["centre_kind"],
                x["target_palette"], x["target_root_position"])
               for x in receipts}
    receipt_targets = {(x["rootkind"], x["centre_kind"], x["palette"],
                        x["root_position"]) for x in reduced_case_list()}
    assert targets == receipt_targets
    reduced_path = Path(__file__).with_name("reduced_cases.json")
    reduced_path.write_text(json.dumps(reduced_case_list(), indent=2) + "\n")
    summary["transfer_receipts"] = {
        "path": receipt_path.name,
        "source_cases": len(receipts),
        "distinct_targets": len(targets),
        "original_cases_per_target": 6,
        "sha256": hashlib.sha256(receipt_path.read_bytes()).hexdigest(),
    }
    summary["reduced_case_manifest"] = {
        "path": reduced_path.name,
        "cases": len(reduced_case_list()),
        "sha256": hashlib.sha256(reduced_path.read_bytes()).hexdigest(),
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
