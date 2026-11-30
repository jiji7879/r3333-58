#!/usr/bin/env python3
import collections
import importlib.util
import json
from itertools import zip_longest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'results/k58-shape555-placement-census-2026-11-30'
CODE = HERE / 'code'

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

lib = load('shape555_lib', CODE / 'lib.py')
original = load('original_sender_cases', ROOT / 'research/k58-row-00457a253b04/K58-row-update-3/tools/sender_cases.py')

rows = [json.loads(line) for line in (CODE / 'count555.jsonl').read_text().splitlines()]
assert len(rows) == 1024
assert [r['case'] for r in rows] == list(range(1024, 2048))
assert sum(r['placements'] for r in rows) == 251444
assert min(r['placements'] for r in rows) == 1
assert max(r['placements'] for r in rows) == 86400
assert all(r['placements'] % r['twin_order'] == 0 for r in rows)
assert all(r['orbits_at_least'] == r['placements'] // r['twin_order'] for r in rows)
assert sum(r['orbits_at_least'] for r in rows) == 1120
hist = collections.Counter(r['orbits_at_least'] for r in rows)
assert dict(hist) == {1: 960, 2: 41, 3: 16, 4: 6, 6: 1}
assert all(r['pins'] == r['core_pins'] + sum(r['twins']) for r in rows)
expected_singletons = [k for start in (1882, 1914, 1946, 1978, 2010, 2042) for k in range(start, start + 6)]
assert [r['case'] for r in rows if r['placements'] == 1] == expected_singletons

copies = [json.loads(line) for line in (CODE / 'copy_split.jsonl').read_text().splitlines()]
assert len(copies) == len(rows)
by_case = {r['case']: r for r in rows}
for r in copies:
    assert r['total'] == sum(r['per_entry']) == by_case[r['case']]['placements']
only_copy = {r['case'] for r in copies if r['per_entry'][1] and not r['per_entry'][0]}
mixed = {r['case'] for r in copies if all(r['per_entry'])}
only_other = {r['case'] for r in copies if r['per_entry'][0] and not r['per_entry'][1]}
assert (len(only_copy), len(mixed), len(only_other)) == (960, 64, 0)
assert only_copy == {r['case'] for r in rows if r['orbits_at_least'] == 1}
assert mixed == {r['case'] for r in rows if r['orbits_at_least'] > 1}

window = [json.loads(line) for line in (CODE / 'crosscheck_1024_1124.jsonl').read_text().splitlines()]
notwins = json.loads((CODE / 'crosscheck_notwins.json').read_text())
assert collections.Counter(r['status'] for r in window) == {'agree': 96, 'cap': 4}
assert {r['case'] for r in window if r['status'] == 'cap'} == {1024, 1025, 1029, 1120}
assert len(notwins) == 36 and all(r['status'] == 'agree' for r in notwins)
assert all(r['dfs'] == r['exact'] for r in window + notwins if r['status'] == 'agree')

support = json.loads((CODE / 'aut_support.json').read_text())
assert support['free_action'] is True and support['twin_support_max'] == 10
assert support['summary']['entry0']['aut_order'] == 160
assert support['summary']['entry0']['nonidentity_supports'] == [12, 15, 16]
assert support['summary']['entry1']['aut_order'] == 32
assert support['summary']['entry1']['nonidentity_supports'] == [12, 16]
assert len(json.loads((CODE / 'orbit_check.json').read_text())) == 14
assert all(r['agree'] for r in json.loads((CODE / 'orbit_check.json').read_text()))

pos1 = lib.load_pos()
_, _, pos2 = original.load(lib.CAPPED)
assert pos1 == pos2
case_count = 0
for case_count, (a, b) in enumerate(zip_longest(lib.cases(pos1), original.cases(pos2)), 1):
    assert a == b, case_count
    assert lib.case_units(a) == original.units(b), case_count
assert case_count == 125248
assert all(len(lib.case_units(a)) == 47 for a in lib.cases(pos1))

neg = lib.neg_units()
assert sum(len(s) for s in neg.values()) == 221
for case in lib.cases(pos1):
    if case[0] != '555':
        continue
    vertices = {0, *case[1], *case[2], *case[3]}
    for edge, forbidden in neg.items():
        if set(edge) <= vertices:
            assert edge in pos1

print(json.dumps({'status': 'PASS', 'placement_cases': len(rows), 'placements': 251444,
                  'exact_twin_orbits': 1120, 'catalogue_free_agreements': 132,
                  'copy_split': [len(only_copy), len(mixed), len(only_other)],
                  'original_cases_and_units_compared': case_count}, indent=2))
