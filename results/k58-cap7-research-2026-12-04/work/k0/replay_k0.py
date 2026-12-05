#!/usr/bin/env python3
"""Generate all 92 k0 cases and independently replay their DRAT proofs."""
import concurrent.futures
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import subprocess
import time

HERE = Path(__file__).resolve().parent
for ROOT in HERE.parents:
    if (ROOT / '.git').exists():
        break
else:
    raise RuntimeError('cannot discover repository root')
SPEC = importlib.util.spec_from_file_location('k0c', HERE / 'k0_cert.py')
K = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(K)
OUT = ROOT / '.scratch/k58-cap7-k0-proof'
OUT.mkdir(exist_ok=True)
CHECKER = ROOT / '.ultramath/smx2ohdb1/m6/bin/drat-trim'
SOLVER = Path('/opt/lean/bin/cadical')
MANIFEST = OUT / 'replay.jsonl'


def write_jsonl(name, record):
    with name.open('a') as f:
        f.write(json.dumps(record, sort_keys=True) + '\n')


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def positive_control():
    raw, model, _ = K.solve((0, 6, 7, 11, 14))
    assert raw is True and model is not None, 'positive balanced U15 control is not SAT'
    _, deg = K.decode(model)
    assert all(sorted(v) == [4, 5, 5] for v in deg)
    print('positive control: SAT with balanced U15, profile (4,5,5)', flush=True)


def job(X):
    t = time.monotonic()
    tag = '_'.join(map(str, X))
    cnf_text = None
    # build is fast and deterministic; preserve a single exact formula.
    _, clauses, nv = K.build(X)
    cnf_text = [f'p cnf {nv} {len(clauses)}\n'] + [' '.join(map(str, c)) + ' 0\n' for c in clauses]
    cnf = OUT / f'k{tag}.cnf'
    cnf.write_text(''.join(cnf_text))
    proof = OUT / f'k{tag}.drat'
    if MANIFEST.exists() and proof.exists():
        proof_hash = sha(proof)
        for old in map(json.loads, MANIFEST.read_text().splitlines()):
            if (old['X0'] == list(X) and old['verified'] and old['cnf_sha256'] == sha(cnf)
                    and old['proof_sha256'] == proof_hash):
                print('reused verified case', old['X0'], flush=True)
                return old
    proc = subprocess.run([str(SOLVER), '-t', '1200', str(cnf), str(proof)],
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out = proc.stdout or ''
    record = {'X0': list(X), 'cnf': str(cnf.relative_to(ROOT)),
              'proof': str(proof.relative_to(ROOT)),
              'cnf_sha256': sha(cnf), 'proof_sha256': sha(proof),
              'returncode': proc.returncode, 'seconds': round(time.monotonic() - t, 3),
              'solver_last': out.strip().splitlines()[-1] if out.strip() else ''}
    record['verified'] = False
    if proc.returncode == 20 and proof.exists() and proof.stat().st_size > 0:
        check = subprocess.run([str(CHECKER), str(cnf), str(proof), '-t', '1200'],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        text = check.stdout or ''
        record['verified'] = (check.returncode == 0 and 's VERIFIED' in text)
        record['checker_last'] = text.strip().splitlines()[-1] if text.strip() else ''
    write_jsonl(MANIFEST, record)
    print(json.dumps(record, sort_keys=True), flush=True)
    return record


def main():
    positive_control()
    cases = [(0,)] + [(0, a, b) for a, b in itertools.combinations(range(1, 15), 2)]
    assert len(cases) == 92
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        records = list(pool.map(job, cases))
    assert [r['X0'] for r in records] == [list(X) for X in cases]
    summary = {'total': len(records), 'verified': sum(r['verified'] for r in records),
               'sat_or_unknown': [r['X0'] for r in records if not r['verified']]}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
    print(json.dumps(summary, indent=2, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
