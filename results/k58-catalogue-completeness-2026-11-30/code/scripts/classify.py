"""Classify collected colourings and compare with a catalogue order.

Reads work/<dir>/colourings_*.txt (produced by src/threecolour) and
work/<dir>/geng_*.g6, quotients the colourings by S_n x S_3 with the exact
isomorphism test, and compares the class set with r333_n.mc.

Usage: python3 scripts/classify.py --n 14 --work work/n14
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE / 'lib'))
import cgraph
import mc

CAT = REPO / 'research/k58-row-00457a253b04/K58-row-handoff' / 'catalogue'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--work', required=True)
    ap.add_argument('--catalogue', default=str(CAT))
    args = ap.parse_args()
    n = args.n
    work = Path(args.work)
    t0 = time.time()

    files = sorted(work.glob('colourings_*.txt'))
    assert files, 'no colouring files'
    allc = []
    per_file = {}
    for f in files:
        cnt = 0
        for line in open(f):
            line = line.strip()
            if line:
                allc.append(cgraph.CG.from_string(line))
                cnt += 1
        per_file[f.name] = cnt
    for g in allc:
        assert g.good(maxdeg=5), 'invalid colouring found'
    geng_files = sorted(work.glob('geng_*.g6'))
    geng_counts = {f.name: sum(1 for _ in open(f)) for f in geng_files}
    elapsed_load = time.time() - t0

    reps, k = cgraph.classes(allc)
    elapsed_classes = time.time() - t0

    cat_path = Path(args.catalogue) / f'r333_{n}.mc'
    cat = [cgraph.CG.from_matrix(m) for m in mc.load(cat_path, n)]
    for g in cat:
        assert g.good(maxdeg=5)
    cat_reps, kc = cgraph.classes(cat)

    missing = [g.string() for g in cat
               if not any(cgraph.iso(g, r) is not None for r in reps)]
    extra = [r.string() for r in reps
             if not any(cgraph.iso(r, g) is not None for g in cat)]

    # explicit witness maps, one per catalogue entry
    witnesses = []
    for i, g in enumerate(cat):
        for r in reps:
            got = cgraph.iso(g, r)
            if got is not None:
                sigma, pi = got
                # verify every edge of the map
                ok = all(pi[g.colour(a, b)] == r.colour(sigma[a], sigma[b])
                         for a in range(n) for b in range(a + 1, n))
                witnesses.append({'catalogue_entry': i, 'class_rep': r.string(),
                                  'sigma': sigma, 'pi': list(pi), 'edges_checked': ok})
                break
        else:
            witnesses.append({'catalogue_entry': i, 'class_rep': None, 'edges_checked': False})

    out = {
        'n': n,
        'geng_counts': geng_counts,
        'candidate_graphs': sum(geng_counts.values()),
        'colourings_per_file': per_file,
        'colourings': len(allc),
        'classes': k,
        'catalogue_entries': len(cat),
        'catalogue_classes': kc,
        'catalogue_entries_pairwise_noniso': kc == len(cat),
        'catalogue_missing_from_enumeration': missing,
        'enumeration_classes_not_in_catalogue': extra,
        'catalogue_sha256': sha(cat_path),
        'all_witness_maps_verified': all(w['edges_checked'] for w in witnesses),
        'witnesses': witnesses[:3] + ([{'note': f'{len(witnesses)-3} more'}]
                                      if len(witnesses) > 3 else []),
        'seconds_to_load': round(elapsed_load, 2),
        'seconds_to_classify': round(elapsed_classes - elapsed_load, 2),
        'src_sha256': sha(HERE / 'src' / 'threecolour.c'),
        'cgraph_sha256': sha(HERE / 'lib' / 'cgraph.py'),
        'mc_sha256': sha(HERE / 'lib' / 'mc.py'),
        'binary_sha256': sha(HERE / 'src' / 'threecolour'),
    }
    (work / 'result.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({k2: out[k2] for k2 in
                      ('candidate_graphs', 'colourings', 'classes',
                       'catalogue_entries', 'catalogue_classes',
                       'catalogue_entries_pairwise_noniso',
                       'all_witness_maps_verified')}, indent=2))
    print('missing from enumeration:', len(missing))
    print('classes not in catalogue:', len(extra))
    print('seconds: load %.1f classify %.1f' % (elapsed_load, elapsed_classes - elapsed_load))
    return 0 if not missing and not extra else 1


if __name__ == '__main__':
    sys.exit(main())
