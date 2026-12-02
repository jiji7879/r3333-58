#!/usr/bin/env python3
"""Independent m7 reconstruction of the accepted unbranched 12-bank CNF.

Only the three attached modules are imported. No m2/m5/m6 encoder code and no
SAT solver is used here. The U/U0/root0 run must reproduce m6's accepted CNF
hash; other cases use the identical frozen implementation thereafter.
"""
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
ATTACH = Path(os.environ.get("K58_PB_ATTACHMENTS", REPO / "attachments/see-what-you-can-qcx4"))
ROOTS = {"U": (0, 1, 2), "T": (0, 1, 2, 4, 5, 6, 7, 9, 12)}
BRANCHES = tuple((k, r) for k in "UT" for r in ROOTS[k])
DC = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = frozenset((21, 22, 28, 31, 37, 38, 44, 47,
                   88, 91, 104, 107, 140, 143, 188, 191))
ATTACH_SHA = {
    "pb58c.py": "bf0b5afc47bbeac0e4eda416a987c1ca833c0113ad6e413b19331c2e71c1c56c",
    "pb58w.py": "410777edd1a82a380b50d597a694be3ff608fb10b99dbaae3e49d68a67b38c58",
    "pb58w_run.py": "7530d09ec588bb65d3b8fd9aac5d49a77528a4011e3740c2666c14350781db67",
}
BASE_SHA = "d67c7f23cc081ddfb6e1eb8f2d1f4a118a7d05058c37b27e9ee5b37d6edcfee1"
REFERENCE_SHA = "4d3e2864e67a10e1b7649230c4edd4b4ede1c089dfbf24d9a927ec7fa8678a9e"


def sha_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(8 << 20), b""):
            h.update(block)
    return h.hexdigest()


def template(kind):
    result = []
    for u in range(15):
        row = []
        for v in range(15):
            colour = DC[u ^ v]
            if kind == "T" and 16 * min(u, v) + max(u, v) in TRADE:
                colour = (0, 2, 1)[colour]
            row.append(colour)
        result.append(tuple(row))
    return tuple(result)


T = {k: template(k) for k in "UT"}


def formula_sha(f, stop=None, top=None):
    clauses = f.cl if stop is None else f.cl[:stop]
    top = f.top if top is None else top
    h = hashlib.sha256()
    h.update(f"p cnf {top} {len(clauses)}\n".encode("ascii"))
    for clause in clauses:
        h.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
    return h.hexdigest()


def write_cnf(f, path):
    path = Path(path).resolve()
    if HERE not in path.parents:
        raise RuntimeError("CNF output must stay in m7")
    if path.exists():
        raise RuntimeError(f"refusing to overwrite {path}")
    with path.open("xb") as stream:
        stream.write(f"p cnf {f.top} {len(f.cl)}\n".encode("ascii"))
        for clause in f.cl:
            stream.write((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
    actual = sha_file(path)
    assert actual == formula_sha(f)
    return actual


def add_bank(f, a, cells, kind, root, selector):
    """Emit one fixed identity-palette bank, guarded in the same clause order."""
    candidates = {}
    for i in range(15):
        if i != root:
            candidates[i] = tuple(cells[T[kind][root][i] + 1])
    outside = [v for cell in cells[1:] for v in cell]
    y = {}
    by_host = {v: [] for v in outside}
    for i, hosts in candidates.items():
        for v in hosts:
            lit = f.new()
            y[v, i] = lit
            by_host[v].append((i, lit))
            f.cl.append([-selector, -lit, f.e(a, v, 0)])
    for v in outside:
        entries = by_host[v]
        assert len(entries) in (4, 5)
        f.cl.append([-selector, -f.e(a, v, 0)] + [lit for _, lit in entries])
        for (_, x), (_, z) in itertools.combinations(entries, 2):
            f.cl.append([-selector, -x, -z])
    for i, hosts in candidates.items():
        row = [y[v, i] for v in hosts]
        f.cl.append([-selector] + row)
        for x, z in itertools.combinations(row, 2):
            f.cl.append([-selector, -x, -z])
    for i, j in itertools.combinations(range(15), 2):
        if root in (i, j):
            continue
        colour = T[kind][i][j] + 1
        for v in candidates[i]:
            for w in candidates[j]:
                if v != w:
                    f.cl.append([-selector, -y[v, i], -y[w, j], f.e(v, w, colour)])
    assert len(y) == 196


def add_witness(f, a, cells):
    selectors = {key: f.new() for key in BRANCHES}
    f.cl.append(list(selectors.values()))
    f.cl += [[-x, -z] for x, z in itertools.combinations(selectors.values(), 2)]
    before = len(f.cl)
    for kind, root in BRANCHES:
        add_bank(f, a, cells, kind, root, selectors[kind, root])
    assert f.top >= 12 + 12 * 196  # counts are checked exactly by the caller
    assert len(f.cl) - before == 12 * 19362
    return selectors


def build(rootkind, case):
    for name, expected in ATTACH_SHA.items():
        assert sha_file(ATTACH / name) == expected
    sys.path.insert(0, str(ATTACH))
    import pb58c
    assert all(tuple(map(tuple, pb58c.T15[k])) == T[k] for k in "UT")
    f = pb58c.build(rootkind, case, 0)
    base_ncl, base_top = len(f.cl), f.top
    base_sha = formula_sha(f)
    assert base_ncl == 445646
    if rootkind == "U" and case == ("U", 0, 0):
        assert base_sha == BASE_SHA
    cells = [list(range(1, 16)), list(range(16, 30)),
             list(range(30, 44)), list(range(44, 58))]
    additions = []
    for a in range(2, 8):
        ncl, top = len(f.cl), f.top
        add_witness(f, a, cells)
        added = {"centre": a, "added_vars": f.top - top,
                 "added_clauses": len(f.cl) - ncl}
        assert added["added_vars"] == 2364
        assert added["added_clauses"] == 232411
        additions.append(added)
    assert formula_sha(f, base_ncl, base_top) == base_sha
    final_sha = formula_sha(f)
    if rootkind == "U" and case == ("U", 0, 0):
        assert final_sha == REFERENCE_SHA, final_sha
    return f, {"base": {"vars": base_top, "clauses": base_ncl, "sha256": base_sha},
               "witness_additions": additions, "final_cnf_sha256": final_sha}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rootkind", choices="UT", default="U")
    parser.add_argument("--case", default="U,0,0")
    parser.add_argument("--cnf", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("do not disable reconstruction assertions")
    parts = args.case.split(",")
    assert len(parts) == 3 and parts[0] in "UT"
    case = parts[0], int(parts[1]), int(parts[2])
    start_wall, start_cpu = time.monotonic(), time.process_time()
    f, result = build(args.rootkind, case)
    if args.cnf is not None:
        assert write_cnf(f, args.cnf) == result["final_cnf_sha256"]
        result["cnf_file"] = str(args.cnf.resolve())
    result.update({
        "schema": "m7-independent-candidate12-reconstruction/v1",
        "rootkind": args.rootkind, "case_zero_based": case,
        "final_vars": f.top, "final_clauses": len(f.cl),
        "attached_sources_sha256": ATTACH_SHA,
        "builder_sha256": sha_file(HERE / "reconstruct_candidate12.py"),
        "branches": BRANCHES, "palette": "identity only; 12 local normalized banks",
        "reference_U_U0_root0_expected_sha256": REFERENCE_SHA,
        "reference_identity_required": args.rootkind == "U" and case == ("U", 0, 0),
        "solver_called": False, "status": "BUILT_NOT_SOLVED",
        "process_cpu_seconds": time.process_time() - start_cpu,
        "wall_seconds": time.monotonic() - start_wall,
        "maxrss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    })
    output = args.output.resolve()
    if HERE not in output.parents:
        raise RuntimeError("receipt output must stay in m7")
    if output.exists():
        raise RuntimeError(f"refusing to overwrite {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in
                      ("rootkind", "case_zero_based", "final_vars", "final_clauses",
                       "final_cnf_sha256", "reference_identity_required",
                       "process_cpu_seconds", "wall_seconds", "maxrss_kib")}, indent=2))


if __name__ == "__main__":
    main()
