#!/usr/bin/env python3
import hashlib
import importlib.util
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PKG = REPO / 'results/k58-bare-parent-open-2026-12-01'
ROW = REPO / 'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf'
RECORDS = {
    1149: (REPO / '.ultramath/smx47wwcm/m1/out/row1149_pinned.cnf',
           'b521d40df62c80ed6437892b27ef763f8dd66ec4851dc408c27f387263a5ee17',
           ('555', (1, 3, 6, 7, 12), (32, 35, 36, 37, 38), (44, 46, 47, 48, 49)), '1149-open-check.log'),
    1529: (REPO / '.ultramath/smx47wwcm/m2/row1529_pinned.cnf',
           'cfd0f5740a17994b17b2a11cb486f262b44c1e517726e768c1b389872a38871a',
           ('555', (1, 3, 6, 7, 12), (33, 34, 35, 36, 37), (46, 47, 48, 49, 50)), None),
    1553: (REPO / '.ultramath/smx47wwcm/m3/parent1553.cnf',
           'faac1b7ff2a7d4b3fa87d9e7701b6517c4a4e3fea6e53ae14364f9a05f38721d',
           ('555', (1, 3, 6, 7, 12), (30, 31, 32, 35, 36), (44, 45, 47, 49, 50)), '1553-open-check.log'),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def noncomments(path):
    return [line.strip() for line in path.read_text().splitlines()
            if line.strip() and not line.lstrip().startswith('c ')]


def main():
    spec = importlib.util.spec_from_file_location(
        'case_encoder', REPO / 'results/k58-pin-node-closures-2026-11-30/code/k58m7.py')
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    nv, row = K.parse_cnf(ROW)
    cases = K.case_list(row)
    raw = ROW.read_text().splitlines()
    h = next(i for i, line in enumerate(raw) if line.startswith('p '))
    body = '\n'.join(line.strip() for line in raw[h + 1:] if line.strip()) + '\n'
    for case, (cnf, cnf_sha, expected_case, control) in RECORDS.items():
        assert cases[case] == expected_case
        units = list(K.case_pins(cases[case]))
        assert len(units) == 47
        expected = f'p cnf {nv} {len(row) + 47}\n' + body + ''.join(f'{u} 0\n' for u in units)
        assert '\n'.join(noncomments(cnf)) + '\n' == expected
        assert sha(cnf) == cnf_sha
        log = (PKG / f'{case}-cadical.log').read_text()
        assert 'exit 0' in log and 's SATISFIABLE' not in log and 's UNSATISFIABLE' not in log
        assert 'total real time since initialization:' in log and '600.00' in log
        if control:
            control_text = (PKG / control).read_text()
            assert 's NOT VERIFIED' in control_text and 'c ERROR: no conflict' in control_text
        print(f'case {case}: bare formula + controlled OPEN record PASS')
    old = set()
    for name in ('rup58754.json', 'ac40425.json', 'direct18.json', 'bare-core-222.json', 'new-cases.json'):
        old.update(json.loads((REPO / 'results/k58-pin-node-closures-2026-11-30' / name).read_text()))
    old.update({13319, 63495})
    old.update(json.loads((REPO / 'results/k58-new-hard-parents-2026-11-30/new-cases.json').read_text()))
    old.update({1634, 1166, 1825, 1828})
    assert len(old) == 65790
    assert not ({1149, 1529, 1553} & old)
    print(json.dumps({'status': 'PASS', 'new_exclusions': 0,
                      'total_exclusions': 65790, 'effective_cases_remaining': 28738,
                      'hard_parents_remaining': 8061}, indent=2))


if __name__ == '__main__':
    main()
