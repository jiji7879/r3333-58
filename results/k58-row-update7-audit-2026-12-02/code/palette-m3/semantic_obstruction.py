#!/usr/bin/env python3
"""Exact arithmetic/graph-semantic obstruction to a colour-only fixed24 quotient.

Targeted CNF mode reads only to collect the 57 root units and the particular
negative binary root clauses used by the semantic witnesses.  It is not a full
palette audit of row regions, calls no solver, and writes no formula.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("K58_PALETTE_ROOT", HERE.parents[2])).resolve()
ULTRAMATH = REPO / ".ultramath"
MANIFEST = ULTRAMATH / "smx5jyx8o/m6/manifest_fixed24.json"
NEAR = ULTRAMATH / "smx5jyx8o/m1/evidence/1500_x18_case199.62.cnf"
NEAR_SHA = "648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e"
NON1 = (0, 2, 3)
EDGES = list(itertools.combinations(range(58), 2))
EDGE_INDEX = {edge: i for i, edge in enumerate(EDGES)}


def var(a: int, b: int, c: int) -> int:
    return 4 * EDGE_INDEX[tuple(sorted((a, b)))] + 1 + c


def root_colour(v: int) -> int:
    if 1 <= v <= 15:
        return 0
    if 16 <= v <= 29:
        return 1
    if 30 <= v <= 43:
        return 2
    if 44 <= v <= 57:
        return 3
    raise ValueError(v)


def root_vertex(c: int) -> int:
    return {0: 1, 1: 16, 2: 30, 3: 44}[c]


def permutations() -> list[tuple[int, int, int, int]]:
    answer = []
    for values in itertools.permutations(NON1):
        p = [0, 1, 0, 0]
        for old, new in zip(NON1, values):
            p[old] = new
        answer.append(tuple(p))
    assert len(answer) == 6 and all(p[1] == 1 for p in answer)
    return answer


PERMS = permutations()
IDENTITY = (0, 1, 2, 3)


def inverse(p: tuple[int, ...]) -> tuple[int, ...]:
    answer = [0] * 4
    for old, new in enumerate(p):
        answer[new] = old
    return tuple(answer)


def moved_root_witness(p: tuple[int, ...]) -> dict | None:
    for c in NON1:
        if p[c] != c:
            v = root_vertex(c)
            assert root_colour(v) == c
            return {
                "vertex": v,
                "old_colour": c,
                "new_colour": p[c],
                "root_positive_unit": var(0, v, c),
                "source_colour_for_same_target_literal": inverse(p)[c],
                "exact_one_negative_binary": [
                    -var(0, v, c), -var(0, v, inverse(p)[c])
                ],
            }
    return None


def canonical_guard(d: int, e: int, f: int) -> tuple[int, tuple[int, int, int], tuple[int, ...]]:
    if d == e:
        target = (0, 0, 2)
        matches = [p for p in PERMS if p[d] == 0 and p[f] == 2 and p[1] == 1]
    else:
        target = (0, 2, 3)
        matches = [p for p in PERMS if p[d] == 0 and p[e] == 2 and p[f] == 3 and p[1] == 1]
    assert len(matches) == 1, (d, e, f, matches)
    return (0 if d == e else 2, target, matches[0])


def canonical_clause(clause: list[int]) -> tuple[int, ...]:
    return tuple(sorted(clause, key=lambda lit: (abs(lit), lit < 0)))


def targeted_cnf_check(path: Path, witnesses: list[dict]) -> dict:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    assert digest.hexdigest() == NEAR_SHA, digest.hexdigest()

    expected_units = {var(0, v, root_colour(v)) for v in range(1, 58)}
    expected_pairs = {
        canonical_clause(w["exact_one_negative_binary"]) for w in witnesses
    }
    found_units: set[int] = set()
    found_pairs: set[tuple[int, ...]] = set()
    header = None
    with path.open() as stream:
        for line in stream:
            fields = line.split()
            if not fields or fields[0] in ("c", "p"):
                if fields and fields[0] == "p":
                    header = tuple(map(int, fields[2:4]))
                continue
            values = list(map(int, fields))
            assert values[-1] == 0
            clause = values[:-1]
            if len(clause) == 1 and clause[0] in expected_units:
                found_units.add(clause[0])
            elif len(clause) == 2:
                c = canonical_clause(clause)
                if c in expected_pairs:
                    found_pairs.add(c)
    assert header == (18029, 169794), header
    assert found_units == expected_units, sorted(expected_units - found_units)
    assert found_pairs == expected_pairs, sorted(expected_pairs - found_pairs)
    return {
        "path": str(path.relative_to(REPO)),
        "sha256": digest.hexdigest(),
        "variables": header[0],
        "clauses": header[1],
        "all_57_literal_root_units_present": True,
        "all_witness_exact_one_negative_binaries_present": True,
        "witness_binary_count": len(expected_pairs),
        "note": "Targeted collection only; no clause-region palette invariance claim.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--math-only", action="store_true")
    parser.add_argument("--near", type=Path, default=NEAR)
    args = parser.parse_args()

    manifest = json.loads(MANIFEST.read_text())
    assert manifest["near_base_sha256"] == NEAR_SHA
    assert manifest["scheme"] == "fixed24" and len(manifest["branches"]) == 24
    guards = {}
    retained_formula_indices = []
    for formula_index, branch in enumerate(manifest["branches"]):
        o = branch["orientation"]
        assert branch["kind"] in ("U", "T")
        key = o["index"]
        value = (o["d"], o["e"], o["f"])
        guards.setdefault(key, value)
        assert guards[key] == value
        assert (o["q"], o["p"], o["r"], o["d"], o["e"], o["f"])[:3] == (18, 16, 17)
        if key in (0, 2):
            retained_formula_indices.append(formula_index)
    assert len(guards) == 12
    assert retained_formula_indices == [0, 1, 4, 5]

    guard_rows = []
    for index, (d, e, f) in sorted(guards.items()):
        target_index, target, p = canonical_guard(d, e, f)
        witness = moved_root_witness(p)
        if (d, e, f) == target:
            assert p == IDENTITY and witness is None
        else:
            assert p != IDENTITY and witness is not None
        guard_rows.append({
            "source_guard": index,
            "source_def": [d, e, f],
            "canonical_guard": target_index,
            "canonical_def": list(target),
            "palette_old_to_new": list(p),
            "identity": p == IDENTITY,
            "root_obstruction": witness,
        })

    all_witnesses = []
    permutation_rows = []
    for p in PERMS:
        w = moved_root_witness(p)
        permutation_rows.append({"palette_old_to_new": list(p), "root_obstruction": w})
        if w is not None:
            all_witnesses.append(w)
    assert len(all_witnesses) == 5
    assert moved_root_witness(IDENTITY) is None

    # The proposed four-formula subset has one rainbow and one common-colour
    # guard, each in both template kinds.  Every omitted guard requires a
    # nonidentity recolouring, which a root witness sends out of the near base.
    assert sum(row["identity"] for row in guard_rows) == 2
    assert sum(not row["identity"] for row in guard_rows) == 10
    for family in (0, 2):
        assert sum(row["canonical_guard"] == family for row in guard_rows) == 6

    result = {
        "status": "PASS: pure colour-only model transfer is obstructed",
        "row_sha256": "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71",
        "near_base_sha256": NEAR_SHA,
        "nonroot_colours_zero_based": list(NON1),
        "fixed_colour": 1,
        "candidate_retained_formula_indices_zero_based": retained_formula_indices,
        "candidate_retained_guards": {
            "common": {"guard": 0, "def": [0, 0, 2]},
            "rainbow": {"guard": 2, "def": [0, 2, 3]},
        },
        "guard_orbit_rows": guard_rows,
        "all_palette_permutations": permutation_rows,
        "negative_control": "The identity has no moved root pin; all five nonidentity permutations do.",
        "semantic_conclusion": (
            "For every actual near model G and each nonidentity p, the p-recolouring "
            "violates the indicated frozen root unit and exact-one semantics. Thus G "
            "is not transferred to a near model. This obstructs the proposed symmetry "
            "argument even if the near formula is UNSAT; it is not a SAT existence claim."
        ),
        "scope": (
            "No full-row palette audit, no CNF generation, no solver, no SAT/UNSAT claim, "
            "and no proof that an unrelated four-formula cover is mathematically impossible."
        ),
    }
    if not args.math_only:
        result["targeted_near_cnf_check"] = targeted_cnf_check(args.near, all_witnesses)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
