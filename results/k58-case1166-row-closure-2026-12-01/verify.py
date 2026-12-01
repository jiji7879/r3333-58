#!/usr/bin/env python3
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import subprocess
import tempfile

REPO = Path(__file__).resolve().parents[2]
PKG = REPO / 'results/k58-case1166-row-closure-2026-12-01'
M = REPO / '.ultramath/smx40e671'
ROW = REPO / 'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf'
BASE_CNF = M / 'm3/base_pins.cnf'
BASE_GZ = M / 'm3/base_pins_binary.drat.gz'
BASE_SHA = '19b43d6c715832c9f5b1c60ecaf5fe094c1c6ee0ef1f13229ecd4c8b65bde3cb'
BASE_PROOF_SHA = '0e2407879f783fc7f84e4058547b865cc4d16470b5f39fe94f5180a7f94bdf8c'
BASE_GZ_SHA = '2b341885850327a0181df1366b66c1eb1ce36a324049ca012c0a1b461cf31dd7'
CHECKER = REPO / '.ultramath/smx2ohdb1/m6/bin/drat-trim'


def sha_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def sha_gzip(path, expected_bytes):
    h = hashlib.sha256()
    size = 0
    with gzip.open(path, 'rb') as f:
        while block := f.read(1 << 20):
            h.update(block)
            size += len(block)
    assert size == expected_bytes, (path, size, expected_bytes)
    return h.hexdigest()


def noncomment_lines(path):
    return [line.strip() for line in path.read_text().splitlines()
            if line.strip() and not line.lstrip().startswith('c ')]


def clause_data(path):
    lines = noncomment_lines(path)
    return lines[0], [tuple(map(int, line.split()[:-1])) for line in lines[1:]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check-proof', action='store_true', help='replay the bare-parent DRAT')
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location(
        'case_encoder', REPO / 'results/k58-pin-node-closures-2026-11-30/code/k58m7.py')
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    nv, row = K.parse_cnf(ROW)
    case = K.case_list(row)[1166]
    assert case == ('555', (1, 3, 6, 7, 12), (33, 35, 36, 37, 38), (46, 48, 49, 50, 51))
    Z = [0] + list(case[1]) + list(case[2]) + list(case[3])
    assert Z == [0, 1, 3, 6, 7, 12, 33, 35, 36, 37, 38, 46, 48, 49, 50, 51]
    units = list(K.case_pins(case))
    assert len(units) == 47
    raw = ROW.read_text().splitlines()
    h = next(i for i, line in enumerate(raw) if line.startswith('p '))
    body = '\n'.join(line.strip() for line in raw[h + 1:] if line.strip()) + '\n'
    base_text = f'p cnf {nv} {len(row) + 47}\n' + body + ''.join(f'{u} 0\n' for u in units)
    assert '\n'.join(noncomment_lines(BASE_CNF)) + '\n' == base_text
    assert sha_file(BASE_CNF) == BASE_SHA
    assert sha_file(BASE_GZ) == BASE_GZ_SHA
    assert sha_gzip(BASE_GZ, 244014380) == BASE_PROOF_SHA

    # All three Theorem-C guard identities and their proof/gzip round trips.
    edges = list(itertools.combinations(range(58), 2))
    EI = {e: i for i, e in enumerate(edges)}
    records = {
        18: (M / 'm1/formulas/row1166-x18.cnf', 'df7109caea4a48e2b652c278212ce61db8b77b05316426c48bb40bbc9c60ea3c',
             M / 'm1/drat/row1166-x18.drat.gz', '15d7817be89740137806fc2065b787e0c47034a82a4a29c8f88abc7d43ddae05',
             689303321, '98c2266d06c240782627dd1e851becea9c37be8b39264ebb541766ad5be180df'),
        19: (M / 'm2/work/x19.cnf', '693cf95fece46f88e1ed390105d433ed7cace5d66af222b956b778fc4e0b6fd2',
             M / 'm2/work/proof.drat.gz', 'eb03771604d7440814ad5907947203c326589d179f3c963ed6d9099354165c5d',
             689038621, 'fe6d94ee6c1b1822651e20224ac09e30f048f1fc9c25d5e57c79ce372badbd74'),
        20: (M / 'm3/row_x20_guard.cnf', 'fcb136cc9ecd831b6be55b981561dfdfcaea6a69ba64f62f9bcff3200bf0ee11',
             M / 'm3/proof_x20.drat.gz', 'b67a65c8b5bdd5433a8b4ad4635283f5dea04bcc61f32496f5ff3f327dfdee34',
             574781474, 'f2f2cc91814886571dd0ffac8baa801479a0b349ffdcf1ed0f0093064b1bda3f'),
    }
    for x, (cnf, cnf_sha, proof_gz, gz_sha, proof_bytes, proof_sha) in records.items():
        header, clauses = clause_data(cnf)
        assert header == 'p cnf 17847 169402' and len(clauses) == 169402
        assert sha_file(cnf) == cnf_sha
        _, row_clauses = clause_data(ROW)
        assert clauses[:169339] == row_clauses
        assert [c[0] for c in clauses[169339:169386]] == units
        expected = [frozenset(-(4 * EI[tuple(sorted((x, y)))] + 2) for y in Z if y != z) for z in Z]
        assert len(expected) == 16 and [frozenset(c) for c in clauses[169386:]] == expected
        assert sha_file(proof_gz) == gz_sha
        assert sha_gzip(proof_gz, proof_bytes) == proof_sha

    for log in ('base-drat.log', 'x18-drat.log', 'x19-drat.log', 'x20-drat.log'):
        text = (PKG / log).read_text()
        assert 's VERIFIED' in text and '0 RAT lemmas in core' in text

    old = set()
    for name in ('rup58754.json', 'ac40425.json', 'direct18.json', 'bare-core-222.json', 'new-cases.json'):
        old.update(json.loads((REPO / 'results/k58-pin-node-closures-2026-11-30' / name).read_text()))
    old.update({13319, 63495})
    old.update(json.loads((REPO / 'results/k58-new-hard-parents-2026-11-30/new-cases.json').read_text()))
    old.add(1634)
    assert len(old) == 65787 and 1166 not in old
    assert len(old | {1166}) == 65788

    output = {'status': 'PASS', 'case': 1166, 'bare_formula_normalized_identical': True,
              'guard_formulas_and_all_proof_hashes': True, 'new_total_exclusions': 65788,
              'effective_cases_remaining': 28740, 'hard_parents_remaining': 8063,
              'all_four_retained_checks': 's VERIFIED'}
    if args.check_proof:
        os.makedirs(REPO / '.scratch/case1166-verify', exist_ok=True)
        with tempfile.TemporaryDirectory(dir=REPO / '.scratch/case1166-verify') as td:
            proof = Path(td) / 'base.drat'
            with gzip.open(BASE_GZ, 'rb') as src, proof.open('wb') as dst:
                while block := src.read(1 << 20):
                    dst.write(block)
            run = subprocess.run([str(CHECKER), str(BASE_CNF), str(proof), '-t', '1200'],
                                 capture_output=True, text=True)
            (PKG / 'base-rerun.log').write_text(run.stdout + run.stderr)
            assert run.returncode == 0 and 's VERIFIED' in run.stdout, (run.returncode, run.stdout[-1000:])
            output['fresh_base_drat_check'] = 's VERIFIED'
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    main()
