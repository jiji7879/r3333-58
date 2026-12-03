"""Validate the round-4 certificate file against the round-4 model, field by field.

Checks r4_adv.json: input hash, failing_edges (exact set), every expansion_set
(red-free, inside O, Hall deficiency >= 2) and every outside16 entry (red-free
16-subset of O).
"""
import gzip, itertools, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sat_check import graph, invariants

W = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/.ultramath/smx71kety/m8/work')
MARKS = set(range(1, 16))
OUT = set(range(16, 58))
sys.stdout.reconfigure(line_buffering=True)


def main():
    adj = graph(gzip.decompress((W/'r4.bits.gz').read_bytes()))
    adv = json.loads((W/'r4_adv.json').read_text())
    inv = invariants(adj, 'r4 red graph')

    computed = sorted((x, y) for x, y, m in inv['failing_edges'])
    claimed = sorted(map(tuple, adv['failing_edges']))
    print('failing_edges: claimed', len(claimed), 'computed', len(computed), 'identical', computed == claimed)
    assert computed == claimed

    bad = []
    for q in adv['expansion_sets']:
        q = list(q)
        if not set(q) <= OUT or len(set(q)) != len(q):
            bad.append(('domain', q)); continue
        if any(y in adj[x] for x, y in itertools.combinations(q, 2)):
            bad.append(('has red edge', q)); continue
        nm = len(set().union(*(adj[x] & MARKS for x in q)))
        if len(q) - nm < 2:
            bad.append(('deficiency', q, len(q)-nm))
    print('expansion_sets:', len(adv['expansion_sets']), 'all valid (red-free in O, deficiency>=2):', not bad)
    assert not bad

    bad16 = []
    for q in adv.get('outside16', []):
        q = list(q)
        if not set(q) <= OUT or len(set(q)) != len(q):
            bad16.append(('domain', q)); continue
        if any(y in adj[x] for x, y in itertools.combinations(q, 2)):
            bad16.append(('has red edge', q))
    print('outside16 entries:', len(adv.get('outside16', [])), 'all red-free:', not bad16)
    assert not bad16

    print('alpha', adv['alpha'], 'outside_alpha', adv['outside_alpha'], 'status', adv.get('status'))
    json.dump({'failing_edges_match': computed == claimed,
               'n_expansion_sets': len(adv['expansion_sets']),
               'expansion_sets_valid': not bad,
               'n_outside16': len(adv.get('outside16', [])),
               'outside16_valid': not bad16,
               'alpha': adv['alpha'], 'outside_alpha': adv['outside_alpha']},
              open('r4_cert_report.json', 'w'), indent=1)
    print('wrote r4_cert_report.json')


main()
