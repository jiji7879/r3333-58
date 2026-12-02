#!/usr/bin/env python3
"""Independent semantic gate for the proposed fixed24 non-1-colour quotient.

No solver is used. This reconstructs the exact near base and exhibits, for all
five nonidentity permutations of colours 0,2,3 (colour 1 fixed), a three-clause
reason that B and pi(B) have no common host assignment. Pure palette recolouring
therefore cannot transfer a near model to another fixed24 representative.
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
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
ROW_SHA = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
NEAR_SHA = "648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e"
EDGES = list(itertools.combinations(range(58), 2))
EI = {edge: i for i, edge in enumerate(EDGES)}
NON1 = (0, 2, 3)  # Exactly forced_core.py's zero-based colour coordinates.
ROOT_CLASS = {v: 0 for v in range(1, 16)}
ROOT_CLASS.update({v: 1 for v in range(16, 30)})
ROOT_CLASS.update({v: 2 for v in range(30, 44)})
ROOT_CLASS.update({v: 3 for v in range(44, 58)})
A = list(range(1, 16))
C = list(range(30, 44))
D = list(range(44, 58))
GUARDS = (11598, 12076, 12554, 13032)
PARENT = ((1, 3, 6, 7, 12), (32, 34, 35, 36, 37), (44, 45, 47, 48, 49))
CUBE = ((1, 3, 6, 7, 12), (32, 35, 36, 37), (44, 45, 46, 47, 48))


def var(a: int, b: int, c: int) -> int:
    return 4 * EI[min(a, b), max(a, b)] + 1 + c


def clause_key(clause: list[int]) -> tuple[int, ...]:
    return tuple(sorted(clause, key=lambda lit: (abs(lit), lit < 0)))


def read_row() -> tuple[list[str], list[list[int]]]:
    raw = ROW.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ROW_SHA
    lines = raw.decode().splitlines()
    assert lines[0] == "p cnf 17847 169339"
    clauses = [[int(x) for x in line.split()[:-1]] for line in lines[1:] if line]
    assert len(clauses) == 169339 and all(line.endswith(" 0") for line in lines[1:] if line)
    return lines[1:], clauses


def sinz_at_most(xs: list[int], k: int, oldtop: int) -> tuple[list[list[int]], int]:
    """Direct prefix-state construction; returns clauses and new maximum variable."""
    assert 0 < k < len(xs)
    s = [[oldtop + 1 + i * k + j for j in range(k)] for i in range(len(xs) - 1)]
    out = [[-xs[0], s[0][0]]] + [[-s[0][j]] for j in range(1, k)]
    for i in range(1, len(xs) - 1):
        out.extend(([-xs[i], s[i][0]], [-s[i - 1][0], s[i][0]]))
        for j in range(1, k):
            out.extend(([-xs[i], -s[i - 1][j - 1], s[i][j]],
                        [-s[i - 1][j], s[i][j]]))
        out.append([-xs[i], -s[i - 1][k - 1]])
    out.append([-xs[-1], -s[-1][k - 1]])
    return out, oldtop + (len(xs) - 1) * k


def additions() -> tuple[list[list[int]], list[list[int]], list[list[int]], int]:
    parent = [[g] for g in GUARDS]
    for vertices, chosen in zip((A, C, D), PARENT):
        for v in vertices:
            parent.append([var(17, v, 1) if v in chosen else -var(17, v, 1)])
    assert len(parent) == 47
    support = sorted(set().union(*(set(x) for x in PARENT)))
    counter, top = sinz_at_most([var(18, v, 1) for v in support], 13, 17847)
    assert top == 18029 and len(counter) == 365
    cube = []
    for vertices, chosen in zip((A, C, D), CUBE):
        for v in vertices:
            cube.append([var(18, v, 1) if v in chosen else -var(18, v, 1)])
    assert len(cube) == 43
    return parent, counter, cube, top


def near_text(row_body: list[str], extra: list[list[int]]) -> str:
    return ("p cnf 18029 169794\n" + "\n".join(row_body) + "\n" +
            "".join(" ".join(map(str, clause)) + " 0\n" for clause in extra))


def map_lit(lit: int, palette: dict[int, int]) -> int:
    v = abs(lit)
    if v <= 4 * len(EDGES):
        edge_index, colour = divmod(v - 1, 4)
        a, b = EDGES[edge_index]
        mapped = var(a, b, palette[colour])
        return mapped if lit > 0 else -mapped
    return lit  # Auxiliary/support variables are not host-edge palette variables.


def audit() -> dict:
    body, row = read_row()
    parent, counter, pins, top = additions()
    extra = parent + counter + pins
    text = near_text(body, extra)
    near_sha = hashlib.sha256(text.encode()).hexdigest()
    assert near_sha == NEAR_SHA

    # Read-only comparison with the accepted emitted representative. The base
    # is an exact clause-line prefix; no filtered/reduced formula is emitted.
    prior_path = REPO / ".ultramath/smx5jyx8o/m6/near199_62_fixed00_U.cnf"
    prior_raw = prior_path.read_bytes()
    prior_sha = hashlib.sha256(prior_raw).hexdigest()
    assert prior_sha == "cdbf4f28f95a3a374d513aeff46d11f94c3d40c1cea0148170f8884ab023f93f"
    prior_lines = prior_raw.decode().splitlines()
    assert prior_lines[0] == "p cnf 18629 350111" and len(prior_lines) == 350112
    base_lines = text.splitlines()
    assert prior_lines[1:169795] == base_lines[1:]
    assert prior_lines[169795:169797] == [f"{var(18, 16, 0)} 0", f"{var(18, 17, 0)} 0"]
    fresh_seen = set()
    for line in prior_lines[169797:]:
        clause = [int(x) for x in line.split()[:-1]]
        for lit in clause:
            v = abs(lit)
            assert v <= 4 * len(EDGES) or 18030 <= v <= 18629
            if v >= 18030:
                fresh_seen.add(v)
    assert fresh_seen == set(range(18030, 18630))
    assert len(prior_lines[169797:]) == 180315

    manifest_path = REPO / ".ultramath/smx5jyx8o/m6/manifest_fixed24.json"
    manifest_raw = manifest_path.read_bytes()
    manifest = json.loads(manifest_raw)
    assert hashlib.sha256(manifest_raw).hexdigest() == "98719cdbfee0af367cc475695d5833b5b280cd77b85e8174d1934b6304ace4b9"
    assert manifest["near_base_sha256"] == near_sha and len(manifest["branches"]) == 24
    orientations = {}
    for branch in manifest["branches"]:
        o = branch["orientation"]
        orientations[o["index"]] = (o["d"], o["e"], o["f"])
        assert branch["hosts"] == 40 and branch["map_first"] == 18030
        assert branch["map_last"] == 18629 and branch["top"] == 18629
        assert branch["total_clauses"] == 350111
        assert branch["kind"] in ("U", "T")
    assert len(orientations) == 12
    palettes = []
    for values in itertools.permutations(NON1):
        p = {0: 0, 1: 1, 2: 2, 3: 3}
        p.update(dict(zip(NON1, values)))
        palettes.append(p)
    inverse_guard = {triple: index for index, triple in orientations.items()}
    def orbit(index):
        return sorted({inverse_guard[tuple(p[c] for c in orientations[index])] for p in palettes})
    rainbow_orbit = orbit(2)
    equal_orbit = orbit(0)
    assert len(rainbow_orbit) == len(equal_orbit) == 6
    assert set(rainbow_orbit).isdisjoint(equal_orbit)
    assert set(rainbow_orbit + equal_orbit) == set(range(12))

    units = {c[0] for c in row if len(c) == 1}
    clause_set = {clause_key(c) for c in row}

    # Every root edge has its class colour fixed positively. All other colours
    # on that edge are excluded by the row's exact-one binary clauses.
    for v, colour in ROOT_CLASS.items():
        positive = var(0, v, colour)
        assert positive in units
        for other in range(4):
            if other != colour:
                assert clause_key([-positive, -var(0, v, other)]) in clause_set

    # The entire appended near suffix is colour-1-only on host edges and is
    # therefore fixed literal-by-literal by every permutation tested here.
    perms = []
    for values in itertools.permutations(NON1):
        palette = {0: 0, 1: 1, 2: 2, 3: 3}
        palette.update(dict(zip(NON1, values)))
        assert all(map_lit(c[0], palette) == c[0] for c in parent + pins)
        assert all(all(map_lit(lit, palette) == lit for lit in c) for c in counter)
        perms.append(palette)

    failures = []
    for palette in perms:
        moved = [c for c in NON1 if palette[c] != c]
        witnesses = []
        for v, colour in ROOT_CLASS.items():
            if palette[colour] == colour:
                continue
            original = var(0, v, colour)
            image = map_lit(original, palette)
            binary = [-original, -image]
            assert original in units and image not in units
            assert clause_key(binary) in clause_set
            witnesses.append({
                "root_vertex": v,
                "root_class_colour": colour,
                "B_positive_unit": [original],
                "piB_positive_unit": [image],
                "B_exact_one_binary": binary,
                "reason": "B entails original; pi(B) entails image; B's binary entails not both",
            })
        if not moved:
            assert not witnesses
        else:
            assert witnesses
            w = witnesses[0]
            c = w["root_class_colour"]
            assert [d for d in range(4) if d == c and d == palette[c]] == []
        failures.append({
            "palette_zero_based": palette,
            "identity": not moved,
            "moved_non1_colours": moved,
            "broken_root_edges": len(witnesses),
            "first_core": witnesses[0] if witnesses else None,
            "all_cores_checked": len(witnesses),
        })
    assert sum(x["identity"] for x in failures) == 1
    assert all(x["broken_root_edges"] > 0 for x in failures if not x["identity"])

    # Guard 3 -> proposed rainbow guard 2 under swap(2,3): orientations map,
    # but the unchanged base still rejects the pure recolouring.
    swap23 = {0: 0, 1: 1, 2: 3, 3: 2}
    source_units = [var(18, 16, 0), var(18, 17, 3)]  # guard 3: d=0,e=3,f=2
    target_units = [var(18, 16, 0), var(18, 17, 2)]  # guard 2: d=0,e=2,f=3
    assert [map_lit(x, swap23) for x in source_units] == target_units
    assert var(0, 30, 2) in units and var(0, 30, 3) not in units

    return {
        "verdict": "STOP: pure non-1-colour permutation does not preserve near-base host models",
        "colour_convention": "zero-based CNF colours; NON1=(0,2,3), distinguished colour 1 fixed",
        "row_sha256": ROW_SHA,
        "near_base_sha256": near_sha,
        "near_base_variables": top,
        "near_base_clauses": 169339 + len(extra),
        "prior_accepted_fixed00_U": {
            "path": str(prior_path.relative_to(REPO)),
            "sha256": prior_sha,
            "variables": 18629,
            "clauses": len(prior_lines) - 1,
            "exact_near_clause_line_prefix": 169794,
            "orientation_units": [[var(18, 16, 0)], [var(18, 17, 0)]],
            "gadget_clauses_after_orientation": 180315,
            "fresh_variables_seen_exactly": [18030, 18629],
        },
        "abstract_guard_orbits_not_a_near_cover": {
            "manifest_sha256": hashlib.sha256(manifest_raw).hexdigest(),
            "rainbow_representative_guard": 2,
            "rainbow_orbit_guards": rainbow_orbit,
            "equal_colour_representative_guard": 0,
            "equal_colour_orbit_guards": equal_orbit,
            "conditional_retained_manifest_branch_indices": [0, 1, 4, 5],
            "conditional_retained_guard_kind_pairs": [[0, "U"], [0, "T"], [2, "U"], [2, "T"]],
            "all_manifest_branches_have": {
                "eligible_hosts": 40,
                "fresh_variables": [18030, 18629],
                "variables": 18629,
                "clauses": 350111,
            },
            "emitted_by_this_script": False,
        },
        "near_suffix": {"parent_units": len(parent), "sinz_clauses": len(counter), "cube_units": len(pins)},
        "root_positive_units_checked": len(ROOT_CLASS),
        "root_exact_one_binaries_checked": 3 * len(ROOT_CLASS),
        "near_suffix_literal_fixed_for_all_six_permutations": True,
        "permutations": failures,
        "omitted_guard_comparison": {
            "source_guard": 3,
            "target_guard": 2,
            "permutation": "swap colours 2 and 3; fix 0 and 1",
            "source_orientation_units": [[x] for x in source_units],
            "mapped_equals_target_orientation_units": [[x] for x in target_units],
            "unrepaired_base_core": {
                "B_unit": [var(0, 30, 2)],
                "piB_unit": [var(0, 30, 3)],
                "B_binary": [-var(0, 30, 2), -var(0, 30, 3)],
            },
            "template_kind": "irrelevant to obstruction; same for U and T",
        },
        "scope": [
            "This does not assert that the near base is SAT or UNSAT.",
            "This does not rule out an unrelated proof of a reduced cover.",
            "It rules out the proposed pure-palette model-transfer justification, including fresh-auxiliary re-extension.",
            "No reduced representative CNF was generated and no solver was run.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = json.dumps(audit(), indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.write_text(result)
    print(result, end="")


if __name__ == "__main__":
    main()
