#!/usr/bin/env python3
"""Independent m7 shared-role reconstruction; imports no m2/m5/m6 encoder."""
import argparse
import collections
import itertools
import json
from pathlib import Path
import resource
import sys
import time

import reconstruct_candidate12 as common

HERE = Path(__file__).resolve().parent
ROOTS = common.ROOTS
STATES = tuple((k, r) for k in "UT" for r in ROOTS[k])
PAIRS = tuple(itertools.combinations(range(15), 2))
T = common.T

# Position-pair gluing domains, independently recomputed from the root cells.
GLUE = {}
for i, j in PAIRS:
    domains = {}
    for k, r in STATES:
        di, dj = T[k][r][i] + 1, T[k][r][j] + 1
        domains.setdefault((di, dj), set()).add(k)
    GLUE[i, j] = {domain: {k: T[k][i][j] + 1 for k in kinds}
                  for domain, kinds in domains.items()}
EXPECTED_GLUE = sum((14 * 13 if di == dj else 14 * 14) * len(set(colours.values()))
                    for data in GLUE.values() for (di, dj), colours in data.items())
assert EXPECTED_GLUE == 141834


def add_witness(f, a, cells):
    outside = [v for cell in cells[1:] for v in cell]
    by_colour = {c: list(cells[c]) for c in (1, 2, 3)}
    root_colour = {v: c for c in (1, 2, 3) for v in by_colour[c]}
    before, old_top = len(f.cl), f.top
    sel = {state: f.new() for state in STATES}
    kind_u = f.new()
    y = {(v, i): f.new() for v in outside for i in range(15)}
    assert f.top - old_top == 643

    f.cl.append(list(sel.values()))
    f.cl += [[-x, -z] for x, z in itertools.combinations(sel.values(), 2)]
    for (k, r), s in sel.items():
        f.cl.append([-s, kind_u if k == "U" else -kind_u])

    for v in outside:
        active = f.e(a, v, 0)
        for i in range(15):
            f.cl.append([-y[v, i], active])
        f.cl.append([-active] + [y[v, i] for i in range(15)])
        f.cl += [[-y[v, i], -y[v, j]] for i, j in PAIRS]

    for i in range(15):
        roots = [sel[k, r] for k, r in STATES if r == i]
        f.cl.append([y[v, i] for v in outside] + roots)
        f.cl += [[-y[v, i], -y[w, i]] for v, w in itertools.combinations(outside, 2)]
        for k, r in STATES:
            if r == i:
                for v in outside:
                    f.cl.append([-sel[k, r], -y[v, i]])

    for v in outside:
        active = f.e(a, v, 0)
        q = root_colour[v]
        for k, r in STATES:
            support = [y[v, j] for j in range(15) if j != r and T[k][r][j] + 1 == q]
            assert len(support) in (4, 5)
            f.cl.append([-sel[k, r], -active] + support)

    glue_count = 0
    for (i, j), data in GLUE.items():
        for (di, dj), colours in sorted(data.items()):
            choices = ([(None, next(iter(colours.values())))]
                       if len(set(colours.values())) == 1 else sorted(colours.items()))
            for k, q in choices:
                guard = (-kind_u if k == "U" else kind_u) if k is not None else None
                for v in by_colour[di]:
                    for w in by_colour[dj]:
                        if v == w:
                            continue
                        clause = [-y[v, i], -y[w, j]]
                        if guard is not None:
                            clause.append(guard)
                        clause.append(f.e(v, w, q))
                        f.cl.append(clause)
                        glue_count += 1
    assert glue_count == EXPECTED_GLUE
    metadata = {"clauses": len(f.cl) - before, "variables": f.top - old_top,
                "glue": glue_count,
                "widths": dict(sorted(collections.Counter(map(len, f.cl[before:])).items()))}
    assert metadata["clauses"] == 160933
    return metadata


def build(rootkind, case):
    for name, expected in common.ATTACH_SHA.items():
        assert common.sha_file(common.ATTACH / name) == expected
    sys.path.insert(0, str(common.ATTACH))
    import pb58c
    assert case in pb58c.cases()
    assert all(tuple(map(tuple, pb58c.T15[k])) == T[k] for k in "UT")
    f = pb58c.build(rootkind, case, 0)
    base_top, base_ncl = f.top, len(f.cl)
    base_sha = common.formula_sha(f)
    assert base_ncl == 445646
    if rootkind == "U" and case == ("U", 0, 0):
        assert base_sha == common.BASE_SHA
    cells = [list(range(1, 16)), list(range(16, 30)),
             list(range(30, 44)), list(range(44, 58))]
    additions = []
    for a in range(2, 8):
        additions.append({"centre": a, **add_witness(f, a, cells)})
    assert common.formula_sha(f, base_ncl, base_top) == base_sha
    assert f.top == base_top + 6 * 643 == 162303
    assert len(f.cl) == 445646 + 6 * 160933 == 1411244
    return f, {"base": {"vars": base_top, "clauses": base_ncl, "sha256": base_sha},
               "witness_additions": additions, "final_cnf_sha256": common.formula_sha(f)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rootkind", choices="UT", default="U")
    parser.add_argument("--case", default="U,0,0")
    parser.add_argument("--expect-sha256")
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
    if args.expect_sha256:
        assert result["final_cnf_sha256"] == args.expect_sha256, result["final_cnf_sha256"]
    if args.cnf:
        assert common.write_cnf(f, args.cnf) == result["final_cnf_sha256"]
        result["cnf_file"] = str(args.cnf.resolve())
    result.update({"schema": "m7-independent-shared-role-reconstruction/v1",
                   "rootkind": args.rootkind, "case_zero_based": case,
                   "final_vars": f.top, "final_clauses": len(f.cl),
                   "attached_sources_sha256": common.ATTACH_SHA,
                   "builder_sha256": common.sha_file(HERE / "reconstruct_shared.py"),
                   "common_base_builder_sha256": common.sha_file(HERE / "reconstruct_candidate12.py"),
                   "states": STATES, "normalization": "identity palette + root-orbit representative",
                   "expected_sha256_argument": args.expect_sha256,
                   "solver_called": False, "status": "BUILT_NOT_SOLVED",
                   "process_cpu_seconds": time.process_time() - start_cpu,
                   "wall_seconds": time.monotonic() - start_wall,
                   "maxrss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
    output = args.output.resolve()
    if HERE not in output.parents:
        raise RuntimeError("receipt output must stay in m7")
    if output.exists():
        raise RuntimeError(f"refusing to overwrite {output}")
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in ("rootkind", "case_zero_based", "final_vars",
                      "final_clauses", "final_cnf_sha256", "process_cpu_seconds",
                      "wall_seconds", "maxrss_kib")}, indent=2))


if __name__ == "__main__":
    main()
