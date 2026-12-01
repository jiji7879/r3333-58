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
PKG = REPO / 'results/k58-bare-parent-pilot-2026-12-01'
ROW = REPO / 'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf'
CHECKER = REPO / '.ultramath/smx2ohdb1/m6/bin/drat-trim'
RECORDS = {
    1825: {
        'cnf': REPO / '.ultramath/smx44pohy/m2/row1825_pinned.cnf',
        'cnf_sha256': 'afc7c0068bf82786722567db368970e7f006c109942366aab2a77fd4d97845a7',
        'gz': REPO / '.ultramath/smx44pohy/m2/row1825.drat.gz',
        'gz_sha256': '9c06f5174adfa8153bc83d3376b000dc7c77ccd576b8c537e3c5bbbe469765f1',
        'proof_sha256': 'c590adc07896f382778a8d872035e26378c6a86c57c1308b82617b7a289da3c2',
        'proof_bytes': 675820669,
        'tuple': ('555', (1, 3, 6, 7, 12), (32, 33, 34, 35, 36), (44, 49, 50, 51, 52)),
    },
    1828: {
        'cnf': REPO / '.ultramath/smx44pohy/m3/case1828/parent1828.cnf',
        'cnf_sha256': '64104b973fb9bc104023d60bfb815c9df17904cfa8ecde63c8c261462465ccdd',
        'canonical_sha256': '40f8f17dd9479bc8ee06deb0fba284d5b866ea6434fc893d7346439e93d049c1',
        'gz': REPO / '.ultramath/smx44pohy/m3/case1828/parent1828.drat.gz',
        'gz_sha256': 'fd51439b597b4b526f761b1f5bc4fb16762f0021c8b1d94676efcf6049d018cc',
        'proof_sha256': '0ca1a80f18d3a91cbd58fc94f7756f6a95b8328cdf036247be5ef7584de53b9b',
        'proof_bytes': 733290129,
        'tuple': ('555', (1, 3, 6, 7, 12), (32, 33, 34, 35, 36), (47, 49, 50, 51, 52)),
    },
}


def sha_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def noncomments(path):
    return [line.strip() for line in path.read_text().splitlines()
            if line.strip() and not line.lstrip().startswith('c ')]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', type=int, choices=sorted(RECORDS), help='also replay that case\'s full proof')
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location(
        'case_encoder', REPO / 'results/k58-pin-node-closures-2026-11-30/code/k58m7.py')
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    nv, row = K.parse_cnf(ROW)
    cases = K.case_list(row)
    assert len(cases) == 125248
    raw = ROW.read_text().splitlines()
    h = next(i for i, line in enumerate(raw) if line.startswith('p '))
    body = '\n'.join(line.strip() for line in raw[h + 1:] if line.strip()) + '\n'
    for case, rec in RECORDS.items():
        assert cases[case] == rec['tuple']
        units = list(K.case_pins(cases[case]))
        assert len(units) == 47
        expected = f'p cnf {nv} {len(row) + 47}\n' + body + ''.join(f'{u} 0\n' for u in units)
        actual = '\n'.join(noncomments(rec['cnf'])) + '\n'
        assert actual == expected, case
        assert hashlib.sha256(actual.encode()).hexdigest() == rec.get('canonical_sha256', rec['cnf_sha256'])
        assert sha_file(rec['cnf']) == rec['cnf_sha256']
        with gzip.open(rec['gz'], 'rb') as src:
            proof_hash = hashlib.sha256()
            size = 0
            while block := src.read(1 << 20):
                proof_hash.update(block)
                size += len(block)
        assert size == rec['proof_bytes'] and proof_hash.hexdigest() == rec['proof_sha256'], case
        assert sha_file(rec['gz']) == rec['gz_sha256']
        assert 's VERIFIED' in (PKG / f'{case}-drat.log').read_text()
        print(f'case {case}: formula + proof/gzip identities + retained verdict PASS')
    old = set()
    for name in ('rup58754.json', 'ac40425.json', 'direct18.json', 'bare-core-222.json', 'new-cases.json'):
        old.update(json.loads((REPO / 'results/k58-pin-node-closures-2026-11-30' / name).read_text()))
    old.update({13319, 63495})
    old.update(json.loads((REPO / 'results/k58-new-hard-parents-2026-11-30/new-cases.json').read_text()))
    old.update({1634, 1166})
    assert len(old) == 65788 and not ({1825, 1828} & old)
    assert len(old | {1825, 1828}) == 65790
    out = {'status': 'PASS', 'total_exclusions': 65790,
           'effective_cases_remaining': 28738, 'hard_parents_remaining': 8061}
    if args.case is not None:
        rec = RECORDS[args.case]
        os.makedirs(REPO / '.scratch/bare-parent-pilot', exist_ok=True)
        with tempfile.TemporaryDirectory(dir=REPO / '.scratch/bare-parent-pilot') as td:
            proof = Path(td) / 'proof.drat'
            with gzip.open(rec['gz'], 'rb') as src, proof.open('wb') as dst:
                while block := src.read(1 << 20):
                    dst.write(block)
            run = subprocess.run([str(CHECKER), str(rec['cnf']), str(proof), '-t', '1500'],
                                 capture_output=True, text=True)
            (PKG / f'{args.case}-rerun.log').write_text(run.stdout + run.stderr)
            assert run.returncode == 0 and 's VERIFIED' in run.stdout, (run.returncode, run.stdout[-1000:])
            out['fresh_drat_check'] = {'case': args.case, 'verdict': 's VERIFIED'}
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
