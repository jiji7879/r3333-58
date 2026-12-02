#!/usr/bin/env python3
"""Independently build parent 1500 / x=18 / level-2 case 0.0.

No import of the supplied near_split/near_copy/sender_cases code is used here.
The source is the frozen row CNF plus the explicitly stated enumeration and the
record in 1500_x18.open.json.  --compare checks the separately generated
attachment export byte-for-byte.
"""
import argparse
import hashlib
import itertools
import os
import json
from pathlib import Path

EXPECTED_ROW_SHA256 = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
EDGES = list(itertools.combinations(range(58), 2))
EDGE_INDEX = {edge: i for i, edge in enumerate(EDGES)}
CLASS0 = list(range(1, 16))
CLASS2 = list(range(30, 44))
CLASS3 = list(range(44, 58))
GUARDS = [11598, 12076, 12554, 13032]  # vertices 17,18,19,20


def var(a, b, colour):
    lo, hi = sorted((a, b))
    return 4 * EDGE_INDEX[(lo, hi)] + 1 + colour


def read_dimacs(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED_ROW_SHA256
    text = raw.decode("ascii")
    lines = [line for line in text.splitlines() if line.strip()]
    header = lines[0].split()
    assert header[:2] == ["p", "cnf"] and len(header) == 4
    nvars, nclauses = map(int, header[2:])
    clauses = []
    units = {}
    for line in lines[1:]:
        fields = [int(x) for x in line.split()]
        assert fields and fields[-1] == 0 and 0 not in fields[:-1]
        clause = fields[:-1]
        assert all(1 <= abs(lit) <= nvars for lit in clause)
        clauses.append(clause)
        if len(clause) == 1:
            lit = clause[0]
            if abs(lit) in units:
                assert units[abs(lit)] == lit
            units[abs(lit)] = lit
    assert len(clauses) == nclauses
    return raw, lines, nvars, nclauses, clauses, units


def parent_cases(original_units):
    # A positive original unit selects the colour of a pinned edge.  Only the
    # 4*C(58,2) edge-colour variables participate in this enumeration.
    pinned = {}
    for edge in EDGES:
        for colour in range(4):
            lit = original_units.get(var(*edge, colour))
            if lit is not None and lit > 0:
                assert edge not in pinned
                pinned[edge] = colour
    special2, twins2 = list(range(30, 35)), list(range(35, 44))
    special3, twins3 = list(range(44, 49)), list(range(49, 58))

    def free_class0(size):
        for subset in itertools.combinations(CLASS0, size):
            if all(pinned.get(tuple(sorted(edge))) != 1
                   for edge in itertools.combinations(subset, 2)):
                yield subset

    def first_come(special, twins, size):
        for nspecial in range(min(size, 5) + 1):
            for subset in itertools.combinations(special, nspecial):
                yield subset + tuple(twins[:size-nspecial])

    specs = (("555", (5, 5, 5)), ("455", (4, 5, 5)),
             ("545", (5, 4, 5)), ("554", (5, 5, 4)))
    for shape, (na, nc, nd) in specs:
        for a in free_class0(na):
            for c in first_come(special2, twins2, nc):
                for d in first_come(special3, twins3, nd):
                    yield shape, a, c, d


def sequential_at_most(inputs, k, top):
    """Return Sinz's at-most-k encoding in the attachment's clause order."""
    assert 1 <= k < len(inputs)
    n = len(inputs)
    s = [[top + i*k + j + 1 for j in range(k)] for i in range(n-1)]
    top += (n-1)*k
    clauses = [[-inputs[0], s[0][0]]]
    clauses += [[-s[0][j]] for j in range(1, k)]
    for i in range(1, n-1):
        clauses += [[-inputs[i], s[i][0]], [-s[i-1][0], s[i][0]]]
        for j in range(1, k):
            clauses += [[-inputs[i], -s[i-1][j-1], s[i][j]],
                        [-s[i-1][j], s[i][j]]]
        clauses.append([-inputs[i], -s[i-1][k-1]])
    clauses.append([-inputs[-1], -s[-1][k-1]])
    return clauses, top


def signed_neighbourhood(x, cls, selected):
    selected = set(selected)
    return [var(x, y, 1) if y in selected else -var(x, y, 1) for y in cls]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="far-0.0.cnf")
    ap.add_argument("--compare")
    args = ap.parse_args()
    root = Path(os.environ.get("K58_REPO_ROOT", Path(__file__).resolve().parents[3])).resolve()
    row = root / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
    record_path = root / ".scratch/k58-row-update-7/K58-row-update-7/1500_x18.open.json"
    raw, lines, nvars, nclauses, clauses, original_units = read_dimacs(row)
    cases = list(parent_cases(original_units))
    assert len(cases) == 125248
    case = cases[1500]
    expected_parent = ("555", (1, 3, 6, 7, 12),
                       (32, 34, 35, 36, 37), (44, 45, 47, 48, 49))
    assert case == expected_parent, case
    records = json.loads(record_path.read_text())
    assert len(records) == 154
    matches = [r for r in records if r["key"] == "0.0"]
    assert len(matches) == 1
    record = matches[0]
    a, c, d = tuple(record["A"]), tuple(record["C"]), tuple(record["D"])
    assert (a, c, d) == ((1, 3, 5, 8, 10), (38, 39, 40, 41), (50, 51, 52, 53, 54))
    assert (record["shared_with_17"], record["shared_with_16"]) == (3, 3)

    parent_units = list(GUARDS)
    for cls, chosen in ((CLASS0, case[1]), (CLASS2, case[2]), (CLASS3, case[3])):
        parent_units += signed_neighbourhood(17, cls, chosen)
    assert len(parent_units) == 47 and len(set(parent_units)) == 47
    z = sorted(set(case[1]) | set(case[2]) | set(case[3]))
    assert len(z) == 15
    counter_inputs = [var(18, vertex, 1) for vertex in z]
    counter, top = sequential_at_most(counter_inputs, 13, nvars)
    assert top == 18029 and len(counter) == 365
    cube = (signed_neighbourhood(18, CLASS0, a) +
            signed_neighbourhood(18, CLASS2, c) +
            signed_neighbourhood(18, CLASS3, d))
    assert len(cube) == 43 and len(set(cube)) == 43
    assert not (set(parent_units) & set(cube))
    assert all(abs(lit) <= nvars for lit in parent_units + cube)
    assert all(17847 < abs(lit) <= top for cl in counter for lit in cl
               if abs(lit) not in set(counter_inputs))

    body = "\n".join(lines[1:]) + "\n"
    output_text = (f"p cnf {top} {nclauses + len(parent_units) + len(counter) + len(cube)}\n" +
                   body +
                   "".join(f"{lit} 0\n" for lit in parent_units) +
                   "".join(" ".join(map(str, cl)) + " 0\n" for cl in counter) +
                   "".join(f"{lit} 0\n" for lit in cube))
    output = Path(args.output)
    output.write_text(output_text)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    comparison = None
    if args.compare:
        other = Path(args.compare).read_bytes()
        comparison = {"path": str(args.compare), "byte_equal": other == output.read_bytes(),
                      "sha256": hashlib.sha256(other).hexdigest(), "bytes": len(other)}
        assert other == output.read_bytes()
    identity = {
        "target": "frozen row + parent case 1500 + x=18 at-most-13-on-Z17 counter + far cube 0.0",
        "row_path": str(row), "row_sha256": EXPECTED_ROW_SHA256,
        "row_variables": nvars, "row_clauses": nclauses,
        "parent_case_index_zero_based": 1500, "parent_case": case,
        "parent_units": parent_units, "Z17_sorted": z,
        "counter_semantics": "at most 13 true among colour-1 edges (18,z), z in Z17_sorted; with edge (18,0), total intersection is at most 14",
        "counter_inputs": counter_inputs, "counter_clauses": len(counter),
        "auxiliary_range": [nvars+1, top],
        "cube_key": "0.0", "A": a, "C": c, "D": d, "cube_units": cube,
        "formula_variables": top, "formula_clauses": nclauses + len(parent_units) + len(counter) + len(cube),
        "formula_bytes": output.stat().st_size, "formula_sha256": digest,
        "comparison": comparison,
    }
    Path("identity.json").write_text(json.dumps(identity, indent=2) + "\n")
    print(json.dumps(identity, indent=2))


if __name__ == "__main__":
    main()
