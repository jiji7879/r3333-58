#!/usr/bin/env python3
"""Rebuild and replay all fifteen guarded-counter certificates."""
import argparse, hashlib, json
from pathlib import Path
import subprocess, tempfile

PKG = Path(__file__).resolve().parent
REPO_DEFAULT_CHECKER = PKG.parents[1] / '.ultramath/smx2ohdb1/m6/bin/drat-trim'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_source(path):
    steps = {}
    k = None
    for line in path.read_text().splitlines():
        if line.startswith('STEP '):
            _, ktext, old, new = line.split()
            k = int(ktext)
            steps[k] = {'old': int(old), 'new': int(new), 'inputs': [], 'clauses': []}
        elif line.startswith('INPUT '):
            _, i, atom = line.split()
            steps[k]['inputs'].append(int(atom))
        elif line and not line.startswith(('p ', 'c ')):
            steps[k]['clauses'].append(tuple(map(int, line.split()[:-1])))
    assert len(steps) == 15
    for step in steps.values():
        assert len(step['inputs']) == 41
    return steps


def cell(top, k, d, j):
    index = 2*j if d == 0 else 2*j+1 if d == 1 else d*k+j
    return top + 1 + index


def at_most_13(inputs, top):
    """Fresh direct counter, same shape as SequentialCounter.regular at k=13."""
    x, k, n = inputs, 13, len(inputs)
    out = []
    for d in range(n-k):
        for j in range(k):
            if j == 0:
                out.append((-x[d+j], cell(top,k,d,j)))
            else:
                out.append((-x[d+j], -cell(top,k,d,j-1), cell(top,k,d,j)))
            if d+1 < n-k:
                out.append((-cell(top,k,d,j), cell(top,k,d+1,j)))
        out.append((-x[d+k], -cell(top,k,d,k-1)))
    return out


def write(path, clauses):
    nv = max(abs(l) for c in clauses for l in c)
    path.write_text(f'p cnf {nv} {len(clauses)}\n' +
                    ''.join(' '.join(map(str,c))+' 0\n' for c in clauses))


def read_clauses(path):
    return [tuple(map(int,line.split()[:-1])) for line in path.read_text().splitlines()
            if line and not line.startswith(('p','c'))]


def checked_sat(cadical, path):
    r = subprocess.run([cadical, '-q', str(path)], capture_output=True, text=True, timeout=300)
    assert r.returncode == 10, (path, r.returncode, r.stdout[-1000:])
    model = {}
    for line in r.stdout.splitlines():
        if line.startswith('v '):
            for x in map(int, line.split()[1:]):
                if x:
                    model[abs(x)] = x > 0
    clauses = read_clauses(path)
    bad = next((c for c in clauses if not any(model.get(abs(l), False) == (l > 0) for l in c)), None)
    assert bad is None, (path, 'returned model falsifies a clause', bad)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--drat-trim', default=str(REPO_DEFAULT_CHECKER))
    ap.add_argument('--cadical', default='cadical')
    args = ap.parse_args()
    cert = json.loads((PKG/'certification.json').read_text())
    assert sha(PKG/'extracted.txt') == cert['extracted_sha256']
    steps = parse_source(PKG/'extracted.txt')
    records = cert['records']
    assert len(records) == 15
    checked = sat = 0
    with tempfile.TemporaryDirectory(prefix='.replay-', dir=PKG) as td:
        td = Path(td)
        for rec in records:
            k, step = rec['k'], steps[rec['k']]
            guard = step['old']+1
            assert guard == rec['guard']
            control = td/f'guard-{k}-control.cnf'
            query = td/f'guard-{k}-count-lt14.cnf'
            write(control, step['clauses']+[(guard,)])
            write(query, step['clauses']+[(guard,)]+at_most_13(step['inputs'],1000000+100000*k))
            assert sha(control) == rec['control_sha256'], f'control rebuild mismatch {k}'
            assert sha(query) == rec['query_sha256'], f'query rebuild mismatch {k}'
            packaged_proof = PKG/f'proofs/guard-{k}-count-lt14.drat'
            assert sha(packaged_proof) == rec['proof_sha256'], f'proof hash mismatch {k}'
            checked_sat(args.cadical, control)
            sat += 1
            r = subprocess.run([args.drat_trim, str(query), str(packaged_proof)],
                               capture_output=True, text=True, timeout=300)
            if not (r.returncode == 0 and 's VERIFIED' in r.stdout+r.stderr):
                raise AssertionError((k,r.returncode,r.stdout[-2000:],r.stderr[-2000:]))
            assert rec['emitted_clauses'] == len(step['clauses'])
            assert rec['at_most13_clauses'] == 743
            assert rec['query_clauses'] == len(step['clauses'])+744
            checked += 1
        # A real altered-CNF control must fail, not be quietly accepted as a proof.
        query = td/'guard-0-count-lt14.cnf'
        clauses = read_clauses(query)
        assert clauses
        c = list(clauses[0])
        assert c
        c[0] = -c[0]
        clauses[0] = tuple(c)
        write(td/'corrupt.cnf',clauses)
        proof = PKG/'proofs/guard-0-count-lt14.drat'
        r = subprocess.run([args.drat_trim,str(td/'corrupt.cnf'),str(proof)],
                           capture_output=True,text=True,timeout=300)
        assert r.returncode != 0 and 's VERIFIED' not in r.stdout, (r.returncode,r.stdout,r.stderr)
    out = {'source_sha_match': True,'controls_SAT_models_validated': sat,
           'drat_proofs_rebuilt_and_VERIFIED': checked,
           'corrupt_query_rejected': True,'status':'PASS'}
    print(json.dumps(out,indent=2))
    (PKG/'VERIFY.LOG').write_text(json.dumps(out,indent=2)+'\n')

if __name__ == '__main__':
    main()
