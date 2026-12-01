#!/usr/bin/env python3
"""Exact small-model checks for the aggregate overlap consequence of Lemma D.

This checks finite models only; it is not a proof or an exclusion at K58.
"""
from itertools import combinations, product
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[3]
MODELS = ROOT / 'results/k58-five-copies-2026-11-30/work'
summary = {}

for name in ('model_40p.json', 'model_41d.json'):
    raw = (MODELS / name).read_bytes()
    input_sha256 = hashlib.sha256(raw).hexdigest()
    doc = json.loads(raw)
    n = doc['n']
    E = {tuple(sorted(e)): c for e, c in doc['colouring']}
    assert len(E) == n * (n - 1) // 2
    assert set(E) == set(combinations(range(n), 2))
    assert set(E.values()) <= set(range(4))
    for tri in combinations(range(n), 3):
        colours = [E[edge] for edge in combinations(tri, 2)]
        assert not colours[0] == colours[1] == colours[2], (name, tri)
    N = {(v, c): frozenset(w for w in range(n) if w != v
                          and E[tuple(sorted((v, w)))] == c)
         for v in range(n) for c in range(4)}
    checked = {1: 0, 2: 0, 3: 0}
    min_slack = {1: None, 2: None, 3: None}
    tight = {1: [], 2: [], 3: []}
    max_sum_overlap = {1: -1, 2: -1, 3: -1}
    for x in range(n):
        for c in range(4):
            base = N[x, c]
            for k in (1, 2, 3):
                for ds in combinations(tuple(d for d in range(4) if d != c), k):
                    for ps in product(*(sorted(N[x, d]) for d in ds)):
                        overlaps = tuple(len(N[p, c] & base) for p in ps)
                        # Nontruncating aggregate form:
                        # n+5k+sum overlaps <= 49+|Z_x|+sum deg_c(p_i).
                        lhs = n + 5*k + sum(overlaps)
                        rhs = 49 + len(base) + sum(len(N[p, c]) for p in ps)
                        assert lhs <= rhs, (name, x, c, ds, ps, lhs, rhs)
                        slack = rhs-lhs
                        if min_slack[k] is None or slack < min_slack[k]:
                            min_slack[k] = slack
                            tight[k] = [(x, c, ds, ps, overlaps, len(base),
                                         tuple(len(N[p,c]) for p in ps))]
                        elif slack == min_slack[k] and len(tight[k]) < 5:
                            tight[k].append((x, c, ds, ps, overlaps, len(base),
                                             tuple(len(N[p,c]) for p in ps)))
                        checked[k] += 1
                        max_sum_overlap[k] = max(max_sum_overlap[k], sum(overlaps))
    summary[name] = {'n': n, 'input_sha256': input_sha256, 'checked': checked,
                     'minimum_nontruncating_slack': min_slack,
                     'minimum_slack_examples': tight,
                     'maximum_sum_overlap': max_sum_overlap}
    print(name, json.dumps(summary[name], indent=2))

total_checked = sum(sum(entry['checked'].values()) for entry in summary.values())
assert total_checked == 400100, total_checked
summary['total_checked'] = total_checked

# Delimitation of the same cardinality method at K58.  These are abstract set
# examples, NOT colourings and NOT K58 existence claims.
boundary = {}
base = frozenset(range(13))
partners = [base | frozenset(range(13 + 3*i, 16 + 3*i)) for i in range(2)]
assert len(base) == 13
assert all(len(z) == 16 and len(z & base) == 13 for z in partners)
assert len(base.union(*partners)) == 19  # D_2 at K58, with equality.
assert 26 + 9 + 5*2 == len(base) + sum(len(z) for z in partners)  # 45 = 45.
boundary['pair_overlap13_base13'] = {
    'base_size': len(base), 'partner_sizes': [len(z) for z in partners],
    'overlaps': [len(z & base) for z in partners],
    'union_size': len(base.union(*partners)), 'D2_lower_bound': 19}
base = frozenset(range(12))
partners = [base | frozenset(range(12 + 4*i, 16 + 4*i)) for i in range(3)]
assert len(base) == 12
assert all(len(z) == 16 and len(z & base) == 12 for z in partners)
assert len(base.union(*partners)) == 24  # D_3 at K58, with equality.
assert 36 + 9 + 5*3 == len(base) + sum(len(z) for z in partners)  # 60 = 60.
boundary['triple_overlap12_base12'] = {
    'base_size': len(base), 'partner_sizes': [len(z) for z in partners],
    'overlaps': [len(z & base) for z in partners],
    'union_size': len(base.union(*partners)), 'D3_lower_bound': 24}
summary['abstract_cardinality_boundary_NOT_colourings'] = boundary

Path('work/overlap-aggregate-small-models.json').write_text(
    json.dumps(summary, indent=2, sort_keys=True) + '\n')
print(f'PASS: all {total_checked} aggregate inequalities on both exact good colourings')
print('PASS: both abstract next-threshold sets meet the corresponding K58 D bound with equality')
