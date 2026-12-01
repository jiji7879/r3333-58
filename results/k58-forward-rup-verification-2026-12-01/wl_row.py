#!/usr/bin/env python3
"""1-dimensional Weisfeiler-Leman refinement of the sign-labelled
clause/variable incidence graph of a CNF.

Purpose (direction d6): if the 43 case-pin variables var(17,y,1) get pairwise
distinct stable colours, then every CNF automorphism fixes each pin variable
pointwise.  Case identity is *exactly* the sign vector on those 43 variables,
so no automorphism can map one case's exact target CNF onto another's.

The colour-refinement is only a *lower* bound on the automorphism group, but
distinct colours are a rigorous obstruction: an automorphism must preserve
stable colour classes.  So distinct colours => fixed pointwise => trivial
action on case identity, which is a proof, not a heuristic.
"""
import sys
from collections import defaultdict, Counter
from itertools import combinations

N = 58
EDGES = list(combinations(range(N), 2))
EIDX = {e: i for i, e in enumerate(EDGES)}
P = 4 * len(EDGES)


def idx(i, j):
    if i > j:
        i, j = j, i
    return i * (2 * N - i - 1) // 2 + (j - i - 1)


def var(i, j, c):
    return 4 * idx(i, j) + 1 + c


def edge_of(a):
    return (*EDGES[(a - 1) // 4], (a - 1) % 4)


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
    print(f"vars={nv} clauses={len(clauses)}")
    nc = len(clauses)
    # adjacency: node 0..nv-1 variables, nv..nv+nc-1 clauses
    adj = [[] for _ in range(nv + nc)]
    for j, cl in enumerate(clauses):
        cn = nv + j
        for lit in cl:
            v = abs(lit) - 1
            s = 1 if lit > 0 else -1
            adj[v].append((cn, s))
            adj[cn].append((v, s))
    colour = [0] * nv + [1] * nc
    kinds = 2
    print("round 0: kinds =", kinds)
    for rnd in range(1, 40):
        sig = [None] * (nv + nc)
        for node in range(nv + nc):
            c = colour[node]
            nb = sorted((s, colour[u]) for (u, s) in adj[node])
            sig[node] = (c, tuple(nb))
        table = {}
        newcol = [0] * (nv + nc)
        for node in range(nv + nc):
            t = sig[node]
            k = table.get(t)
            if k is None:
                k = len(table)
                table[t] = k
            newcol[node] = k
        if newcol == colour:
            print(f"round {rnd}: STABLE, kinds = {len(table)}")
            break
        colour = newcol
        print(f"round {rnd}: kinds = {len(table)}")
    # pin variables
    CLASS0 = list(range(1, 16))
    CLASS1 = list(range(16, 30))
    CLASS2 = list(range(30, 44))
    CLASS3 = list(range(44, 58))
    GUARD_VS = [17, 18, 19, 20]
    pins = [var(17, y, 1) for y in CLASS0 + CLASS2 + CLASS3]
    pc = [colour[v - 1] for v in pins]
    print("pin variables:", len(pins), "distinct stable colours:", len(set(pc)))
    dup = defaultdict(list)
    for v, c in zip(pins, pc):
        dup[c].append(v)
    collisions = {c: vs for c, vs in dup.items() if len(vs) > 1}
    for c, vs in collisions.items():
        print("  COLLISION colour", c, ":", [(v, edge_of(v)) for v in vs])
    # Guard variables are extra block variables, NOT edge variables: their ids
    # exceed P = 4*C(58,2) = 6612 and edge_of() would index past EDGES.
    guards = [11598 + 478 * (v - 17) for v in GUARD_VS]
    print("guard vars (block vars, not edges):",
          [(g, "guard" if g > P else "edge?!", colour[g - 1]) for g in guards])
    # all-variable classes summary
    varcol = defaultdict(int)
    for v in range(nv):
        varcol[colour[v]] += 1
    tot_classes = len(varcol)
    single = sum(1 for k, n in varcol.items() if n == 1)
    print(f"variable nodes: {nv}, distinct colours: {tot_classes}, singleton classes: {single}")
    print("max class size:", max(varcol.values()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
