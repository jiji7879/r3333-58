#!/usr/bin/env python3
"""Independent, solver-free literal audit of the supplied pb58c.py split.

Writes only beside this script. The supplied modules are imported with bytecode
writes disabled. F is replaced by a recording implementation for the complete
144-case pin/cardinality-input audit; no solver object is constructed.
"""
from __future__ import annotations

import hashlib
import importlib
from collections import Counter
import json
import os
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ATTACH = Path(os.environ.get("K58_PB_ATTACHMENTS", ROOT / "attachments" / "see-what-you-can-qcx4"))
N = 58
A = list(range(1, 16))
CELLS = [A, list(range(16, 30)), list(range(30, 44)), list(range(44, 58))]
OUTSIDE = [0] + [w for X in CELLS[1:] for w in X]
DIFFERENCE_COLORS = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = {21, 22, 28, 31, 37, 38, 44, 47, 88, 91, 104, 107, 140, 143, 188, 191}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def template(kind: str) -> tuple[tuple[int, ...], ...]:
    """Direct point-by-point construction of the named 15-vertex template."""
    assert kind in "UT"
    rows = []
    for u in range(15):
        row = []
        for v in range(15):
            colour = DIFFERENCE_COLORS[u ^ v]
            if kind == "T" and 16 * min(u, v) + max(u, v) in TRADE:
                colour = (0, 2, 1)[colour]
            row.append(colour)
        rows.append(tuple(row))
    assert all(rows[u][v] == rows[v][u] for u in range(15) for v in range(15))
    return tuple(rows)


T = {kind: template(kind) for kind in "UT"}

# Lexicographic permutations, written as a filtered product rather than by
# calling itertools.permutations (which the attachment uses).
PERMS = [(a, b, c) for a in range(3) for b in range(3) for c in range(3)
         if len({a, b, c}) == 3]
PAIRS = [(a, b) for a in range(N) for b in range(a + 1, N)]


def e(a: int, b: int, c: int) -> int:
    """Closed-form lexicographic edge index, independent of pb58w.F.idx."""
    if a > b:
        a, b = b, a
    assert a != b and 0 <= c < 4
    pair_index = a * (2 * N - a - 1) // 2 + (b - a - 1)
    return 4 * pair_index + c + 1


def automorphisms(m: tuple[tuple[int, ...], ...]) -> list[tuple[int, ...]]:
    """MRV backtracking with row-multiset pruning, unlike attached autos()."""
    signatures = [tuple(sorted(m[i][j] for j in range(15) if j != i))
                  for i in range(15)]
    candidates = [[v for v in range(15) if signatures[v] == signatures[i]]
                  for i in range(15)]
    result: list[tuple[int, ...]] = []
    assigned = [-1] * 15
    unused = set(range(15))

    def extend(left: int) -> None:
        if not left:
            result.append(tuple(assigned))
            return
        best_i = -1
        best_values: list[int] = []
        best_key = (16, 16)
        for i in range(15):
            if assigned[i] >= 0:
                continue
            values = [v for v in candidates[i] if v in unused and
                      all(m[i][j] == m[v][assigned[j]]
                          for j in range(15) if assigned[j] >= 0 and j != i)]
            key = (len(values), i)
            if key < best_key:
                best_key, best_i, best_values = key, i, values
        assert best_i >= 0
        for v in best_values:
            assigned[best_i] = v
            unused.remove(v)
            extend(left - 1)
            unused.add(v)
            assigned[best_i] = -1

    extend(15)
    return result


AUT = {kind: automorphisms(T[kind]) for kind in "UT"}


def position_orbits(kind: str) -> list[list[int]]:
    unseen = set(range(15))
    orbits = []
    while unseen:
        seed = min(unseen)
        orbit = sorted({g[seed] for g in AUT[kind]})
        assert all(sorted({g[i] for g in AUT[kind]}) == orbit for i in orbit)
        orbits.append(orbit)
        unseen.difference_update(orbit)
    return orbits


ORBITS = {kind: position_orbits(kind) for kind in "UT"}
REPS = {kind: [orbit[0] for orbit in ORBITS[kind]] for kind in "UT"}
CENTRE_CASES = [(kind, pi, i0) for kind in "UT" for pi in range(6)
                for i0 in REPS[kind]]
ALL_CASES = [(root, kind, pi, i0) for root in "UT" for kind, pi, i0 in CENTRE_CASES]


def layout(kind: str, pi: int, i0: int) -> tuple[dict[int, int], dict[int, int]]:
    m = T[kind]
    following = {1: 0, 2: 0, 3: 0}
    place = {i0: 0}
    for j in range(15):
        if j == i0:
            continue
        cell = PERMS[pi][m[i0][j]] + 1
        place[j] = CELLS[cell][following[cell]]
        following[cell] += 1
    assert sorted(following.values()) == [4, 5, 5]
    assert len(set(place.values())) == 15
    return place, following


def expected_units(root: str, kind: str, pi: int, i0: int) -> list[list[int]]:
    """All and only the root/case unit clauses, in attached generation order."""
    clauses = []
    for ci, X in enumerate(CELLS):
        for x in X:
            clauses.append([e(0, x, ci)])
    m = T[root]
    for i in range(15):
        for j in range(i + 1, 15):
            clauses.append([e(1 + i, 1 + j, m[i][j] + 1)])
    place, _ = layout(kind, pi, i0)
    link = set(place.values())
    for X in CELLS[1:]:
        for w in X:
            lit = e(1, w, 0)
            clauses.append([lit if w in link else -lit])
    outer_status = clauses[162:]
    assert len(outer_status) == 42
    assert sum(cl[0] > 0 for cl in outer_status) == 14
    assert sum(cl[0] < 0 for cl in outer_status) == 28
    m = T[kind]
    for i in range(15):
        for j in range(i + 1, 15):
            if i0 in (i, j):
                continue
            clauses.append([e(place[i], place[j], PERMS[pi][m[i][j]] + 1)])
    assert len(clauses) == 295
    assert len({tuple(cl) for cl in clauses}) == 295
    assert sum(cl[0] > 0 for cl in clauses) == 267
    assert sum(cl[0] < 0 for cl in clauses) == 28
    return clauses


def expected_cards() -> list[tuple[tuple[int, ...], int | None, int | None]]:
    calls = []
    for x in range(N):
        for c in range(4):
            lits = tuple(e(x, u, c) for u in range(N) if u != x)
            calls.append((lits, None, 15 if c == 0 else 14))
    for p in A:
        for X in CELLS[1:]:
            calls.append((tuple(e(p, w, 0) for w in X), 4, 5))
    for X in CELLS[1:]:
        for p in X:
            calls.append((tuple(e(p, w, 0) for w in X if w != p), 3, 5))
            for Y in CELLS[1:]:
                if Y is not X:
                    calls.append((tuple(e(p, w, 0) for w in Y), None, 5))
    assert len(calls) == 403
    return calls


class RecordingF:
    """Recorder accepted by the unmodified attached build() implementation."""
    def __init__(self, n: int):
        assert n == N
        self.n = n
        self.top = 4 * (N * (N - 1) // 2)
        self.cl: list[list[int]] = []
        self.cards = []
        self.witnesses = []

    def e(self, a: int, b: int, c: int) -> int:
        return e(a, b, c)

    def base(self) -> None:
        pass

    def card(self, lits, lo=None, hi=None) -> None:
        self.cards.append((tuple(lits), lo, hi))

    def witness(self, a, cands, red=0, others=(1, 2, 3)) -> None:
        assert red == 0 and others == (1, 2, 3)
        self.witnesses.append((a, tuple(cands)))


def load_attached():
    sys.path.insert(0, str(ATTACH))
    w = importlib.import_module("pb58w")
    c = importlib.import_module("pb58c")
    return w, c


def unit_image(clause: list[int], vertex_image: list[int]) -> list[int]:
    answer = []
    for lit in clause:
        q, r = divmod(abs(lit) - 1, 4)
        a, b = PAIRS[q]
        new = e(vertex_image[a], vertex_image[b], r)
        answer.append(new if lit > 0 else -new)
    return answer


def transfer_receipt(root: str, kind: str, pi: int, i0: int) -> dict:
    """Explicit cell-stabilizing transfer from an unreduced to a listed case."""
    orbit = next(o for o in ORBITS[kind] if i0 in o)
    rep = orbit[0]
    g = next(g for g in AUT[kind] if g[i0] == rep)
    old_place, _ = layout(kind, pi, i0)
    new_place, _ = layout(kind, pi, rep)
    h = list(range(N))
    for j in range(15):
        h[old_place[j]] = new_place[g[j]]
    assert len(set(h)) == N
    assert h[0] == 0 and all(h[x] == x for x in A)
    assert all({h[x] for x in X} == set(X) for X in CELLS[1:])
    source = expected_units(root, kind, pi, i0)
    target = expected_units(root, kind, pi, rep)
    mapped = Counter(tuple(unit_image(cl, h)) for cl in source)
    expected = Counter(tuple(cl) for cl in target)
    assert mapped == expected, (root, kind, pi, i0, rep)
    return {
        "case": [root, kind, pi, i0], "representative": [root, kind, pi, rep],
        "template_automorphism": list(g), "host_vertex_image": h,
        "mapped_unit_multisets_equal": True,
        "root_and_A_pointwise_fixed": True,
        "outer_cells_setwise_fixed": True,
        "numbered_witness_centres_pointwise_fixed": True,
        "witness_candidate_set_fixed": True,
    }


def main() -> None:
    start = time.monotonic()
    w, c = load_attached()
    c.pb58w.F = RecordingF
    expected_card_stream = expected_cards()
    source_hashes = {name: sha256(ATTACH / name)
                     for name in ("pb58c.py", "pb58w.py", "pb58w_run.py")}

    assert {k: [list(row) for row in T[k]] for k in "UT"} == w.T15
    assert PERMS == w.PERMS
    template_checks = {}
    for kind in "UT":
        m = T[kind]
        mono = sum(len({m[i][j], m[i][l], m[j][l]}) == 1
                   for i in range(15) for j in range(i + 1, 15)
                   for l in range(j + 1, 15))
        assert mono == 0
        assert all(m[i][i] == 0 for i in range(15))
        assert len(AUT[kind]) == (10 if kind == "U" else 2)
        attached_aut = {tuple(g) for g in c.AUT[kind]}
        assert set(AUT[kind]) == attached_aut
        template_checks[kind] = {
            "automorphism_order": len(AUT[kind]),
            "automorphisms": [list(g) for g in AUT[kind]],
            "position_orbits": ORBITS[kind],
            "position_orbit_sizes": [len(o) for o in ORBITS[kind]],
            "orbit_representatives": REPS[kind],
            "monochromatic_triangles": mono,
        }

    assert len(CENTRE_CASES) == 72
    assert len(ALL_CASES) == 144
    assert c.cases() == CENTRE_CASES

    pin_mismatches = []
    card_mismatches = []
    witness_mismatches = []
    unique_unit_sets = set()
    for root, kind, pi, i0 in ALL_CASES:
        actual = c.build(root, (kind, pi, i0), 6)
        units = expected_units(root, kind, pi, i0)
        if actual.cl != units:
            pin_mismatches.append([root, kind, pi, i0])
        if actual.cards != expected_card_stream:
            card_mismatches.append([root, kind, pi, i0])
        expected_wits = [(a, tuple(OUTSIDE)) for a in A[1:7]]
        if actual.witnesses != expected_wits:
            witness_mismatches.append([root, kind, pi, i0])
        unique_unit_sets.add(frozenset(tuple(cl) for cl in actual.cl))
    assert not pin_mismatches
    assert not card_mismatches
    assert not witness_mismatches

    transfers = [transfer_receipt(root, kind, pi, i0)
                 for root in "UT" for kind in "UT" for pi in range(6)
                 for i0 in range(15)]

    nwit = {}
    for value in range(-17, 17):
        actual = c.build("U", CENTRE_CASES[0], value)
        nwit[str(value)] = [a for a, _ in actual.witnesses]
    assert nwit["0"] == []
    assert nwit["6"] == [2, 3, 4, 5, 6, 7]
    assert nwit["14"] == A[1:]
    assert nwit["15"] == A[1:]

    receipt = {
        "schema": "pb58c-independent-literal-audit/v1",
        "source_sha256": source_hashes,
        "independent_template_checks": template_checks,
        "perms_lexicographic_zero_based": [list(p) for p in PERMS],
        "counts": {
            "root_kinds": 2, "centre_kinds": 2, "palettes_per_kind": 6,
            "cases_per_root_kind": 72, "total_cases": 144,
            "unreduced_cases_including_both_root_kinds": 360,
            "unit_clauses_per_case_before_base_cards_witnesses": 295,
            "root_edge_units": 57, "root_template_units": 105,
            "case_red_and_nonred_link_units": 42,
            "case_outer_red_positive_units": 14,
            "case_outer_nonred_negative_units": 28,
            "case_internal_link_units": 91,
            "cardinality_calls": 403, "global_degree_cap_calls": 232,
            "support_cardinality_calls": 171,
            "support_atomic_lower_or_upper_bounds": 258,
            "witnesses_at_nwit6": 6, "witness_candidates_each": 43,
        },
        "all_144_actual_build_comparisons": {
            "pin_mismatches": pin_mismatches,
            "cardinality_input_mismatches": card_mismatches,
            "witness_input_mismatches": witness_mismatches,
            "distinct_unit_sets": len(unique_unit_sets),
            "exact_ordered_comparison": True,
        },
        "all_360_explicit_case_transfers_passed": True,
        "nwit_actual_centre_lists": nwit,
        "nwit_caveat": "No range validation: values >=14 saturate at fourteen witnesses; negative values use Python slicing and are not a countdown (notably -2 selects 13 centres). The production value 6 selects exactly 2..7.",
        "elapsed_wall_seconds": time.monotonic() - start,
        "solver_calls": 0,
    }
    (HERE / "literal_audit.json").write_text(json.dumps(receipt, indent=2) + "\n")
    with (HERE / "case_transfers.jsonl").open("w") as stream:
        for row in transfers:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    digest = hashlib.sha256((HERE / "case_transfers.jsonl").read_bytes()).hexdigest()
    summary = {k: receipt[k] for k in
               ("schema", "source_sha256", "counts", "all_144_actual_build_comparisons",
                "all_360_explicit_case_transfers_passed", "nwit_caveat",
                "elapsed_wall_seconds", "solver_calls")}
    summary["case_transfers_sha256"] = digest
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
