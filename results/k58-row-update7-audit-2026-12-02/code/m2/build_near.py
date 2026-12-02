#!/usr/bin/env python3
"""Independently build parent 1500 / F18 / level-2 cube 199.62.

The only semantic inputs are the frozen DIMACS row, the published case enumerator
conventions, and the selected record in 1500_x18.open.json.  No solver result in
that JSON is used.  The sequential-counter implementation is exhaustively
projection-tested on small instances below.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
from pathlib import Path

N = 58
EDGES = list(itertools.combinations(range(N), 2))
EINDEX = {e: i for i, e in enumerate(EDGES)}
P = 4 * len(EDGES)
CLASS0 = tuple(range(1, 16))
CLASS2 = tuple(range(30, 44))
CLASS3 = tuple(range(44, 58))
SPEC2, TWIN2 = tuple(range(30, 35)), tuple(range(35, 44))
SPEC3, TWIN3 = tuple(range(44, 49)), tuple(range(49, 58))
GUARDS = (11598, 12076, 12554, 13032)
EXPECTED_ROW_SHA = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def var(a: int, b: int, colour: int) -> int:
    """DIMACS variable for the assertion that edge a,b has colour c (c=0..3)."""
    e = (a, b) if a < b else (b, a)
    return 4 * EINDEX[e] + colour + 1


def parse_cnf(path: Path):
    raw = path.read_bytes()
    text = raw.decode("ascii")
    clauses = []
    header = None
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("c"):
            continue
        if s.startswith("p"):
            fields = s.split()
            assert fields[:2] == ["p", "cnf"] and len(fields) == 4
            header = (int(fields[2]), int(fields[3]))
            continue
        lits = [int(x) for x in s.split()]
        assert lits and lits[-1] == 0 and all(x != 0 for x in lits[:-1])
        clauses.append(tuple(lits[:-1]))
    assert header is not None and header[1] == len(clauses)
    assert all(abs(x) <= header[0] for c in clauses for x in c)
    return raw, header, clauses


def positive_edge_pins(clauses):
    pins = {}
    for c in clauses:
        if len(c) == 1 and 0 < c[0] <= P:
            edge = EDGES[(c[0] - 1) // 4]
            colour = (c[0] - 1) % 4
            assert edge not in pins
            pins[edge] = colour
    return pins


def canonical_support(spec, tail, size):
    # Special vertices are fixed; the interchangeable tail is a pure symmetric
    # orbit, so exactly one representative is needed for each number of specials.
    for j in range(min(size, len(spec)) + 1):
        for chosen in itertools.combinations(spec, j):
            yield tuple(sorted(chosen + tail[:size-j]))


def enumerate_parents(clauses):
    pins = positive_edge_pins(clauses)
    for shape, ka, kc, kd in (("555", 5, 5, 5), ("455", 4, 5, 5),
                              ("545", 5, 4, 5), ("554", 5, 5, 4)):
        free_a = [a for a in itertools.combinations(CLASS0, ka)
                  if all(pins.get(e) != 1 for e in itertools.combinations(a, 2))]
        for a in free_a:
            for c in canonical_support(SPEC2, TWIN2, kc):
                for d in canonical_support(SPEC3, TWIN3, kd):
                    yield shape, a, c, d


def sinz_at_most(xs, k, first_aux):
    """Return a Sinz sequential-counter CNF and the first unused variable.

    s[i][j] intuitively means that at least j+1 inputs among x[0..i] are true.
    This implementation is independently tested against all small assignments.
    """
    assert 0 < k < len(xs)
    top = first_aux - 1
    s = [[top + i*k + j + 1 for j in range(k)] for i in range(len(xs)-1)]
    top += (len(xs)-1)*k
    out = [[-xs[0], s[0][0]]]
    out += [[-s[0][j]] for j in range(1, k)]
    for i in range(1, len(xs)-1):
        out += [[-xs[i], s[i][0]], [-s[i-1][0], s[i][0]]]
        for j in range(1, k):
            out += [[-xs[i], -s[i-1][j-1], s[i][j]],
                    [-s[i-1][j], s[i][j]]]
        out.append([-xs[i], -s[i-1][k-1]])
    out.append([-xs[-1], -s[-1][k-1]])
    return [tuple(c) for c in out], top


def satisfies(clauses, values):
    return all(any(values.get(abs(l), False) == (l > 0) for l in c) for c in clauses)


def selftest_counter():
    checked = 0
    for n, k in ((3, 1), (4, 2), (5, 2), (5, 3), (6, 2)):
        xs = tuple(range(1, n+1))
        clauses, top = sinz_at_most(xs, k, n+1)
        aux = tuple(range(n+1, top+1))
        assert len(aux) <= 15
        for bits in itertools.product((False, True), repeat=n):
            base = dict(zip(xs, bits))
            possible = False
            for abits in itertools.product((False, True), repeat=len(aux)):
                values = base | dict(zip(aux, abits))
                if satisfies(clauses, values):
                    possible = True
                    break
            assert possible == (sum(bits) <= k), (n, k, bits)
            checked += 1
    return checked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--row", type=Path, required=True)
    ap.add_argument("--open-json", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--manifest", type=Path, required=True)
    args = ap.parse_args()

    raw, (base_top, declared), base = parse_cnf(args.row)
    assert sha256_bytes(raw) == EXPECTED_ROW_SHA
    assert (base_top, declared) == (17847, 169339)
    parents = list(enumerate_parents(base))
    assert len(parents) == 125248
    case = parents[1500]
    # Independently reconstructed parent 1500.
    assert case == ("555", (1, 3, 6, 7, 12), (32, 34, 35, 36, 37),
                    (44, 45, 47, 48, 49)), case
    z = tuple(sorted(case[1] + case[2] + case[3]))
    assert z == (1, 3, 6, 7, 12, 32, 34, 35, 36, 37, 44, 45, 47, 48, 49)
    # Include the class-1 root 0 when reporting Z17; it is not an input to
    # at_most because the class-1 colour of (0,18) is already fixed by the row.
    z17_with_root = (0,) + z

    records = json.loads(args.open_json.read_text())
    assert len(records) == 154
    selected = [r for r in records if r["key"] == "199.62"]
    assert len(selected) == 1
    rec = selected[0]
    assert rec["A"] == [1, 3, 6, 7, 12]
    assert rec["C"] == [32, 35, 36, 37]
    assert rec["D"] == [44, 45, 46, 47, 48]
    x18_support = {0, *rec["A"], *rec["C"], *rec["D"]}
    z16_with_root = {0, 1, 3, 6, 7, 12, 30, 31, 32, 33, 34, 44, 45, 46, 47, 48}
    assert len(x18_support & set(z17_with_root)) == rec["shared_with_17"] == 14
    assert len(x18_support & z16_with_root) == rec["shared_with_16"] == 12
    assert len(set(z17_with_root) | z16_with_root) == 20

    parents_units = list(GUARDS)
    for cls, chosen in ((CLASS0, case[1]), (CLASS2, case[2]), (CLASS3, case[3])):
        chosen = set(chosen)
        parents_units += [var(17, y, 1) if y in chosen else -var(17, y, 1) for y in cls]
    assert len(parents_units) == 47

    # This is the level-2 cube: exactly one signed colour-1 literal for every
    # edge from 18 to a vertex outside class 1.  It is not a 50-literal
    # positive/negative placement formula from any earlier branch.
    cube = []
    for cls, chosen in ((CLASS0, rec["A"]), (CLASS2, rec["C"]), (CLASS3, rec["D"])):
        chosen = set(chosen)
        assert chosen <= set(cls)
        cube += [var(18, y, 1) if y in chosen else -var(18, y, 1) for y in cls]
    assert len(cube) == 43 and len(set(map(abs, cube))) == 43
    assert sum(l > 0 for l in cube) == 14

    counter_lits = [var(18, v, 1) for v in z]
    counter, top = sinz_at_most(counter_lits, 13, base_top+1)
    assert top == base_top + (len(z)-1)*13 == 18029
    assert len(counter) == 365
    auxiliaries = {abs(l) for c in counter for l in c} - set(counter_lits)
    assert auxiliaries == set(range(base_top+1, top+1))
    expected = base + [(u,) for u in parents_units] + counter + [(l,) for l in cube]
    assert len(expected) == len(base) + len(parents_units) + len(counter) + len(cube) == 169794

    lines = ["p cnf %d %d" % (top, len(expected))]
    lines += [" ".join(map(str, c)) + " 0" for c in expected]
    output = ("\n".join(lines) + "\n").encode("ascii")
    args.output.write_bytes(output)

    # Reparse the artifact independently of the in-memory clause list.
    got_raw, got_header, got_clauses = parse_cnf(args.output)
    assert got_header == (18029, 169794)
    assert got_clauses == expected
    assert got_raw == output
    assert got_raw.split(b"\n", 1)[1].startswith(raw.split(b"\n", 1)[1])
    counter_inputs = set(counter_lits)
    assert len(counter_inputs) == len(z) == 15
    assert all(abs(l) <= top for c in got_clauses for l in c)

    checks = selftest_counter()
    manifest = {
        "status": "FORMULA_ONLY_NO_SOLVER_VERDICT",
        "row_path": str(args.row),
        "row_sha256": EXPECTED_ROW_SHA,
        "row_variables": base_top,
        "row_clauses": declared,
        "parent_index_zero_based": 1500,
        "parent_case": {"shape": case[0], "A": list(case[1]), "C": list(case[2]), "D": list(case[3])},
        "parent_units": parents_units,
        "z17_nonroot": list(z),
        "z17_with_root": list(z17_with_root),
        "z16_with_root": sorted(z16_with_root),
        "z16_union_z17_size": 20,
        "x": 18,
        "open_record_key": rec["key"],
        "A": rec["A"], "C": rec["C"], "D": rec["D"],
        "shared_with_17": 14,
        "shared_with_16": 12,
        "cube_literals": cube,
        "cube_positive_count": 14,
        "cube_literal_count": 43,
        "counter": {"encoding": "Sinz sequential", "inputs": counter_lits,
                    "at_most": 13, "clause_count": len(counter),
                    "auxiliary_first": base_top+1, "auxiliary_last": top,
                    "small_assignment_projection_checks": checks},
        "formula_path": str(args.output),
        "formula_sha256": sha256_bytes(output),
        "formula_variables": top,
        "formula_clauses": len(expected),
        "base_clauses": declared,
        "parent_unit_clauses": len(parents_units),
        "counter_clauses": len(counter),
        "cube_unit_clauses": len(cube),
        "note": "at most 13 non-root Z17 neighbours plus fixed root colour gives the F18 <=14 meaning; this artifact alone is not F18 coverage or a parent proof"
    }
    args.manifest.write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k: manifest[k] for k in (
        "status", "parent_case", "z17_nonroot", "shared_with_17", "shared_with_16",
        "formula_sha256", "formula_variables", "formula_clauses")}, indent=2))
    print("counter projection assignments checked:", checks)

if __name__ == "__main__":
    main()
