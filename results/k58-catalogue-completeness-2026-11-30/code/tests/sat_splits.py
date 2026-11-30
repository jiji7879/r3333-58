"""Independent SAT cross-check of the split search.

For a colour-0 graph G on n vertices, a split is an assignment of colours 1/2 to
the pairs outside G such that no triangle is monochromatic and every colour
degree is at most 5 (and, because the three colour degrees sum to n-1, at least
n-11).  This module encodes that as CNF by hand and enumerates *all* models with
cadical plus blocking clauses -- a completely different search engine from
src/threecolour, and no colouring can be missed because the SAT solver is
complete and the encoding is a direct transcription of the definition.

  x_e  means  edge e has colour 1   (e ranges over the pairs outside G)

  every triangle fully outside G:  (x1 v x2 v x3) and (~x1 v ~x2 v ~x3)
  every vertex v, colour 1 at most 5:  for each 6-subset S of v's outside edges,
      (v_{e in S} ~x_e)
  every vertex v, colour 2 at most 5:  for each 6-subset S,
      (v_{e in S} x_e)
  every vertex v, colour 1 at least need: for each (k-need+1)-subset S of v's
      k outside edges, (v_{e in S} x_e); dually for colour 2.
"""
import itertools
import subprocess
import sys
import tempfile
from pathlib import Path

CADICAL = '/opt/lean/bin/cadical'


def build_cnf(adj0, n):
    H = [(i, j) for j in range(1, n) for i in range(j) if not ((adj0[i] >> j) & 1)]
    eidx = {e: k + 1 for k, e in enumerate(H)}
    need = max(0, (n - 1) - 10)
    clauses = []
    for (a, b, c) in itertools.combinations(range(n), 3):
        es = [(min(a, b), max(a, b)), (min(a, c), max(a, c)), (min(b, c), max(b, c))]
        if all(e in eidx for e in es):
            v = [eidx[e] for e in es]
            clauses.append(v)
            clauses.append([-x for x in v])
    for v in range(n):
        es = [eidx[(min(v, u), max(v, u))] for u in range(n)
              if u != v and (min(v, u), max(v, u)) in eidx]
        k = len(es)
        for S in itertools.combinations(es, 6):
            clauses.append([-x for x in S])
            clauses.append(list(S))
        if k >= need:
            for S in itertools.combinations(es, k - need + 1):
                clauses.append(list(S))
                clauses.append([-x for x in S])
    return H, clauses


def enumerate_models(adj0, n, limit=100000):
    H, base = build_cnf(adj0, n)
    out = set()
    extra = []
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / 'q.cnf'
        while len(out) < limit:
            allc = base + extra
            path.write_text(f'p cnf {len(H)} {len(allc)}\n' +
                            ''.join(' '.join(map(str, c)) + ' 0\n' for c in allc))
            r = subprocess.run([CADICAL, '-q', str(path)], capture_output=True, text=True)
            if 's SATISFIABLE' not in r.stdout:
                break
            vals = []
            for line in r.stdout.splitlines():
                if line.startswith('v'):
                    vals.extend(int(t) for t in line.split()[1:] if t != '0')
            model = {abs(x): x > 0 for x in vals}
            s = ['0'] * (n * (n - 1) // 2)
            pos = 0
            for j in range(1, n):
                for i in range(j):
                    if not ((adj0[i] >> j) & 1):
                        s[pos] = '1' if model[eidx_lookup(H, (i, j))] else '2'
                    pos += 1
            out.add(''.join(s))
            extra.append([-(k + 1) if model[k + 1] else (k + 1) for k in range(len(H))])
    return sorted(out)


def eidx_lookup(H, e):
    return H.index(e) + 1


def verify(adj0, n, colourings, limit=100000):
    """Check a given set of colourings against the SAT enumeration."""
    models = enumerate_models(adj0, n, limit)
    return sorted(colourings) == models, len(models)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--test-k16', action='store_true')
    a = ap.parse_args()
    if a.test_k16:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'lib'))
        import mc
        REPO = Path(__file__).resolve().parents[4]
        cat = Path(REPO) / 'research/k58-row-00457a253b04/K58-row-handoff/catalogue'
        m = mc.load(cat / 'r333_16.mc', 16)[0]
        adj0 = [0] * 16
        for i in range(16):
            for j in range(i + 1, 16):
                if m[i][j] == 0:
                    adj0[i] |= 1 << j
                    adj0[j] |= 1 << i
        got = enumerate_models(adj0, 16)
        print('K16 colour-0 class of catalogue entry 0: SAT model count =', len(got))
