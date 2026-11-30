"""K14/K15 cross-consistency, independent of the placement code.

(a) Verify the supplied K14 witness: deleting vertex 1 of r333_15.mc entry 0 and
    applying the supplied vertex/colour maps gives r333_14.mc entry 23, checked
    on all 91 edges, and confirmed again by the general isomorphism test.
(b) For all 2 x 15 = 30 one-vertex deletions of the K15 catalogue, find the K14
    class it is isomorphic to (a deletion of a good 3-colouring of K_15 is a good
    3-colouring of K_14: each colour degree drops by at most one, so stays <= 5,
    and the three sum to 13).
(c) Confirm the 115 K14 entries are pairwise non-isomorphic.
"""
import json
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE / 'lib'))
import cgraph
import mc

CAT = REPO / 'research/k58-row-00457a253b04/K58-row-handoff' / 'catalogue'


def delete_vertex(M, d, n):
    keep = [x for x in range(n) if x != d]
    return [[M[a][b] for b in keep] for a in keep]


def main():
    cat15 = mc.load(CAT / 'r333_15.mc', 15)
    cat14 = mc.load(CAT / 'r333_14.mc', 14)
    cg15 = [cgraph.CG.from_matrix(m) for m in cat15]
    cg14 = [cgraph.CG.from_matrix(m) for m in cat14]
    for g in cg15:
        assert g.good(maxdeg=5)
    for g in cg14:
        assert g.good(maxdeg=5)

    out = {}

    # (a) the supplied witness map
    src = delete_vertex(cat15[0], 1, 15)
    cmap = {0: 1, 1: 2, 2: 0}
    vmap = {0: 10, 1: 13, 2: 8, 3: 6, 4: 0, 5: 5, 6: 3,
            7: 4, 8: 2, 9: 7, 10: 1, 11: 12, 12: 9, 13: 11}
    bad = [(i, j) for i, j in combinations(range(14), 2)
           if cmap[src[i][j]] != cat14[23][vmap[i]][vmap[j]]]
    iso_check = cgraph.iso(cgraph.CG.from_matrix(src), cg14[23])
    out['supplied_entry23_witness'] = {
        'deleted': {'template': 0, 'vertex': 1},
        'target_entry_0based': 23,
        'edges_checked': 14 * 13 // 2,
        'violations': bad,
        'iso_test_agrees': iso_check is not None,
        'verified': not bad and iso_check is not None,
    }

    # (b) all 30 deletions
    deletions = []
    for t, M in enumerate(cat15):
        for d in range(15):
            D = cgraph.CG.from_matrix(delete_vertex(M, d, 15))
            assert D.good(maxdeg=5), ('deletion is not a good 3-colouring', t, d)
            hit = None
            for idx, r in enumerate(cg14):
                got = cgraph.iso(D, r)
                if got is not None:
                    sigma, pi = got
                    ok = all(pi[D.colour(a, b)] == r.colour(sigma[a], sigma[b])
                             for a, b in combinations(range(14), 2))
                    hit = {'entry': idx, 'sigma': list(sigma), 'pi': list(pi),
                           'edges_verified': ok}
                    break
            deletions.append({'template': t, 'deleted_vertex': d, 'found': hit})
    out['deletions'] = {
        'total': len(deletions),
        'all_found': all(x['found'] is not None for x in deletions),
        'all_maps_verified': all(x['found'] and x['found']['edges_verified'] for x in deletions),
        'detail': deletions,
    }

    # (c) pairwise non-isomorphism of the K14 entries
    reps, k = cgraph.classes(cg14)
    out['k14_entries_pairwise_noniso'] = (k == len(cg14))
    out['k14_entries'] = len(cg14)
    out['k14_classes'] = k
    reps15, k15 = cgraph.classes(cg15)
    out['k15_entries'] = len(cg15)
    out['k15_classes'] = k15

    (HERE / 'work' / 'k14_k15_consistency.json').write_text(
        json.dumps(out, indent=2) + '\n')
    print(json.dumps({k2: out[k2] for k2 in
                      ('supplied_entry23_witness', 'k14_entries', 'k14_classes',
                       'k14_entries_pairwise_noniso', 'k15_entries', 'k15_classes')},
                     indent=2)[:1200])
    print('deletions:', out['deletions']['total'],
          'all_found:', out['deletions']['all_found'],
          'all_maps_verified:', out['deletions']['all_maps_verified'])
    print('deletion targets:', sorted({x['found']['entry'] for x in deletions if x['found']}))
    return 0 if (out['supplied_entry23_witness']['verified']
                 and out['deletions']['all_found']
                 and out['deletions']['all_maps_verified']
                 and out['k14_entries_pairwise_noniso']) else 1


if __name__ == '__main__':
    sys.exit(main())
