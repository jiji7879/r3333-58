#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
python3 build_d3_pack.py --case 1553 --expect-base-sha faac1b7ff2a7d4b3fa87d9e7701b6517c4a4e3fea6e53ae14364f9a05f38721d > build.log
python3 measure_root.py > root-propagation.log
python3 shape_thresholds.py > shape-thresholds.log
python3 - <<'PY'
from pathlib import Path
import gzip,hashlib,json
pkg=Path.cwd()
m=json.loads((pkg/'manifest.json').read_text())
assert m['audit']['triangle_clauses_all_present']=={'checked':123424,'missing':0,'note':'4 * C(58,3) clauses; hG is literally in the CNF'}
expected_base='faac1b7ff2a7d4b3fa87d9e7701b6517c4a4e3fea6e53ae14364f9a05f38721d'
assert m['audit']['base_sha256']==expected_base
for b in m['branches']:
    for prefix,sha_key in [('plain','plain_sha256'),('d3','d3_sha256')]:
        f=pkg/b[prefix+'_cnf']
        assert hashlib.sha256(f.read_bytes()).hexdigest()==b[sha_key],(b['permutation'],prefix)
    zipped=pkg/'out'/f"case1553-rainbow{''.join(map(str,b['permutation']))}-d3.cnf.gz"
    with gzip.open(zipped,'rb') as f:
        assert f.read()==(pkg/b['d3_cnf']).read_bytes()
    print('branch',b['permutation'],'IDs and compressed exact formula PASS')
assert m['counter_check']['aux_vars']==276
assert m['counter_check']['clauses']==1059
assert len(m['counter_check']['small_parameter_exhaustive'])==28
runs=[json.loads(line) for line in (pkg/'pilot-results.jsonl').read_text().splitlines()]
assert len(runs)==6 and all(r['status']=='UNKNOWN' for r in runs)
assert not list(pkg.glob('*.drat*'))
assert len(json.loads((pkg/'root-propagation.json').read_text()))==13
print('Exactly six UNKNOWN pilots; all 28 small counter families reproduced; zero retained proof trace')
print('D3 pack is an exact encoding and a measured negative result, NOT an exclusion or a speed claim')
PY
