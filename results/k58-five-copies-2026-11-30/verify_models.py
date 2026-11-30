#!/usr/bin/env python3
import collections
import itertools
import json
from pathlib import Path

PKG = Path(__file__).resolve().parent
WORK = PKG / 'work'
NAMES = ['model_21.json', 'model_24.json', 'model_27.json', 'model_30.json',
         'model_33.json', 'model_36.json', 'model_39.json', 'model_39p.json',
         'model_40p.json', 'model_41d.json']
Z = set(range(16))
Q = set(range(16, 21))

for name in NAMES:
    doc = json.loads((WORK / name).read_text())
    n = doc['n']
    edges = {tuple(sorted(e)): c for e, c in doc['colouring']}
    assert len(edges) == n * (n - 1) // 2
    assert set(edges) == set(itertools.combinations(range(n), 2))
    assert set(edges.values()) <= {0, 1, 2, 3}
    for triangle in itertools.combinations(range(n), 3):
        colours = [edges[tuple(sorted(e))] for e in itertools.combinations(triangle, 2)]
        assert colours[0] != colours[1] or colours[1] != colours[2], (name, triangle)
    for q in Q:
        neighbours = {u for u in range(n) if u != q and edges[tuple(sorted((q, u)))] == 1}
        assert neighbours == Z, (name, q, neighbours)
    twins = [v for v in range(n)
             if {u for u in range(n) if u != v and edges[tuple(sorted((v, u)))] == 1} == Z]
    print(f'{name}: PASS n={n}, edges={len(edges)}, triangles=0, exact_Z_copies={twins}')

classes = json.loads((WORK / 'classes16.json').read_text())
assert classes == {'splits_per_graph': {'387': 72}, 'classes': 2, 'total_splits': 72}
print('K16 exhaustive split/quotient record: PASS, 72 colourings in 2 classes')

V = range(5)
E = list(itertools.combinations(V, 2))
TRI = list(itertools.combinations(V, 3))

def alpha(col, c):
    best = 1
    for r in range(2, 6):
        for S in itertools.combinations(V, r):
            if all(col[tuple(sorted(e))] != c for e in itertools.combinations(S, 2)):
                best = r
    return best

stats = collections.Counter()
good = 0
for values in itertools.product(range(3), repeat=10):
    col = dict(zip(E, values))
    if any(col[tuple(sorted((a, b)))] == col[tuple(sorted((a, c)))] ==
           col[tuple(sorted((b, c)))] for a, b, c in TRI):
        continue
    good += 1
    stats[tuple(alpha(col, c) for c in range(3))] += 1
assert good == 17136 and len(stats) == 16 and min(map(sum, stats)) == 8
assert {k: v for k, v in stats.items() if sum(k) == 8} == {(2, 3, 3): 120, (3, 2, 3): 120, (3, 3, 2): 120}
print(f'K5 census: PASS, {good} colourings, {len(stats)} independence tuples, minimum sum=8')
print(json.dumps({'status': 'PASS', 'models': 10, 'largest_order': 41,
                  'K16_classes': 2, 'K5_min_sum_alpha': 8}, indent=2))
