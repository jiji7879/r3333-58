"""Check one catalogue order n: enumerate all good 3-colourings by the graph
route and compare the resulting S_n x S_3 classes with r333_n.mc.

Route (per n): let G run over all triangle-free graphs on n vertices whose
degrees satisfy the R(3,3)=6 degree restriction (all colour degrees <= 5 and the
three sum to n-1).  For every G, enumerate *all* 2-colourings of the complement
that make the colour-1 and colour-2 classes triangle-free (no truncation).  Each
result is a good 3-colouring whose colour-0 class is G, so the union over G --
which covers every good 3-colouring up to relabelling, because some colour class
of it appears in the enumeration -- is complete.

Usage: python3 scripts/catalogue_check.py --n 16 [--shards 4] [--work DIR]
"""
import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(HERE / 'lib'))
import cgraph
import mc

BUNDLE = REPO / 'research/k58-row-00457a253b04/K58-row-handoff'
CAT = BUNDLE / 'catalogue'
GENG = 'nauty-geng'
THREE = HERE / 'src' / 'threecolour'

# degree restriction used to generate the candidate colour-0 graphs
GENG_ARGS = {
    14: ['-t', '-d3', '-D5'],
    15: ['-t', '-d4', '-D5'],
    16: ['-t', '-d5', '-D5'],
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, required=True)
    ap.add_argument('--shards', type=int, default=1)
    ap.add_argument('--work', default=None)
    ap.add_argument('--catalogue', default=str(CAT))
    args = ap.parse_args()
    n = args.n
    work = Path(args.work or (HERE / 'work' / f'n{n}'))
    work.mkdir(parents=True, exist_ok=True)

    cat_path = Path(args.catalogue) / f'r333_{n}.mc'
    cat_mats = mc.load(cat_path, n)
    cat = [cgraph.CG.from_matrix(m) for m in cat_mats]
    for g in cat:
        assert g.good(maxdeg=5), 'catalogue entry is not a good 3-colouring'

    t0 = time.time()
    colouring_files = []
    geng_counts = []
    for r in range(args.shards):
        gg = work / f'geng_{r}.g6'
        splits = work / f'colourings_{r}.txt'
        log = work / f'log_{r}.txt'
        cmd = [GENG] + GENG_ARGS[n] + [str(n)]
        if args.shards > 1:
            cmd.append(f'{r}/{args.shards}')
        with open(gg, 'wb') as f:
            subprocess.run(cmd, stdout=f, check=True)
        with open(gg, 'rb') as fin, open(splits, 'wb') as fout:
            r2 = subprocess.run([str(THREE)], stdin=fin, stdout=fout,
                                stderr=subprocess.PIPE, check=True)
        log.write_bytes(r2.stderr)
        nlines = sum(1 for _ in open(gg))
        geng_counts.append(nlines)
        colouring_files.append(splits)
        print(f'shard {r}: {nlines} candidate graphs -> '
              f'{sum(1 for _ in open(splits))} colourings  ({time.time()-t0:.1f}s)',
              flush=True)

    allc = []
    for f in colouring_files:
        for line in open(f):
            line = line.strip()
            if line:
                allc.append(cgraph.CG.from_string(line))
    for g in allc:
        assert g.good(maxdeg=5), 'enumerator produced an invalid colouring'
    print(f'total colourings: {len(allc)}')

    reps, k = cgraph.classes(allc)
    print(f'classes under S_n x S_3: {k}')

    cat_reps, kc = cgraph.classes(cat)
    print(f'catalogue classes: {kc} (entries {len(cat)})')

    missing = [g.string() for g in cat
               if not any(cgraph.iso(g, r) is not None for r in reps)]
    extra = [r.string() for r in reps
             if not any(cgraph.iso(r, g) is not None for g in cat)]

    out = {
        'n': n,
        'geng_args': ' '.join([GENG] + GENG_ARGS[n]),
        'geng_counts': geng_counts,
        'candidate_graphs': sum(geng_counts),
        'colourings': len(allc),
        'classes': k,
        'catalogue_entries': len(cat),
        'catalogue_classes': kc,
        'catalogue_entries_noniso': kc == len(cat),
        'catalogue_missing_from_enumeration': missing,
        'enumeration_classes_not_in_catalogue': extra,
        'catalogue_sha256': sha(cat_path),
        'threecolour_sha256': sha(THREE),
        'src_sha256': sha(HERE / 'src' / 'threecolour.c'),
        'lib_sha256': sha(HERE / 'lib' / 'cgraph.py'),
        'elapsed_s': round(time.time() - t0, 2),
    }
    (work / 'result.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({k2: out[k2] for k2 in
                      ('candidate_graphs', 'colourings', 'classes',
                       'catalogue_entries', 'catalogue_classes',
                       'catalogue_entries_noniso')}, indent=2))
    print('missing from enumeration:', len(missing), missing[:5])
    print('enumeration classes not in catalogue:', len(extra), extra[:5])
    return 0 if not missing and not extra else 1


if __name__ == '__main__':
    sys.exit(main())
