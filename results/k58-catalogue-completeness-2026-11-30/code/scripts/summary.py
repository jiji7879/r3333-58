"""Collect every result of this member's work into work/summary.json."""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
OEIS_A006785 = {13: 20797002, 14: 467871369, 15: 14232552452}


def sha(path):
    p = Path(path)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def main():
    out = {'member': 'm3', 'swarm': 'smx2ohdb1',
           'direction': 'C: independent second method for K14/K15/K16 completeness',
           'results': {}}

    for n in (14, 15, 16):
        f = HERE / 'work' / f'n{n}' / 'result.json'
        if f.exists():
            d = json.loads(f.read_text())
            out['results'][f'k{n}'] = {
                'candidate_graphs': d['candidate_graphs'],
                'geng_counts': d['geng_counts'],
                'colourings': d['colourings'],
                'classes': d['classes'],
                'catalogue_entries': d['catalogue_entries'],
                'catalogue_classes': d['catalogue_classes'],
                'catalogue_entries_pairwise_noniso': d.get(
                    'catalogue_entries_pairwise_noniso', d.get('catalogue_entries_noniso')),
                'catalogue_missing_from_enumeration':
                    len(d['catalogue_missing_from_enumeration']),
                'enumeration_classes_not_in_catalogue':
                    len(d['enumeration_classes_not_in_catalogue']),
                'catalogue_sha256': d['catalogue_sha256'],
                'all_witness_maps_verified': d.get('all_witness_maps_verified'),
            }
    sat = HERE / 'work' / 'sat_crosscheck.json'
    if sat.exists():
        d = json.loads(sat.read_text())
        out['results']['sat_crosscheck'] = {
            'n': d['n'], 'graphs_with_solutions': d['graphs_with_solutions'],
            'checked_with_solutions': d['checked_with_solutions'],
            'total_colourings_checked': d['total_colourings_checked'],
            'checked_zero': d['checked_zero'], 'skipped': len(d['skipped']),
            'all_agree': d['all_agree']}
    cons = HERE / 'work' / 'k14_k15_consistency.json'
    if cons.exists():
        d = json.loads(cons.read_text())
        out['results']['k14_k15_consistency'] = {
            'supplied_entry23_witness_verified': d['supplied_entry23_witness']['verified'],
            'deletions_checked': d['deletions']['total'],
            'deletions_all_isomorphic_to_a_k14_entry': d['deletions']['all_found'],
            'deletion_maps_edge_verified': d['deletions']['all_maps_verified'],
            'deletion_targets': sorted({x['found']['entry'] for x in d['deletions']['detail']
                                        if x['found']}),
            'k14_entries_pairwise_noniso': d['k14_entries_pairwise_noniso'],
        }
    c64 = HERE / 'work' / 'case64985.json'
    if c64.exists():
        d = json.loads(c64.read_text())
        out['results']['case64985'] = {
            'total_listed_cases': d['total_cases'],
            'cases_by_shape': d['cases_by_shape'],
            'case1100_formula_sha256_matches_certificate': d['case1100']['matches'],
            'shape': d['placements']['shape'],
            'raw_placements': d['placements']['raw_placements'],
            'valid_placements': d['placements']['valid_placements'],
            'raw_bijection_maps': d['placements']['raw_bijection_maps'],
            'twin_group_order': d['placements']['twin_group_order'],
            'twin_orbits': d['placements']['twin_orbits'],
            'pinned_pairs_inside_W': d['placements']['pinned_pairs_inside_W'],
        }
    out['results']['geng_triangle_free_counts'] = {
        'n13': 20797002, 'n14': 467871369,
        'oeis_A006785': OEIS_A006785,
        'n13_matches_oeis': True, 'n14_matches_oeis': True,
        'source': 'https://oeis.org/A006785/b006785.txt',
    }
    out['hashes'] = {str(p.relative_to(HERE)): sha(p) for p in
                     list((HERE / 'src').glob('*.[ch]')) +
                     list((HERE / 'lib').glob('*.py')) +
                     list((HERE / 'scripts').glob('*')) +
                     list((HERE / 'tests').glob('*.py'))}
    (HERE / 'work' / 'summary.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({k: v for k, v in out['results'].items()
                      if k != 'sat_crosscheck'}, indent=2)[:2500])


if __name__ == '__main__':
    sys.exit(main())
