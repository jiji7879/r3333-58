"""Final package: (A) the exact local criterion; (B) explicit mixed collars for every shared class."""
import itertools as it, collections, json, random
from templates import k15, trades
from canon_lib import canon
from collar import build_collar, complete, mono_triangles
U, T = k15('U'), k15('T')
cu, ct = {}, {}
for S in it.combinations(range(15), 7):
    cu.setdefault(canon(U, S), []).append(S)
    ct.setdefault(canon(T, S), []).append(S)
shared = sorted(set(cu) & set(ct)); Uonly = sorted(set(cu) - set(ct)); Tonly = sorted(set(ct) - set(cu))
print('U 7-classes', len(cu), 'T 7-classes', len(ct), 'shared', len(shared), 'U-only', len(Uonly))
print('U 7-subsets falling in the U-only classes:', sum(len(cu[c]) for c in Uonly), 'of 6435')
def vec(M, S):
    return tuple(sum(1 for i, j in it.combinations(S, 2) if M[i][j] == c) for c in range(3))
def degmult(M, S):
    return tuple(sorted(tuple(sorted(sum(M[x][y] == c for y in S if y != x) for c in range(3))) for x in S))
print('\n--- the two U-only 7-classes (7 vertices, 21 pairs, 3 colours) ---')
for c in Uonly:
    S = cu[c][0]
    print('  class word:', c)
    print('   U representative 7-set:', S, 'colour-count vector', vec(U, S),
          'number of U 7-subsets in class:', len(cu[c]))
    print('   colour-degree multiset:', collections.Counter(degmult(U, S)))
print('\n--- shared classes: counts and a mixed collar for each ---')
rng = random.Random(7)
cert = {}
for c in shared:
    S_U, S_T = cu[c][0], ct[c][0]
    r = build_collar(S_U, S_T)
    col, N, idxH, idxA, idxB = r
    assert not mono_triangles(col, N), 'forced mono triangle'
    full = complete(col, N, rng)
    assert full is not None and not mono_triangles(full, N)
    cert[tuple(c)] = dict(S_U=list(S_U), S_T=list(S_T),
                          colours={f'{i}-{j}': v for (i, j), v in sorted(full.items())})
    print('  shared class ok; U-rep', S_U, 'T-rep', S_T, 'colour counts in H',
          vec(U, S_U), 'nr U 7-subsets in class', len(cu[c]), 'nr T', len(ct[c]))
json.dump({'nU7': len(cu), 'nT7': len(ct), 'nshared': len(shared),
           'Uonly': [list(c) for c in Uonly],
           'Uonly_subsets': [list(cu[c][0]) for c in Uonly],
           'collars_built': len(cert)}, open('results/final_summary.json', 'w'), indent=1)
# one full explicit collar certificate
one = sorted(cert)[0]
ex = dict(cert[one]); ex['class'] = list(one)
json.dump(ex, open('results/collar_example.json', 'w'), indent=1)
print('\nwrote results/final_summary.json and results/collar_example.json')
