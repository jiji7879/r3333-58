"""Clause-level replay of the two hash-bound round models, plus the graph invariants.

Streaming: each CNF is read once, line by line, and never stored.
"""
import gzip, hashlib, itertools, json, sys
from pathlib import Path

REPO = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
W = REPO/'.ultramath/smx71kety/m8/work'
N = 58
PAIRS = list(itertools.combinations(range(N), 2))
sys.stdout.reconfigure(line_buffering=True)


def edge(x, y):
    a, b = sorted((x, y))
    return 1 + 4*(a*(115-a)//2 + b-a-1)


def scan(path, bits, label):
    h = hashlib.sha256()
    nv = nc = None
    ncl = nbad = 0
    first_bad = None
    val = None
    cur = []
    op = gzip.open if str(path).endswith('.gz') else open
    with op(path, 'rb') as f:
        for line in f:
            h.update(line)
            if not line.strip() or line[:1] == b'c':
                continue
            if line[:1] == b'p':
                p = line.split(); nv, nc = int(p[2]), int(p[3])
                assert len(bits)*8 >= nv, (len(bits)*8, nv)
                val = bytearray(nv+2)
                for v in range(1, nv+1):
                    i = v-1
                    val[v] = bits[i//8] >> (i % 8) & 1
                continue
            for t in line.split():
                v = int(t)
                if v:
                    cur.append(v)
                else:
                    ncl += 1
                    if not any(val[abs(l)] == (l > 0) for l in cur):
                        nbad += 1
                        if first_bad is None: first_bad = tuple(cur)
                    cur = []
    d = h.hexdigest()
    print(f'  {label}\n    sha256 {d}\n    {nv} vars  {ncl} clauses  unsatisfied {nbad}'
          + ('' if not nbad else f'  first {first_bad}'))
    assert not cur and ncl == nc, (ncl, nc)
    return {'sha256': d, 'vars': nv, 'clauses': ncl, 'unsatisfied': nbad}


def graph(bits):
    adj = [set() for _ in range(N)]
    for x, y in PAIRS:
        i = edge(x, y)-1
        if bits[i//8] >> (i % 8) & 1:
            adj[x].add(y); adj[y].add(x)
    return adj


def invariants(adj, label):
    deg = [len(adj[v]) for v in range(N)]
    assert min(deg) == max(deg) == 15, deg
    assert not any(y in adj[x] and (adj[x] & adj[y]) for x, y in PAIRS)
    cod = {(x, y): len(adj[x] & adj[y]) for x, y in PAIRS}
    worst = max(cod.values())
    bad = {p: c for p, c in cod.items() if c > 12}

    def ms(left, right):
        matched = {}
        def aug(x, seen):
            for y in sorted(adj[x] & right):
                if y in seen: continue
                seen.add(y)
                if y not in matched or aug(matched[y], seen):
                    matched[y] = x; return True
            return False
        for x in sorted(left): aug(x, set())
        return len(matched)

    hall = [(x, y, ms(adj[x]-{y}, adj[y]-{x})) for x, y in PAIRS if y in adj[x]]
    fails = [h for h in hall if h[2] < 12]
    print(f'  {label}: 15-regular, triangle-free, max codegree {worst}, '
          f'{len(bad)} pairs over 12, {len(fails)} red edges with matching < 12')
    return {'max_codegree': worst, 'n_over_12': len(bad), 'n_matching_below_12': len(fails),
            'failing_edges': fails}


def main():
    out = {}
    print('== r4 model against r4_in.cnf')
    b4 = gzip.decompress((W/'r4.bits.gz').read_bytes())
    out['r4_sat'] = scan(W/'r4_in.cnf', b4, 'r4.bits.gz vs r4_in.cnf (round-4 input)')
    assert out['r4_sat']['unsatisfied'] == 0
    out['r4_invariants'] = invariants(graph(b4), 'r4 red graph')

    print('== r6 model against r6_in.cnf')
    b6 = gzip.decompress((W/'r6.bits.gz').read_bytes())
    out['r6_sat'] = scan(W/'r6_in.cnf', b6, 'r6.bits.gz vs r6_in.cnf (= r5_next, terminal instance)')
    assert out['r6_sat']['unsatisfied'] == 0
    adj6 = graph(b6)
    out['r6_invariants'] = invariants(adj6, 'r6 red graph')

    print('== r6 model against first-strengthened.cnf')
    out['r6_strengthened'] = scan(REPO/'.scratch/k58-131-2026-12-03/bundle-v2/first-strengthened.cnf',
                                  b6, 'r6.bits.gz vs bundle-v2/first-strengthened.cnf')
    assert out['r6_strengthened']['unsatisfied'] == 0

    wit = [13, 14, 16, 17, 27, 28, 30, 31, 34, 37, 40, 49, 50, 52, 55, 57]
    ok = all(y not in adj6[x] for x, y in itertools.combinations(wit, 2))
    print('  documented 16-witness red-independent:', ok, wit)
    out['documented_witness_ok'] = ok
    Path('sat_report.json').write_text(json.dumps(out, indent=1)+'\n')
    print('wrote sat_report.json')


if __name__ == '__main__':
    main()
