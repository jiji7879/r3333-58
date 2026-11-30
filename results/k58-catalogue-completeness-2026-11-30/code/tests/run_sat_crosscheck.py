"""Cross-check the split search on K14 with an independent SAT engine.

Takes every distinct colour-0 graph that produced a colouring in the full K14
run, plus a random sample of candidates that produced none, and compares
  (a) src/threecolour's output, and
  (b) the complete model set of the hand-written CNF encoding of
      tests/sat_splits.py, enumerated with cadical and blocking clauses.
Graphs whose model count exceeds --limit are reported as skipped, never as
agreement.
"""
import argparse
import json
import random
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'lib'))
sys.path.insert(0, str(HERE / 'tests'))
import cgraph
import sat_splits

THREE = HERE / 'src' / 'threecolour'


def graph6_of(adj0, n):
    bits = []
    for j in range(1, n):
        for i in range(j):
            bits.append((adj0[i] >> j) & 1)
    out = [chr(63 + n)]
    for s in range(0, len(bits), 6):
        ch = 0
        for k in range(6):
            b = bits[s + k] if s + k < len(bits) else 0
            ch |= b << (5 - k)
        out.append(chr(63 + ch))
    return ''.join(out)


def parse_g6(s, n):
    bits = []
    for ch in s[1:]:
        v = ord(ch) - 63
        bits.extend((v >> (5 - k)) & 1 for k in range(6))
    A = [0] * n
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                A[i] |= 1 << j
                A[j] |= 1 << i
            k += 1
    return A


def c_output(adj0, n):
    g6 = graph6_of(adj0, n)
    p = subprocess.run([str(THREE)], input=g6 + '\n', capture_output=True,
                       text=True, check=True)
    return sorted(x for x in p.stdout.split() if x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=14)
    ap.add_argument('--limit', type=int, default=300)
    ap.add_argument('--random-zero', type=int, default=8)
    ap.add_argument('--work', default=str(HERE / 'work' / 'n14'))
    args = ap.parse_args()
    n = args.n
    work = Path(args.work)

    graphs = []
    for f in sorted(work.glob('geng_*.g6')):
        with open(f) as fh:
            graphs.extend(l.strip() for l in fh if l.strip())

    with_solutions = {}
    for f in sorted(work.glob('colourings_*.txt')):
        for line in open(f):
            line = line.strip()
            if not line:
                continue
            cg = cgraph.CG.from_string(line)
            g6 = graph6_of(cg.adj[0], n)
            with_solutions.setdefault(g6, set()).add(line)

    rng = random.Random(11)
    zero_sample = rng.sample([g for g in graphs if g not in with_solutions],
                             args.random_zero)

    results = {'checked_with_solutions': [], 'checked_zero': [], 'skipped': []}
    fails = 0
    for g6, expect in sorted(with_solutions.items()):
        adj0 = parse_g6(g6, n)
        cgot = c_output(adj0, n)
        models = sat_splits.enumerate_models(adj0, n, limit=args.limit)
        if len(models) >= args.limit:
            results['skipped'].append({'graph': g6, 'reason': 'model limit',
                                       'c_count': len(cgot)})
            continue
        ok = sorted(models) == cgot
        results['checked_with_solutions'].append(
            {'graph': g6, 'c_count': len(cgot), 'sat_count': len(models),
             'agree': ok})
        if not ok:
            fails += 1
            print('MISMATCH (with solutions)', g6, len(cgot), len(models))

    for g6 in zero_sample:
        adj0 = parse_g6(g6, n)
        cgot = c_output(adj0, n)
        models = sat_splits.enumerate_models(adj0, n, limit=args.limit)
        ok = (cgot == [] and models == [])
        results['checked_zero'].append({'graph': g6, 'c_count': len(cgot),
                                        'sat_count': len(models), 'agree': ok})
        if not ok:
            fails += 1
            print('MISMATCH (zero sample)', g6, len(cgot), len(models))

    out = {
        'n': n,
        'graphs_with_solutions': len(with_solutions),
        'checked_with_solutions': len(results['checked_with_solutions']),
        'total_colourings_checked': sum(r['c_count'] for r in
                                        results['checked_with_solutions']),
        'checked_zero': len(results['checked_zero']),
        'skipped': results['skipped'],
        'all_agree': fails == 0,
        'detail': results,
    }
    (HERE / 'work' / 'sat_crosscheck.json').write_text(json.dumps(out, indent=2) + '\n')
    print(json.dumps({k: out[k] for k in
                      ('graphs_with_solutions', 'checked_with_solutions',
                       'total_colourings_checked', 'checked_zero', 'all_agree')},
                     indent=2))
    print('skipped:', [(s['graph'][:12], s['c_count']) for s in results['skipped']])
    return 0 if fails == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
