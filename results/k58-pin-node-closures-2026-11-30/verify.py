#!/usr/bin/env python3
import argparse
import collections
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CODE = HERE / 'code' / 'k58m7.py'
spec = importlib.util.spec_from_file_location('k58m7_packaged', CODE)
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)

records = json.loads((HERE / 'nodes.json').read_text())
assert len(records) == 81 and len({r['id'] for r in records}) == 81
nv, row = K.parse_cnf(REPO / 'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf')
cases = K.case_list(row)
assert len(cases) == 125248
case_bits = {}
for i, case in enumerate(cases):
    for lit in set(K.case_pins(case)):
        case_bits[lit] = case_bits.get(lit, 0) | (1 << i)
full = (1 << len(cases)) - 1

def decode(bits):
    out = []
    while bits:
        low = bits & -bits
        out.append(low.bit_length() - 1)
        bits ^= low
    return out

base_cache = {}
def base_body(path):
    if path not in base_cache:
        lines = (REPO / path).read_text().split('\n')
        i = next(i for i, line in enumerate(lines) if line.startswith('p '))
        nv = int(lines[i].split()[2])
        body = '\n'.join(line for line in lines[i + 1:] if line.strip()) + '\n'
        base_cache[path] = nv, body
    return base_cache[path]

for rec in records:
    assert len(rec['pins']) == len(set(rec['pins']))
    bits = full
    for lit in set(rec['pins']):
        bits &= case_bits[lit]
    assert decode(bits) == rec['coverage'], rec['id']
    nv0, body = base_body(rec['base'])
    text = 'p cnf %d %d\n' % (nv0, body.count('\n') + len(rec['pins'])) + body
    text += ''.join('%d 0\n' % lit for lit in rec['pins'])
    assert hashlib.sha256(text.encode()).hexdigest() == rec['cnf_sha256'], rec['id']

rup = set(json.loads((HERE / 'rup58754.json').read_text()))
ac = set(json.loads((HERE / 'ac40425.json').read_text()))
r18 = set(json.loads((HERE / 'direct18.json').read_text()))
bare = set(json.loads((HERE / 'bare-core-222.json').read_text()))
no_good = {13319, 63495}
assert (len(rup), len(ac), len(r18), len(bare)) == (58754, 40425, 18, 222)
assert len(bare & rup) == 17 and not bare & ac and not bare & r18
old = rup | ac | r18 | bare | no_good
all_cover = set().union(*(set(r['coverage']) for r in records))
new = all_cover - old
assert len(old) == 62573
assert len(all_cover) == 4509
assert new == set(json.loads((HERE / 'new-cases.json').read_text()))
assert len(new) == 3168
assert len(old | all_cover) == 65741
for rec in records:
    assert set(rec['new_coverage']) == set(rec['coverage']) - old
assert set().union(*(set(rec['new_coverage']) for rec in records)) == new
assert not {i for i in new if set(cases[i][1]) <= {1, 3, 6, 7, 12}}

out = {'status': 'PASS', 'nodes': 81, 'cnf_hashes_and_coverages': 81,
       'preexisting_union': len(old), 'new_exclusions': len(new),
       'combined_exclusions': len(old | all_cover),
       'effective_remaining': 94528 - len(old | all_cover), 'hard_parents_remaining': 8110,
       'new_by_shape': dict(collections.Counter(cases[i][0] for i in new))}

ap = argparse.ArgumentParser()
ap.add_argument('--proofs', action='store_true', help='also replay every retained DRAT proof')
args = ap.parse_args()
if args.proofs:
    drat = REPO / '.ultramath/smx2ohdb1/m7/bin/drat-trim'
    assert drat.is_file()
    checked = 0
    with tempfile.TemporaryDirectory(prefix='pin-node-proofs-', dir=REPO / '.scratch') as td:
        for rec in records:
            slug = rec['id'].replace('|', '_').replace(',', '-').replace(':', '_')
            candidates = [REPO / '.ultramath/smx2ohdb1/m7/work' / d / ('n_' + slug + '.drat.xz')
                          for d in ('camp2', 'had', 'pilot', 'camp3')]
            proof_xz = next((p for p in candidates if p.is_file()), None)
            assert proof_xz is not None, rec['id']
            proof = Path(td) / (slug + '.drat')
            with proof.open('wb') as fh:
                subprocess.run(['xz', '-d', '-c', '-T1', str(proof_xz)], stdout=fh, check=True)
            assert hashlib.sha256(proof.read_bytes()).hexdigest() == rec['proof_sha256'], rec['id']
            nv0, body = base_body(rec['base'])
            cnf = Path(td) / (slug + '.cnf')
            cnf.write_text('p cnf %d %d\n' % (nv0, body.count('\n') + len(rec['pins'])) + body +
                           ''.join('%d 0\n' % lit for lit in rec['pins']))
            assert hashlib.sha256(cnf.read_bytes()).hexdigest() == rec['cnf_sha256'], rec['id']
            verdict = subprocess.run([str(drat), str(cnf), str(proof)], capture_output=True, text=True)
            assert 's VERIFIED' in verdict.stdout + verdict.stderr, (rec['id'], verdict.stdout, verdict.stderr)
            proof.unlink()
            cnf.unlink()
            checked += 1
    out['drat_proofs_verified'] = checked
print(json.dumps(out, indent=2))
