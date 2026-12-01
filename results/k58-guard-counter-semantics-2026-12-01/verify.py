#!/usr/bin/env python3
"""Rebuild and replay all 31 guarded counters and both final native counters."""
import argparse, hashlib, json
from pathlib import Path
import subprocess, tempfile

PKG = Path(__file__).resolve().parent
DEFAULT_CHECKER = PKG.parents[1] / '.ultramath/smx2ohdb1/m6/bin/drat-trim'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse(path, expected):
    steps, k = {}, None
    for line in path.read_text().splitlines():
        if line.startswith('STEP '):
            _, ktext, old, new = line.split()
            k = int(ktext)
            steps[k] = {'old': int(old), 'new': int(new), 'inputs': [], 'clauses': []}
        elif line.startswith('INPUT '):
            steps[k]['inputs'].append(int(line.split()[2]))
        elif line and not line.startswith(('p ', 'c ')):
            steps[k]['clauses'].append(tuple(map(int, line.split()[:-1])))
    assert len(steps) == expected, (path, len(steps), expected)
    for s in steps.values():
        assert s['inputs'] and s['clauses']
    return steps


def cell(top, k, d, j):
    index = 2*j if d == 0 else 2*j+1 if d == 1 else d*k+j
    return top + 1 + index


def at_most(inputs, bound, top):
    """Direct SequentialCounter.regular at the specified upper bound."""
    x, k, n = inputs, bound, len(inputs)
    assert 0 < k < n-1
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
            if line and line[0] not in ('p','c')]


def validate_model(cadical, path):
    r = subprocess.run([cadical,'-q',str(path)],capture_output=True,text=True,timeout=300)
    assert r.returncode == 10, (path,r.returncode,r.stdout[-1000:])
    model = {}
    for line in r.stdout.splitlines():
        if line.startswith('v '):
            for x in map(int,line.split()[1:]):
                if x: model[abs(x)] = x > 0
    bad = next((c for c in read_clauses(path)
                if not any(model.get(abs(l),False)==(l>0) for l in c)),None)
    assert bad is None,(path,bad)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--drat-trim', default=str(DEFAULT_CHECKER))
    ap.add_argument('--cadical', default='cadical')
    args = ap.parse_args()
    cert = json.loads((PKG/'certification.json').read_text())
    families = [
      ('retained','records',15,True,'extracted.txt','extracted_sha256',
       'queries','proofs','controls'),
      ('critical','critical_records',16,True,'extracted-critical.txt','critical_extracted_sha256',
       'critical-queries','critical-proofs','critical-controls'),
      ('final','final_records',2,False,'extracted-final.txt','final_extracted_sha256',
       'final-queries','final-proofs','final-controls'),
    ]
    sat = checked = 0
    first_query = first_proof = None
    with tempfile.TemporaryDirectory(prefix='.replay-',dir=PKG) as td:
        td = Path(td)
        for name,key,expected,guarded,source,sha_key,qdir,pdir,cdir in families:
            assert sha(PKG/source) == cert[sha_key]
            steps = parse(PKG/source,expected)
            records = cert[key]
            assert len(records) == expected
            for rec in records:
                num = rec['final_index']-46 if name == 'final' else rec['k']
                s = steps[num]
                floor = rec.get('floor',6 if name == 'final' else 14)
                guard = s['old']+1 if guarded else None
                if guarded:
                    assert guard == rec['guard']
                base = s['clauses']+([(guard,)] if guarded else [])
                extra = at_most(s['inputs'],floor-1,1000000+100000*num)
                control = td/f'{name}-{num}-control.cnf'
                query = td/f'{name}-{num}-count-lt{floor}.cnf'
                write(control,base)
                write(query,base+extra)
                assert sha(control) == rec['control_sha256'],(name,num,'control rebuild')
                assert sha(query) == rec['query_sha256'],(name,num,'query rebuild')
                proof = PKG/pdir/(f'final-{num}-count-lt6.drat' if name == 'final'
                                   else f'guard-{num}-count-lt{floor}.drat')
                assert sha(proof) == rec['proof_sha256'],(name,num,'proof hash')
                assert rec['query_clauses'] == len(base)+len(extra)
                if name != 'final':
                    assert rec['emitted_clauses'] == len(s['clauses'])
                if 'inputs' in rec:
                    assert rec['inputs'] == len(s['inputs'])
                validate_model(args.cadical,control)
                sat += 1
                r = subprocess.run([args.drat_trim,str(query),str(proof)],
                                   capture_output=True,text=True,timeout=300)
                if not (r.returncode == 0 and 's VERIFIED' in r.stdout+r.stderr):
                    raise AssertionError((name,num,r.returncode,r.stdout[-2000:],r.stderr[-2000:]))
                checked += 1
                if first_query is None:
                    first_query,first_proof = query,proof
        clauses = read_clauses(first_query)
        c = list(clauses[0]); c[0] = -c[0]; clauses[0] = tuple(c)
        write(td/'corrupt.cnf',clauses)
        r = subprocess.run([args.drat_trim,str(td/'corrupt.cnf'),str(first_proof)],
                           capture_output=True,text=True,timeout=300)
        assert r.returncode != 0 and 's VERIFIED' not in r.stdout,(r.returncode,r.stdout,r.stderr)
    out = {'source_sha_match':True,'controls_SAT_models_validated':sat,
           'drat_proofs_rebuilt_and_VERIFIED':checked,'corrupt_query_rejected':True,
           'status':'PASS'}
    print(json.dumps(out,indent=2))
    (PKG/'VERIFY.LOG').write_text(json.dumps(out,indent=2)+'\n')

if __name__ == '__main__':
    main()
