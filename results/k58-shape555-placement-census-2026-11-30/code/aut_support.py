"""Exhaustive colour-preserving automorphism census of the two certified K16 entries.

Purpose: replace the gap in the first written proof of "the twin group acts freely on the placement
set of every shape-555 case".

A placement psi is a good 3-colouring of K16 in the colours {0,2,3}.  By the certified K16
completeness result it is pi o phi_i o sigma^-1 for one of the two catalogue entries phi_i, a colour
permutation pi and a vertex permutation sigma.  The colour-preserving automorphism group of psi is

    Aut(psi) = sigma . Aut(phi_i) . sigma^-1 ,

so the *multiset of support sizes* of Aut(psi) does not depend on the placement at all: it is the
support-size multiset of Aut(phi_i).

This script enumerates Aut(phi_i) exhaustively for both entries (backtracking over vertex maps with
full consistency against already mapped vertices -- no truncation, no prefilter) and prints the
support-size distribution.  If every non-identity element of both groups has support >= 11, then no
non-identity permutation of support <= 10 fixes any placement.  A twin permutation permutes the
class-2 twins among themselves and the class-3 twins among themselves, so its support is at most
5 + 5 = 10.  Hence no non-identity twin permutation fixes a placement: the action is free and the
number of twin-orbits equals placements / |T| exactly.

Run: python3 -u aut_support.py   (writes aut_support.log)
"""
import collections
import json
import sys

import lib
import count as C


def aut_enum(phi, n=16):
    """All vertex permutations tau with phi(tau u, tau v) == phi(u,v) for every pair."""
    order = list(range(n))
    out = []

    def rec(t, tau):
        if t == n:
            out.append(tuple(tau))
            return
        u = order[t]
        for x in range(n):
            if x in tau:
                continue
            ok = True
            for v in range(t):
                w = order[v]
                if phi[(min(x, tau[w]), max(x, tau[w]))] != phi[(min(u, w), max(u, w))]:
                    ok = False
                    break
            if ok:
                tau.append(x)
                rec(t + 1, tau)
                tau.pop()

    rec(0, [])
    return out


def support(tau):
    return sum(1 for i, x in enumerate(tau) if i != x)


def main():
    log = open("aut_support.log", "w")

    def emit(*a):
        s = " ".join(str(x) for x in a)
        print(s, flush=True)
        log.write(s + "\n")

    ents = C.load_entries()
    emit("K16 entries decoded from", str(lib.CAT / "r333_16.mc"), "vertices=16 colours={0,1,2}")
    summary = {}
    for i, phi in enumerate(ents):
        gro = aut_enum(phi)
        # every element must really preserve all 120 edge colours
        for tau in gro:
            for (a, b), c in phi.items():
                assert phi[(min(tau[a], tau[b]), max(tau[a], tau[b]))] == c
        # and the enumeration must be exactly the embedding count computed independently in count.py
        assert len(gro) == C.count_embeddings({e: c for e, c in phi.items()}, phi)
        sup = collections.Counter(support(t) for t in gro)
        nid = sorted({s for s in sup if s > 0})
        emit(f"entry {i}: |Aut| = {len(gro)}; support sizes of non-identity elements = {nid}")
        emit(f"entry {i}: support histogram {dict(sorted(sup.items()))}")
        emit(f"entry {i}: min non-identity support = {min(nid)}")
        summary[f"entry{i}"] = {"aut_order": len(gro), "nonidentity_supports": nid,
                                "histogram": {str(k): v for k, v in sorted(sup.items())},
                                "min_nonidentity_support": min(nid)}
    twin_support_max = 5 + 5
    ok = all(summary[k]["min_nonidentity_support"] > twin_support_max for k in summary)
    emit("")
    emit("twin permutations permute class-2 twins among themselves and class-3 twins among themselves,")
    emit(f"so support(tau) <= 5 + 5 = {twin_support_max} for every twin permutation of N1(17).")
    emit(f"min non-identity support of either K16 class = "
         f"{min(summary[k]['min_nonidentity_support'] for k in summary)} > {twin_support_max}.")
    emit(f"therefore no non-identity twin permutation fixes a placement: free action = {ok}")
    json.dump({"summary": summary, "twin_support_max": twin_support_max, "free_action": ok},
              open("aut_support.json", "w"), indent=1)
    log.close()
    if not ok:
        sys.exit("free action argument failed -- investigate")


if __name__ == "__main__":
    main()
