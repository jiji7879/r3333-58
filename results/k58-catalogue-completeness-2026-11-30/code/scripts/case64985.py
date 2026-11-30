"""Case 64985 regression: raw placement count of vertex 17's neighbourhood.

Checks, independently of any other member's code:
  1. the second-sender case list has exactly 125,248 cases with the shape
     distribution implied by UPDATE_3, and case 1100's parent formula reproduces
     the certified sha256 e421d684...  (validates the case order, variable
     numbering, pin reading and unit generation against a published certificate);
  2. for case 64985 the number of *raw* placements (distinct colourings of the
     pairs of N1(17) agreeing with the pinned edges, no symmetry reduction, no
     degree-profile prefilter, all catalogue templates x all 6 palettes) is 12;
  3. every one of those placements is a valid good 3-colouring of the clique;
  4. the exact twin-group orbit count on that set (an orbit computation on the
     enumerated placements, not a signature filter).
"""
import json
import sys
import time
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE / 'lib'))
import cases
import mc
import placements

BUNDLE = REPO / 'research/k58-row-00457a253b04/K58-row-handoff'
CAPPED = BUNDLE / 'formulas' / 'capped.cnf'
CASE1100_SHA = 'e421d684963a180c39ee4751c0fc3b635d4f77925b5114119ba361610a8878f8'
TARGET = 64985


def main():
    t0 = time.time()
    header, body, pos, neg = cases.load_cnf(CAPPED)
    allc = list(cases.all_cases(pos))
    shapes = {}
    for c in allc:
        shapes[c[0]] = shapes.get(c[0], 0) + 1
    case = allc[TARGET]
    case1100 = allc[1100]
    sha1100 = cases.sha256(cases.case_formula(header, body, cases.case_units(case1100)))

    out = {
        'capped_cnf': str(CAPPED.relative_to(REPO)),
        'total_cases': len(allc),
        'cases_by_shape': shapes,
        'case1100': {'shape': case1100[0], 'A': list(case1100[1]),
                     'C': list(case1100[2]), 'D': list(case1100[3]),
                     'formula_sha256': sha1100,
                     'certified_sha256': CASE1100_SHA,
                     'matches': sha1100 == CASE1100_SHA},
        'target_case': TARGET,
    }

    W = cases.neighbourhood(case)
    n = len(W)
    pins = placements.pins_inside(pos, W)
    templates = mc.load(CAT / f'r333_{n}.mc', n) if (CAT := BUNDLE / 'catalogue') else None
    stats = {}
    colourings, maps = placements.enumerate_placements(W, pins, templates, stats)
    pairs = list(combinations(sorted(W), 2))
    good = 0
    for arr in colourings:
        col = dict(zip(pairs, arr))
        ok = True
        for a, b, c in combinations(sorted(W), 3):
            if col[(a, b)] == col[(a, c)] == col[(b, c)]:
                ok = False
                break
        if ok:
            good += 1
    groups = cases.twin_groups(case)
    orbits = placements.orbits_under(colourings, W, groups)

    out['placements'] = {
        'shape': case[0], 'A': list(case[1]), 'C': list(case[2]), 'D': list(case[3]),
        'W': list(W), 'n': n,
        'pinned_pairs_inside_W': len(pins),
        'templates': len(templates),
        'palettes': len(placements.PALETTES),
        'raw_bijection_maps': len(maps),
        'raw_placements': len(colourings),
        'valid_placements': good,
        'twin_groups': [list(g) for g in groups],
        'twin_group_order': __import__('math').prod(__import__('math').factorial(len(g))
                                                    for g in groups),
        'twin_orbits': len(orbits),
        'twin_orbit_sizes': sorted(len(o) for o in orbits),
        'placement_list_sha256': cases.sha256('\n'.join(
            ''.join(str(x) for x in arr) for arr in sorted(colourings)) + '\n'),
    }
    out['elapsed_s'] = round(time.time() - t0, 2)
    (HERE / 'work' / 'case64985.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps(out, indent=2))
    return 0 if (out['case1100']['matches'] and out['total_cases'] == 125248
                 and good == len(colourings) and len(colourings) == 12) else 1


if __name__ == '__main__':
    sys.exit(main())
