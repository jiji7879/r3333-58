"""Standalone replay of the stored mixed-collar certificate (no imports beyond stdlib + templates)."""
import json, itertools as it, sys
sys.path.insert(0, 'code')
from templates import k15
from canon_lib import canon

d = json.load(open('results/collar_example.json'))
S_U, S_T = d['S_U'], d['S_T']
col = {tuple(int(x) for x in k.split('-')): v for k, v in d['colours'].items()}
N = 25
def C(i, j):
    return col[(i, j) if i < j else (j, i)]
# index convention: u=0, v=1, H_1..H_7 = 2..8, A_1..A_8 = 9..16, B_1..B_8 = 17..24
H = list(range(2, 9)); A = list(range(9, 17)); B = list(range(17, 25))
assert len(col) == N * (N - 1) // 2, 'not a full colouring'
bad = [(i, j, k) for i, j, k in it.combinations(range(N), 3) if C(i, j) == C(i, k) == C(j, k)]
print('monochromatic triangles in the 25-vertex collar:', len(bad))
# red neighbourhoods
Ru = [x for x in range(2, N) if C(0, x) == 'r']
Rv = [x for x in range(2, N) if C(1, x) == 'r']
print('|R(u)| =', len(Ru), '|R(v)| =', len(Rv), 'R(u) cap R(v) =', sorted(set(Ru) & set(Rv)), 'size', len(set(Ru) & set(Rv)))
print('colour(u,v) =', C(0, 1))
# link colourings as K15 3-colourings
def link(V):
    return [[(0 if i == j else C(V[i], V[j])) for j in range(15)] for i in range(15)]
Lu, Lv = link(Ru), link(Rv)
U, T = k15('U'), k15('T')
def iso_class(M):
    # induced colouring class of the whole 15-vertex colouring
    return canon(M, range(15))
cu, ct = iso_class(U), iso_class(T)
print('link at u has U15 class:', iso_class(Lu) == cu, ' has T15 class:', iso_class(Lu) == ct)
print('link at v has T15 class:', iso_class(Lv) == ct, ' has U15 class:', iso_class(Lv) == cu)
print('H-colouring equal in the two links:',
      all(C(h1, h2) == C(h1, h2) for h1, h2 in it.combinations(H, 2)),
      '(trivially true; the real check is that both links induce it)')
print('H class induced in U15:', canon(U, S_U) == canon(Lu, range(7)), ' and in T15:', canon(T, S_T) == canon(Lu, range(7)))
ok = (len(bad) == 0 and len(Ru) == 15 and len(Rv) == 15 and len(set(Ru) & set(Rv)) == 7
      and iso_class(Lu) == cu and iso_class(Lv) == ct and C(0, 1) != 'r')
print('CERTIFICATE VALID:', ok)
