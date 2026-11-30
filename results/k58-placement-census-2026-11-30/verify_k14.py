#!/usr/bin/env python3
"""Palette- and vertex-correct deletion/isomorphism regression test for K14.

The earlier version compared raw colour-labelled degree profiles before trying colour
permutations. That was unsound and has been replaced by direct edge-by-edge isomorphisms.
"""
import collections, itertools, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / '.ultramath/smx2h1nhy/m5/lib'))
import k58
BUNDLE = REPO / 'research/k58-row-00457a253b04/K58-row-handoff/catalogue'
cat15 = k58.load_catalogue(BUNDLE / 'r333_15.mc', 15)
cat14 = k58.load_catalogue(BUNDLE / 'r333_14.mc', 14)

def delete_vertex(M, d, n):
    keep = [x for x in range(n) if x != d]
    return [[M[a][b] for b in keep] for a in keep], keep

def iso_edge(A, B, n):
    pa = [collections.Counter(A[v][u] for u in range(n) if u != v) for v in range(n)]
    for pal in itertools.permutations((0, 1, 2)):
        bp = [[pal[B[i][j]] for j in range(n)] for i in range(n)]
        pb = [collections.Counter(bp[v][u] for u in range(n) if u != v) for v in range(n)]
        mapping, used = {}, set()
        def rec(v):
            if v == n:
                return True
            for w in range(n):
                if w in used or pb[w] != pa[v]:
                    continue
                if all(bp[w][mapping[u]] == A[v][u] for u in mapping):
                    mapping[v] = w
                    used.add(w)
                    if rec(v + 1):
                        return True
                    del mapping[v]
                    used.remove(w)
            return False
        if rec(0):
            return True
    return False

# Exact supplied isomorphism, checked on all 14 choose 2 edges.
source, keep = delete_vertex(cat15[0], 1, 15)
colour_map = {0: 1, 1: 2, 2: 0}
vertex_map = {0:10, 1:13, 2:8, 3:6, 4:0, 5:5, 6:3,
              7:4, 8:2, 9:7, 10:1, 11:12, 12:9, 13:11}
violations = []
for i, j in itertools.combinations(range(14), 2):
    if colour_map[source[i][j]] != cat14[23][vertex_map[i]][vertex_map[j]]:
        violations.append((i, j))
assert not violations
assert iso_edge(source, cat14[23], 14)

# Full falsification of the earlier deletion claim, not a proof of K14 completeness.
missing = []
for template, M in enumerate(cat15):
    for d in range(15):
        D, _ = delete_vertex(M, d, 15)
        if not any(iso_edge(D, T, 14) for T in cat14):
            missing.append((template, d))
assert not missing, missing
print(json.dumps({
    'supplied_map_entry': 23,
    'supplied_map_edge_pairs_checked': 91,
    'supplied_map_violations': 0,
    'supplied_map_isomorphism_verified': True,
    'deletions_tested': 30,
    'proper_isomorphism_missing_count': len(missing),
    'all_30_deletions_have_catalogued_isomorphs': True,
    'previous_K14_incompleteness_claim': 'RETRACTED',
    'K14_completeness_status': 'undetermined; only these 30 deletion consistency checks were run'
}, indent=2))
