#!/usr/bin/env python3
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CW = HERE / 'code'
sys.path.insert(0, str(CW / 'lib'))
import cgraph
import mc

expected = {14: (12346891, 1562, 115, 115), 15: (1021416, 72, 2, 2), 16: (388, 72, 2, 2)}
CAT = REPO / 'research/k58-row-00457a253b04/K58-row-handoff/catalogue'
witnesses = json.loads((HERE / 'catalogue-witnesses.json').read_text())
summary = {}
for n, (candidates, ncol, nclass, ncat) in expected.items():
    paths = sorted((CW / 'work' / f'n{n}').glob('colourings_*.txt'))
    allc = [cgraph.CG.from_string(line.strip()) for path in paths
            for line in path.read_text().splitlines() if line.strip()]
    assert len(allc) == ncol and all(g.good(maxdeg=5) for g in allc)
    reps, classes = cgraph.classes(allc)
    cat = [cgraph.CG.from_matrix(m) for m in mc.load(CAT / f'r333_{n}.mc', n)]
    _, cat_classes = cgraph.classes(cat)
    result = json.loads((CW / 'work' / f'n{n}' / 'result.json').read_text())
    assert result['candidate_graphs'] == candidates
    assert (classes, cat_classes) == (nclass, ncat)
    assert not result.get('catalogue_missing_from_enumeration', result.get('catalogue_missing_from_enumeration', []))
    assert not result.get('enumeration_classes_not_in_catalogue', [])
    assert not [g for g in cat if not any(cgraph.iso(g, r) for r in reps)]
    assert not [r for r in reps if not any(cgraph.iso(r, g) for g in cat)]
    entries = witnesses[str(n)]['witnesses']
    assert len(entries) == ncat
    for entry in entries:
        i = entry['catalogue_entry']
        g = cat[i]
        rep = cgraph.CG.from_string(entry['class_rep'])
        sigma, pi = entry['sigma'], entry['pi']
        assert sorted(sigma) == list(range(n)) and sorted(pi) == [0, 1, 2]
        assert entry['edge_pairs_checked'] == n * (n - 1) // 2
        assert all(pi[g.colour(a, b)] == rep.colour(sigma[a], sigma[b])
                   for a in range(n) for b in range(a + 1, n))
    summary[f'K{n}'] = {'candidates': candidates, 'colourings': len(allc), 'classes': classes,
                       'catalogue_entries': ncat, 'all_witness_maps_verified': True}

sat14 = json.loads((CW / 'work/sat_crosscheck_n14.json').read_text())
assert sat14['all_agree'] and not sat14['skipped']
assert sat14['graphs_with_solutions'] == 66 and sat14['checked_with_solutions'] == 66
assert sat14['total_colourings_checked'] == 1562 and sat14['checked_zero'] == 8
assert all(r['agree'] for r in sat14['detail']['checked_with_solutions'])
sat15 = json.loads((CW / 'work/sat_crosscheck_n15.json').read_text())
assert sat15['all_agree'] and not sat15['skipped']
assert sat15['graphs_with_solutions'] == 1 and sat15['checked_with_solutions'] == 1
assert sat15['total_colourings_checked'] == 72 and sat15['checked_zero'] == 5
case = json.loads((CW / 'work/case64985.json').read_text())
assert case['case1100']['matches']
assert case['case1100']['formula_sha256'] == 'e421d684963a180c39ee4751c0fc3b635d4f77925b5114119ba361610a8878f8'
assert case['placements']['raw_placements'] == 12 and case['placements']['twin_orbits'] == 1
assert case['total_cases'] == 125248
summary['sat_crosschecks'] = {'n14_solvable_graphs': 66, 'n14_colourings': 1562,
                              'n14_zero_samples': 8, 'n15_solvable_graphs': 1,
                              'n15_colourings': 72, 'n15_zero_samples': 5, 'all_agree': True}
summary['case64985'] = {'raw_placements': 12, 'twin_orbits': 1, 'case1100_formula_hash_matches': True}
summary['status'] = 'PASS'
print(json.dumps(summary, indent=2))
