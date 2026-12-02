#!/usr/bin/env python3
"""Exact t-vertex extension oracle with DRAT certificates.

Given a valid 4-colouring C of K_n (no monochromatic triangle), decide exactly
whether it extends to a valid 4-colouring of K_{n+t}, and certify the answer.

Reduction.  New vertices x_1..x_t.  Variables
    y[i][u][c]  (u an old vertex)  : colour of edge x_i u is c
    z[i][j][c]  (i<j)              : colour of edge x_i x_j is c
Clauses, which are exactly "no monochromatic triangle":
  (1) each vertex has exactly one colour on each incident new edge;
  (2) for every old edge uv of colour c:  ~y[i][u][c] v ~y[i][v][c]        (x_i,u,v)
  (3) for i<j, colour c, old u:           ~z[i][j][c] v ~y[i][u][c] v ~y[j][u][c]
  (4) for i<j<l, colour c:                ~z[i][j][c] v ~z[i][l][c] v ~z[j][l][c]
Triangles with no new vertex are already absent in C.  UNSAT therefore means:
no valid colouring of K_{n+t} restricts to C on the old n vertices.

CLI:  python3 ora2.py FILE [-t T] [--tag TAG] [--quiet]
Exit 0 = extension found (written next to the cnf), 1 = UNSAT-VERIFIED,
     2 = UNSAT but proof failed, 3 = bad input, 4 = solver trouble.
"""
import os, sys, subprocess, json

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../..'))
VERIFY = os.path.join(REPO, 'tools', 'verify_coloring.py')
CAD = '/opt/lean/bin/cadical'
DRAT = os.path.join(REPO, '.scratch/tools/drat-trim/drat-trim')
WORK = os.path.join(HERE, 'work')
K = 4


def load(path):
    tok = open(path).read().split()
    n, k = int(tok[0]), int(tok[1])
    v = list(map(int, tok[2:2 + n * n]))
    if len(v) != n * n:
        raise ValueError('bad file %s' % path)
    return n, k, [v[i * n:(i + 1) * n] for i in range(n)]


def defect(M, n):
    bad = 0
    ex = None
    for i in range(n - 2):
        Mi = M[i]
        for j in range(i + 1, n - 1):
            c = Mi[j]
            Mj = M[j]
            for l in range(j + 1, n):
                if c == Mj[l] and c == Mi[l]:
                    bad += 1
                    if ex is None:
                        ex = (i, j, l, c)
    return bad, ex


def build(n, M, t):
    """return (nv, clauses, decoder-info); variable numbering 1-based"""
    nv = 0

    def new():
        nonlocal nv
        nv += 1
        return nv

    y = [[[new() for _ in range(K)] for _ in range(n)] for _ in range(t)]
    z = [[[0] * K for _ in range(t)] for _ in range(t)]
    for i in range(t):
        for j in range(i + 1, t):
            for c in range(K):
                z[i][j][c] = new()
    cls = []
    for i in range(t):
        for u in range(n):
            cls.append([y[i][u][c] for c in range(K)])
            for a in range(K):
                for b in range(a + 1, K):
                    cls.append([-y[i][u][a], -y[i][u][b]])
    for i in range(t):
        for j in range(i + 1, t):
            cls.append([z[i][j][c] for c in range(K)])
            for a in range(K):
                for b in range(a + 1, K):
                    cls.append([-z[i][j][a], -z[i][j][b]])
    for c in range(K):
        for u in range(n):
            for v in range(u + 1, n):
                if M[u][v] == c:
                    for i in range(t):
                        cls.append([-y[i][u][c], -y[i][v][c]])
    for i in range(t):
        for j in range(i + 1, t):
            for c in range(K):
                for u in range(n):
                    cls.append([-z[i][j][c], -y[i][u][c], -y[j][u][c]])
    for i in range(t):
        for j in range(i + 1, t):
            for l in range(j + 1, t):
                for c in range(K):
                    cls.append([-z[i][j][c], -z[i][l][c], -z[j][l][c]])
    return nv, cls, (y, z)


def write_dimacs(path, nv, cls):
    with open(path, 'w') as f:
        f.write('p cnf %d %d\n' % (nv, len(cls)))
        f.write('\n'.join(' '.join(map(str, c)) + ' 0' for c in cls))
        f.write('\n')


def extend_matrix(n, M, t, model, info):
    y, z = info
    pos = set(l for l in model if l > 0)
    N = n + t
    A = [[0] * N for _ in range(N)]
    for i in range(n):
        for j in range(n):
            A[i][j] = M[i][j]
    for i in range(t):
        for u in range(n):
            for c in range(K):
                if y[i][u][c] in pos:
                    A[u][n + i] = A[n + i][u] = c
                    break
    for i in range(t):
        for j in range(i + 1, t):
            for c in range(K):
                if z[i][j][c] in pos:
                    A[n + i][n + j] = A[n + j][n + i] = c
                    break
    return A


def write_col(path, A):
    N = len(A)
    with open(path, 'w') as f:
        f.write('%d %d\n' % (N, K))
        f.write('\n'.join(' '.join(map(str, A[i])) for i in range(N)))
        f.write('\n')


def oracle(path, t=1, tag=None, timeout=3600, keep_cnf=True, quiet=True):
    tag = tag or os.path.splitext(os.path.basename(path))[0]
    n, k, M = load(path)
    d, ex = defect(M, n)
    if d:
        return dict(tag=tag, file=path, n=n, verdict='BAD-INPUT', defect=d, example=ex)
    os.makedirs(WORK, exist_ok=True)
    cnf = os.path.join(WORK, tag + '.cnf')
    proof = os.path.join(WORK, tag + '.drat')
    nv, cls, info = build(n, M, t)
    write_dimacs(cnf, nv, cls)
    if os.path.exists(proof):
        os.remove(proof)
    r = subprocess.run([CAD, '-q', cnf, proof], capture_output=True, text=True, timeout=timeout)
    if r.returncode == 10:
        # re-solve with pysat to recover a model
        from pysat.solvers import Cadical153
        with Cadical153(bootstrap_with=cls) as s:
            assert s.solve()
            model = s.get_model()
        A = extend_matrix(n, M, t, model, info)
        out = os.path.join(WORK, '%s_EXT%d.col' % (tag, t))
        write_col(out, A)
        v = subprocess.run([sys.executable, VERIFY, out], capture_output=True, text=True)
        return dict(tag=tag, file=path, n=n, t=t, verdict='SAT', out=out,
                    verify=v.stdout.strip(), exit=v.returncode)
    if r.returncode != 20:
        return dict(tag=tag, file=path, n=n, t=t, verdict='SOLVER-FAIL', rc=r.returncode)
    chk = subprocess.run([DRAT, cnf, proof], capture_output=True, text=True, timeout=timeout)
    ok = 's VERIFIED' in chk.stdout
    size = os.path.getsize(proof) if os.path.exists(proof) else 0
    res = dict(tag=tag, file=path, n=n, t=t,
               verdict='UNSAT-VERIFIED' if ok else 'UNSAT-PROOF-FAIL',
               nvars=nv, nclauses=len(cls), drat_bytes=size)
    if not keep_cnf:
        for p in (cnf, proof):
            if os.path.exists(p):
                os.remove(p)
    return res


def main():
    args = sys.argv[1:]
    t = 1
    tag = None
    if '-t' in args:
        i = args.index('-t')
        t = int(args[i + 1])
        del args[i:i + 2]
    if '--tag' in args:
        i = args.index('--tag')
        tag = args[i + 1]
        del args[i:i + 2]
    for f in args:
        print(json.dumps(oracle(f, t, tag)), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
