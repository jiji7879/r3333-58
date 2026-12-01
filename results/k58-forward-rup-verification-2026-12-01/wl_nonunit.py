#!/usr/bin/env python3
"""1-WL on the *non-unit* part of a CNF.

Rigorous use (direction d6): let A(case) = row.nonunit U row.units U casepins.
Any clause-set isomorphism sigma between two exact parent targets maps non-unit
clauses to non-unit clauses (sigma preserves clause size), so sigma is an
automorphism of row.nonunit.  If 1-WL on row.nonunit is discrete then
sigma = identity on every variable, hence the two unit sets are equal and the
two cases coincide.  So discrete non-unit WL => no two distinct parents are
isomorphic.
"""
import sys
from collections import Counter
from itertools import combinations

N = 58
EDGES = list(combinations(range(N), 2))


def var(i, j, c):
    if i > j:
        i, j = j, i
    e = i * (2 * N - i - 1) // 2 + (j - i - 1)
    return 4 * e + 1 + c


def main(path):
    nv = None
    clauses = []
    with open(path) as f:
        for line in f:
            if not line or line[0] in "c\n":
                continue
            if line[0] == "p":
                nv = int(line.split()[2])
                continue
            t = [int(x) for x in line.split()]
            assert t[-1] == 0
            clauses.append(tuple(t[:-1]))
    units = [c for c in clauses if len(c) == 1]
    nonunit = [c for c in clauses if len(c) > 1]
    print(f"vars={nv} clauses={len(clauses)} units={len(units)} nonunit={len(nonunit)}")
    nc = len(nonunit)
    used = sorted({abs(l) - 1 for c in nonunit for l in c})
    remap = {v: i for i, v in enumerate(used)}
    nvu = len(used)
    print(f"variables occurring in non-unit clauses: {nvu}")
    nodes = nvu + nc
    adj = [[] for _ in range(nodes)]
    for j, cl in enumerate(nonunit):
        cn = nvu + j
        for lit in cl:
            v = remap[abs(lit) - 1]
            s = 1 if lit > 0 else -1
            adj[v].append((cn, s))
            adj[cn].append((v, s))
    colour = [0] * nvu + [1] * nc
    rnd = 0
    while True:
        rnd += 1
        table = {}
        newcol = [0] * nodes
        for node in range(nodes):
            c = colour[node]
            nb = sorted((s, colour[u]) for (u, s) in adj[node])
            t = (c, tuple(nb))
            k = table.setdefault(t, len(table))
            newcol[node] = k
        print(f"round {rnd}: kinds={len(table)} nodes={nodes}")
        if newcol == colour or len(table) == nodes:
            colour = newcol
            break
        colour = newcol
    counts = Counter(colour)
    discrete = len(set(colour)) == nodes
    print("DISCRETE" if discrete else "NOT DISCRETE", "classes:", len(set(colour)), "nodes:", nodes)
    # pin colours
    CLASS0 = list(range(1, 16))
    CLASS2 = list(range(30, 44))
    CLASS3 = list(range(44, 58))
    pins = [var(17, y, 1) for y in CLASS0 + CLASS2 + CLASS3]
    missing = [p for p in pins if (p - 1) not in remap]
    print("pins absent from non-unit part:", len(missing))
    # The non-unit part is NOT discrete in general; what matters for parent
    # isomorphism is that every case-pin variable is alone in its class.
    pin_singleton = sum(1 for p in pins if counts[colour[remap[p - 1]]] == 1)
    print(f"case-pin variables in singleton non-unit classes: {pin_singleton} of {len(pins)}")
    print("non-unit discrete:", discrete, "| all pins rigid:", pin_singleton == len(pins))
    return 0 if pin_singleton == len(pins) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
