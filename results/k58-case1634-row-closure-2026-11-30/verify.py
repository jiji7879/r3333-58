#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile

REPO = Path(__file__).resolve().parents[2]
PACKAGE = REPO / 'results/k58-case1634-row-closure-2026-11-30'
MEMBER = REPO / '.ultramath/smx3ie1g4/m2/work'
CNF = MEMBER / 'row1634_result/row1634.cnf'
RAW = MEMBER / 'run/row1634.drat'
GZ = MEMBER / 'row1634_result/row1634.drat.gz'
CHECKER = REPO / '.ultramath/smx2ohdb1/m6/bin/drat-trim'
CNF_SHA = 'e87fde003e2789ce356011f11cbf4478186d55b55543adf951d5824f5c746966'
PROOF_SHA = '0fa945f56174af130caddb586fa34064d851ca0081231984bbacb35823a4d4bd'
GZ_SHA = '70762a153e010e8413e5b811fd1bbef00c34ad8e0d5ab8c31bfd27f303b42feb'


def file_sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def gzip_sha(path):
    h = hashlib.sha256()
    with gzip.open(path, 'rb') as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check-proof', action='store_true', help='rerun drat-trim on the full 889 MB proof')
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location(
        'case_encoder', REPO / 'results/k58-pin-node-closures-2026-11-30/code/k58m7.py')
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    rowpath = REPO / 'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf'
    nv, clauses = K.parse_cnf(rowpath)
    cases = K.case_list(clauses)
    assert len(cases) == 125248
    assert cases[1634] == ('555', (1, 3, 6, 7, 12), (30, 32, 33, 35, 36), (45, 49, 50, 51, 52))
    raw_lines = rowpath.read_text().splitlines()
    header = next(i for i, line in enumerate(raw_lines) if line.startswith('p '))
    body = '\n'.join(line.strip() for line in raw_lines[header + 1:] if line.strip()) + '\n'
    units = list(K.case_pins(cases[1634]))
    assert len(units) == 47
    rebuilt = (f'p cnf {nv} {len(clauses) + len(units)}\n' + body +
               ''.join(f'{unit} 0\n' for unit in units)).encode()
    assert hashlib.sha256(rebuilt).hexdigest() == CNF_SHA
    assert rebuilt == CNF.read_bytes()

    if RAW.is_file():
        assert RAW.stat().st_size == 889123916
        assert file_sha(RAW) == PROOF_SHA
    assert file_sha(GZ) == GZ_SHA
    assert gzip_sha(GZ) == PROOF_SHA

    old = set()
    for name in ('rup58754.json', 'ac40425.json', 'direct18.json', 'bare-core-222.json', 'new-cases.json'):
        old.update(json.loads((REPO / 'results/k58-pin-node-closures-2026-11-30' / name).read_text()))
    old.update({13319, 63495})
    old.update(json.loads((REPO / 'results/k58-new-hard-parents-2026-11-30/new-cases.json').read_text()))
    assert len(old) == 65786 and 1634 not in old
    assert len(old | {1634}) == 65787

    retained = (PACKAGE / 'independent-drat.log').read_text()
    assert 's VERIFIED' in retained and '0 RAT lemmas in core' in retained
    output = {
        'status': 'PASS',
        'case': 1634,
        'formula_rebuilt_byte_identical': True,
        'cnf_sha256': CNF_SHA,
        'proof_sha256': PROOF_SHA,
        'gzip_sha256': GZ_SHA,
        'case_absent_from_previous_union': True,
        'new_total_exclusions': 65787,
        'effective_cases_remaining': 94528 - 65787,
        'hard_parents_remaining': 8128 - 64,
        'retained_independent_check': 's VERIFIED',
    }
    if args.check_proof:
        os.makedirs(REPO / '.scratch/case1634-verify', exist_ok=True)
        with tempfile.TemporaryDirectory(dir=REPO / '.scratch/case1634-verify') as td:
            proof = RAW
            if not proof.is_file():
                proof = Path(td) / 'row1634.drat'
                with gzip.open(GZ, 'rb') as src, proof.open('wb') as dst:
                    while block := src.read(1 << 20):
                        dst.write(block)
            run = subprocess.run([str(CHECKER), str(CNF), str(proof), '-t', '1200'],
                                 capture_output=True, text=True)
            (PACKAGE / 'drat-rerun.log').write_text(run.stdout + run.stderr)
            assert run.returncode == 0 and 's VERIFIED' in run.stdout, (run.returncode, run.stdout[-1000:])
            output['fresh_drat_check'] = 's VERIFIED'
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
