import collections
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile

REPO = Path(__file__).resolve().parents[2]
M6 = REPO / '.ultramath/smx2ohdb1/m6'
OUT = REPO / '.scratch/verify-hard45'
OUT.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location('case_encoder', REPO / 'results/k58-pin-node-closures-2026-11-30/code/k58m7.py')
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
nv, row_clauses = K.parse_cnf(REPO / 'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf')
cases = K.case_list(row_clauses)
assert len(cases) == 125248
raw_lines = (REPO / 'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf').read_text().splitlines()
ihead = next(i for i,l in enumerate(raw_lines) if l.startswith('p '))
nvbase = int(raw_lines[ihead].split()[2])
base_body = '\n'.join(l.strip() for l in raw_lines[ihead+1:] if l.strip()) + '\n'
assert base_body.count('\n') == len(row_clauses)

recs = {}
for line in (M6/'data/records.jsonl').read_text().splitlines():
    r = json.loads(line)
    if r['result'] == 'UNSAT' and r.get('verified'):
        recs[(r['case'], r['kind'])] = r
summary = json.loads((M6/'data/audit_summary.json').read_text())
new_ids = set(summary['new_closures'])
assert len(new_ids) == 45
jobs = [(i, 'units') for i in sorted(new_ids | {1096, 1097})] + [(1100, 'pos'), (1100, 'neg')]
rows = []
plain_count = 0
with tempfile.TemporaryDirectory(dir=OUT) as td:
    td = Path(td)
    for num, (case_id, kind) in enumerate(jobs, 1):
        r = recs[(case_id, kind)]
        case = cases[case_id]
        assert r['A'] == list(case[1]) and r['C'] == list(case[2]) and r['D'] == list(case[3])
        units = list(K.case_pins(case))
        assert len(units) == 47
        extra = r.get('extra_clauses') or []
        if kind == 'units':
            assert extra == []
        else:
            assert extra
        body = ('p cnf %d %d\n' % (nvbase, len(row_clauses) + len(units) + len(extra)) + base_body +
                ''.join('%d 0\n' % lit for lit in units) +
                ''.join(' '.join(map(str, clause)) + ' 0\n' for clause in extra))
        expected = r['cnf_sha256']
        assert hashlib.sha256(body.encode()).hexdigest() == expected, (case_id, kind)
        cnf = td / ('%05d-%s.cnf' % (case_id, kind))
        cnf.write_text(body)
        name = '%s%d_v1.drat.gz' % (kind, case_id)
        proof_gz = M6 / 'data/proofs' / name
        assert proof_gz.is_file(), proof_gz
        proof = td / (name[:-3])
        with gzip.open(proof_gz, 'rb') as src, proof.open('wb') as dst:
            while True:
                block = src.read(1 << 20)
                if not block: break
                dst.write(block)
        proof_sha = hashlib.sha256(proof.read_bytes()).hexdigest()
        assert proof_sha == r['proof_sha256'], (case_id, kind)
        verdict = subprocess.run([str(M6/'bin/drat-trim'), str(cnf), str(proof), '-t', '1200'],
                                 capture_output=True, text=True)
        ok = 's VERIFIED' in verdict.stdout
        assert ok, (case_id, kind, verdict.returncode, verdict.stdout[-1000:], verdict.stderr[-1000:])
        rows.append({'case': case_id, 'kind': kind, 'cnf_sha256': expected,
                     'proof_sha256': proof_sha, 'proof_bytes': r['proof_bytes'],
                     'drat_verified': ok})
        plain_count += 1
        print('%2d/49 case %5d %-5s VERIFIED' % (num, case_id, kind), flush=True)
        cnf.unlink(); proof.unlink()
json.dump(rows, open(OUT/'verified-records.json', 'w'), indent=1)
assert len(rows) == 49
# Reconstruct the currently accepted pre-m6 union explicitly.
old = set()
for path in ('results/k58-pin-node-closures-2026-11-30/rup58754.json',
             'results/k58-pin-node-closures-2026-11-30/ac40425.json',
             'results/k58-pin-node-closures-2026-11-30/direct18.json',
             'results/k58-pin-node-closures-2026-11-30/bare-core-222.json'):
    old.update(json.loads((REPO/path).read_text()))
old.update({13319, 63495})
old.update(json.loads((REPO/'results/k58-pin-node-closures-2026-11-30/new-cases.json').read_text()))
assert len(old) == 65741
assert not new_ids & old
summary_out = {'new_closures': len(new_ids), 'formula_and_drat_verified_records': len(rows),
               'new_in_existing_union': len(new_ids & old), 'old_before_m6': len(old),
               'new_total_exclusions': len(old | new_ids),
               'effective_cases_remaining': 94528-len(old | new_ids),
               'hard_previous': 8110,
               'hard_now': 8110-len(new_ids),
               'new_555': sum(cases[i][0]=='555' for i in new_ids),
               'new_455': sum(cases[i][0]=='455' for i in new_ids)}
assert summary_out == {'new_closures': 45, 'formula_and_drat_verified_records': 49,
                       'new_in_existing_union': 0, 'old_before_m6': 65741,
                       'new_total_exclusions': 65786, 'effective_cases_remaining': 28742,
                       'hard_previous': 8110, 'hard_now': 8065,
                       'new_555': len(new_ids)-14, 'new_455': 14}
json.dump(summary_out, open(OUT/'summary.json', 'w'), indent=1)
print(json.dumps(summary_out, indent=2))
