"""DRAT-checked independence numbers for the cube-131 models.

Every '<= k' claim is a kissat UNSAT run on an at-least-(k+1) independent-set
encoding, replayed with the trusted drat-trim and required to print 's VERIFIED'.
Every '>= k' claim is a kissat SAT model, re-checked here for edge-freeness.
"""
import gzip, itertools, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from indep_check import build, solve, WORK

REPO = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
W = REPO/'.ultramath/smx71kety/m8/work'
N = 58
PAIRS = list(itertools.combinations(range(N), 2))
sys.stdout.reconfigure(line_buffering=True)


def edge(x, y):
    a, b = sorted((x, y))
    return 1 + 4*(a*(115-a)//2 + b-a-1)


def graph(bits):
    adj = [set() for _ in range(N)]
    for x, y in PAIRS:
        i = edge(x, y)-1
        if bits[i//8] >> (i % 8) & 1:
            adj[x].add(y); adj[y].add(x)
    return adj


def alpha_cert(adj, verts, k, tag, rep):
    """Prove alpha(G[verts]) = k: SAT witness at k, DRAT-verified UNSAT at k+1."""
    verts = sorted(verts)
    idx = {v: i for i, v in enumerate(verts)}
    E = [(idx[x], idx[y]) for x, y in itertools.combinations(verts, 2) if y in adj[x]]
    r = {'tag': tag, 'vertices': len(verts), 'edges': len(E), 'k': k}
    s1 = solve(build(E, len(verts), k), f'{tag}_at{k}', 'SAT', len(verts))
    assert s1['solver_status'] == 'SATISFIABLE', (tag, s1)
    wit = sorted(verts[i] for i in s1['witness'])
    assert len(wit) == k, (tag, len(wit), k)
    assert all(y not in adj[x] for x, y in itertools.combinations(wit, 2)), (tag, 'witness has a red edge')
    r['witness'] = wit
    r['witness_independent'] = True
    if k+1 <= len(verts):
        s2 = solve(build(E, len(verts), k+1), f'{tag}_at{k+1}', 'UNSAT', len(verts))
        assert s2['solver_status'] == 'UNSATISFIABLE', (tag, s2)
        assert s2.get('drat_verified'), (tag, 'drat-trim did not verify')
        r[f'at{k+1}_drat_verified'] = True
        r[f'at{k+1}_cnf_sha256'] = __import__('hashlib').sha256((WORK/f'{tag}_at{k+1}.cnf').read_bytes()).hexdigest()
        r[f'at{k+1}_drat_sha256'] = __import__('hashlib').sha256((WORK/f'{tag}_at{k+1}.drat').read_bytes()).hexdigest()
    rep[tag] = r
    print(tag, 'alpha =', k, 'witness', wit, r.get(f'at{k+1}_drat_verified'))
    return r


def main():
    rep = {}
    b4 = gzip.decompress((W/'r4.bits.gz').read_bytes())
    b6 = gzip.decompress((W/'r6.bits.gz').read_bytes())
    adj4, adj6 = graph(b4), graph(b6)
    alpha_cert(adj4, range(N), 18, 'r4_red_alpha', rep)
    alpha_cert(adj4, range(16, 58), 15, 'r4_outside_alpha', rep)
    alpha_cert(adj6, range(N), 16, 'r6_red_alpha', rep)
    alpha_cert(adj6, range(16, 58), 15, 'r6_outside_alpha', rep)
    Wm = adj6[1] | adj6[2] | adj6[3]
    D = set(range(N)) - Wm - {1, 2, 3}
    print('r6: |AuBuC| =', len(Wm), '0 in A u B u C:', 0 in Wm, '|D| =', len(D))
    alpha_cert(adj6, D, 13, 'r6_D_alpha', rep)
    Path('indep_report.json').write_text(json.dumps(rep, indent=1)+'\n')
    print('wrote indep_report.json')


main()
