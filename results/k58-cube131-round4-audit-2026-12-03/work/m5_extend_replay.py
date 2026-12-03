"""Replay m5's UNSAT_UNCHECKED extension test and check it with the trusted drat-trim.

m5/work/extend.json records {full_sha256 0c89c4e6..., pinned_sha256 112bd9b9...,
status UNSAT_UNCHECKED}: the verified alpha=16 red graph in work/clean.red.bits pinned
into bundle/first-full.cnf, solved with a 2e6 conflict budget and never replayed.

Here the pinned instance is rebuilt from the two hash-bound inputs, its serialization
hash is compared with 112bd9b9..., and the UNSAT answer is replayed with drat-trim.
"""
import gzip, hashlib, itertools, json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from indep_check import build, solve
from sat_check import invariants
from pathlib import Path as P

REPO = P('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
M5 = REPO/'.ultramath/smx71kety/m5/work'
FULL = REPO/'.scratch/k58-131-2026-12-03/bundle/first-full.cnf'
K = str(REPO/'.ultramath/smx71kety/m8/work/kissat-src/build/kissat')
DT = str(REPO/'.ultramath/smx2ohdb1/m6/bin/drat-trim')
HERE = P(__file__).resolve().parent
N = 58
PAIRS = list(itertools.combinations(range(N), 2))
sys.stdout.reconfigure(line_buffering=True)


def main():
    rec = json.loads((M5/'extend.json').read_text())
    print('m5 extend.json:', json.dumps(rec))
    rb = (M5/'clean.red.bits').read_bytes()
    print('clean.red.bits bytes', len(rb), 'sha256', hashlib.sha256(rb).hexdigest())

    raw = FULL.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == rec['full_sha256']
    header, body = raw.split(b'\n', 1)
    h = header.split(); nv, nc = int(h[2]), int(h[3])

    # clause lists exactly as first-full.cnf states them
    clauses = []
    for line in body.split(b'\n'):
        if not line:
            continue
        vals = [int(t) for t in line.split()]
        assert vals[-1] == 0
        clauses.append(vals[:-1])
    assert len(clauses) == nc, (len(clauses), nc)

    red = [k for k in range(len(PAIRS)) if rb[k//8] >> (k % 8) & 1]
    print('red edges in clean.red.bits:', len(red))
    adj = [set() for _ in range(N)]
    for k in red:
        x, y = PAIRS[k]
        adj[x].add(y); adj[y].add(x)
    inv = invariants(adj, 'm5 clean red graph')

    units = []
    for k, (x, y) in enumerate(PAIRS):
        e = 1 + 4*(x*(115-x)//2 + y-x-1)
        units.append(e if rb[k//8] >> (k % 8) & 1 else -e)
    allc = clauses + [[u] for u in units]
    data = b'p cnf %d %d\n' % (nv, len(allc)) + b''.join(
        (' '.join(map(str, c)) + ' 0\n').encode() for c in allc)
    h2 = hashlib.sha256(data).hexdigest()
    print('rebuilt pinned_sha256', h2, 'matches m5 record:', h2 == rec['pinned_sha256'])
    assert h2 == rec['pinned_sha256'], (h2, rec['pinned_sha256'])
    pin = HERE/'m5_pinned.cnf'
    pin.write_bytes(data)

    proof = HERE/'m5_pinned.drat'
    r = subprocess.run([K, str(pin), str(proof)], capture_output=True, text=True)
    out = r.stdout + r.stderr
    st = [l for l in out.splitlines() if l.startswith('s ')]
    st = st[0][2:].strip() if st else 'NOSTATUS'
    print('kissat:', st, [l.strip() for l in out.splitlines() if l.startswith('c conflicts:') or l.startswith('c decisions:')])
    assert st == 'UNSATISFIABLE'
    v = subprocess.run([DT, str(pin), str(proof), '-c', str(HERE/'m5_core.cnf')],
                       capture_output=True, text=True)
    vt = (v.stdout + v.stderr).replace('\r', '\n')
    print('\n'.join(l for l in vt.splitlines() if l.startswith('s ') or 'in core' in l))
    assert 's VERIFIED' in vt

    # independence numbers of m5's graph, DRAT-checked
    rep = {}
    for k in range(15, 19):
        st2 = solve(build([(i, j) for i, j in itertools.combinations(range(N), 2) if j in adj[i]], N, k),
                    f'm5_at{k}', 'probe')['solver_status']
        print('alpha >= %d ? %s' % (k, st2))
        if st2 != 'SATISFIABLE':
            break
    Wm = adj[1] | adj[2] | adj[3]
    D = set(range(N)) - Wm - {1, 2, 3}
    json.dump({'pinned_sha256': h2, 'status': 'UNSAT_VERIFIED',
               'drat_verified': True, 'alpha': k-1, 'invariants': inv,
               'mark_union': len(Wm), 'D': len(D),
               'core_sha256': hashlib.sha256((HERE/'m5_core.cnf').read_bytes()).hexdigest(),
               'drat_sha256': hashlib.sha256(proof.read_bytes()).hexdigest()},
              open(HERE/'m5_replay.json', 'w'), indent=1)
    print('wrote m5_replay.json')


main()
