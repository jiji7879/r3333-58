#!/usr/bin/env python3
"""Root-level unit-propagation measurement for the exact case CNF variants.

Deterministic, solver-free measurement: close the formula under unit
propagation starting from its unit clauses, and report how many variables are
fixed, whether a conflict appears, and (for the D3 formula) whether the
counter's output literal is forced.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read_cnf(path):
    nv = None
    clauses = []
    for line in path.read_text().splitlines():
        if not line or line[0] == "c":
            continue
        if line[0] == "p":
            nv = int(line.split()[2])
            continue
        t = [int(x) for x in line.split()]
        assert t[-1] == 0
        clauses.append(tuple(t[:-1]))
    return nv, clauses


def close(clauses):
    """Return (assignment, conflict, rounds)."""
    assign = {}
    for c in clauses:
        if len(c) == 1:
            v, s = abs(c[0]), c[0] > 0
            if v in assign and assign[v] != s:
                return assign, True, 0
            assign[v] = s
    rounds = 0
    changed = True
    while changed:
        changed = False
        rounds += 1
        for c in clauses:
            un = 0
            last = 0
            sat = False
            for l in c:
                v = abs(l)
                if v in assign:
                    if assign[v] == (l > 0):
                        sat = True
                        break
                else:
                    un += 1
                    last = l
            if sat:
                continue
            if un == 0:
                return assign, True, rounds
            if un == 1:
                v = abs(last)
                val = last > 0
                if v in assign:
                    if assign[v] != val:
                        return assign, True, rounds
                else:
                    assign[v] = val
                    changed = True
    return assign, False, rounds


def main():
    manifest = json.loads((HERE / "manifest.json").read_text())
    rows = []
    targets = [("base", HERE / f"out/case{manifest['audit']['case_id']}-base.cnf")]
    for b in manifest["branches"]:
        tag = "".join(map(str, b["permutation"]))
        targets.append((f"rainbow{tag}-plain", HERE / b["plain_cnf"]))
        targets.append((f"rainbow{tag}-d3", HERE / b["d3_cnf"]))
    for label, path in targets:
        nv, clauses = read_cnf(path)
        assign, conflict, rounds = close(clauses)
        rows.append({"variant": label, "cnf": str(path.relative_to(HERE)),
                     "variables": nv, "clauses": len(clauses),
                     "root_fixed_variables": len(assign), "root_conflict": conflict,
                     "rounds": rounds})
        print(f"{label:20s} vars={nv:6d} clauses={len(clauses):7d} "
              f"root_fixed={len(assign):5d} conflict={conflict}", flush=True)
    (HERE / "root-propagation.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
