"""DRAT-checked independence numbers.

For a graph G=(V,E) and a target k this builds the CNF
    x_v            v in V                 ('v is in the set')
    not (x_u and x_v)                     for every edge uv
    at least k of the x_v                 (sequential counter)
so SAT  <=>  G has an independent set of size k, and UNSAT of k+1
proves alpha(G) <= k.  The UNSAT side is replayed with the trusted
drat-trim and must print 's VERIFIED'.
"""
import itertools, json, random, subprocess, sys
from pathlib import Path

REPO = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
K = str(REPO/'.ultramath/smx71kety/m8/work/kissat-src/build/kissat')
DT = str(REPO/'.ultramath/smx2ohdb1/m6/bin/drat-trim')
WORK = Path(__file__).resolve().parent
sys.stdout.reconfigure(line_buffering=True)


def at_most(lits, m, first):
    """Sinz sequential counter: at most m of the given DIMACS literals are true.
    Returns (clauses, next free variable). Complete and sound."""
    n = len(lits)
    if m >= n:
        return [], first
    if m == 0:
        return [[-l] for l in lits], first
    s = {}
    top = first
    for i in range(1, n+1):
        for j in range(1, m+1):
            s[i, j] = top; top += 1
    cl = [[-lits[0], s[1, 1]]]
    for j in range(2, m+1):
        cl.append([-s[1, j]])
    for i in range(2, n+1):
        cl.append([-lits[i-1], s[i, 1]])
        for j in range(2, m+1):
            cl.append([-s[i-1, j-1], -lits[i-1], s[i, j]])
        for j in range(1, m+1):
            cl.append([-s[i-1, j], s[i, j]])
        cl.append([-s[i-1, m], -lits[i-1]])   # (m+1)-th true literal is blocked at every step
    for i in range(1, n+1):
        for j in range(i+1, m+1):
            cl.append([-s[i, j]])
    return cl, top


def at_least(n, k, first):
    """At least k of x_1..x_n, by at-most (n-k) of their negations."""
    return at_most([-i for i in range(1, n+1)], n-k, first)


def build(edges, n, k):
    cl = [[-u-1, -v-1] for u, v in edges]
    extra, top = at_least(n, k, n+1)
    cl += extra
    lines = ['p cnf %d %d' % (top-1, len(cl))]
    lines += [' '.join(map(str, c)) + ' 0' for c in cl]
    return ('\n'.join(lines) + '\n').encode()


def solve(data, name, expect, n=58):
    cnf = WORK/f'{name}.cnf'
    cnf.write_bytes(data)
    proof = WORK/f'{name}.drat'
    log = subprocess.run([K, str(cnf), str(proof)], capture_output=True, text=True)
    out = log.stdout + log.stderr
    status = [l for l in out.splitlines() if l.startswith('s ')]
    status = status[0][2:].strip() if status else 'NOSTATUS'
    res = {'name': name, 'cnf_bytes': len(data), 'solver_status': status, 'expect': expect}
    if status == 'SATISFIABLE':
        w = []
        for l in out.splitlines():
            if l.startswith('v '):
                for t in l[2:].split():
                    v = int(t)
                    if v > 0 and v <= n:   # only original x_v literals
                        w.append(v-1)
        res['witness'] = sorted(w)
        res['sat'] = True
    elif status == 'UNSATISFIABLE':
        v = subprocess.run([DT, str(cnf), str(proof)], capture_output=True, text=True)
        res['drat_verified'] = 's VERIFIED' in (v.stdout + v.stderr)
        res['drat_tail'] = [l for l in (v.stdout+v.stderr).splitlines() if l.startswith('s ') or 'core' in l][:4]
        res['sat'] = False
    print(name, status, res.get('witness', res.get('drat_verified')), flush=True)
    return res


def decide(data, tag):
    cnf = WORK/f'_selftest.cnf'
    cnf.write_bytes(data)
    r = subprocess.run([K, '-q', str(cnf)], capture_output=True, text=True)
    out = r.stdout + r.stderr
    st = [l for l in out.splitlines() if l.startswith('s ')]
    return (st[0][2:].strip() if st else 'NOSTATUS') == 'SATISFIABLE'


def self_test():
    """Kissat-checked self test: the encoding is SAT exactly when a k-subset is independent."""
    cases = []
    for n in (2, 3, 4):
        allpairs = list(itertools.combinations(range(n), 2))
        for bits in range(1 << len(allpairs)):
            cases.append((n, [e for i, e in enumerate(allpairs) if bits >> i & 1]))
    for n in (6, 7):
        allpairs = list(itertools.combinations(range(n), 2))
        for r in range(1, 25):
            rng = random.Random(1000*n + r)
            cases.append((n, [e for e in allpairs if rng.random() < 0.4]))
    for n, edges in cases:
        es = set(edges)
        for k in range(1, n+1):
            truth = False
            for s in itertools.combinations(range(n), k):
                if all((min(u, v), max(u, v)) not in es for u, v in itertools.combinations(s, 2)):
                    truth = True; break
            got = decide(build(edges, n, k), f'{n}_{k}')
            if got != truth:
                print('MISMATCH', n, edges, k, got, truth); return False
    print(f'encoding self-test: {sum(1 for _ in cases)} graphs x all k, kissat vs brute force: OK')
    return True


if __name__ == '__main__':
    assert self_test()
