#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
cd "$HERE"
ROOT=$(git rev-parse --show-toplevel)
python3 build_dpair.py > work/build.log
python3 verify_dpair.py | tee work/verify-encoding.log
python3 build_dfull.py > work/dfull-build.log
python3 verify_dfull.py | tee work/verify-dfull.log
export LEAN_PATH="$ROOT/lean:${LEAN_PATH:-}"
lean -o WallRowD.olean WallRowD.lean 2>&1 | tee work/lean-build.log
if rg -n '\bsorry\b|native_decide|^axiom ' WallRowD.lean; then
  echo 'forbidden proof construct found' >&2
  exit 1
fi
sha256sum WallRowD.lean work/lean-build.log work/06861-c18-dpair-dglobal.cnf \
  work/dpair-manifest.json work/verify-encoding.json work/06861-c18-dfull.cnf \
  work/dfull-manifest.json work/verify-dfull.json | tee work/final-sha256.txt
python3 - <<'PY2'
import gzip,hashlib,json
from pathlib import Path
pkg=Path.cwd(); work=pkg/'work'
for name in ('06861-c18-dpair-dglobal','06861-c18-dfull'):
    raw=(work/f'{name}.cnf').read_bytes()
    with gzip.open(work/f'{name}.cnf.gz','rb') as f:
        assert f.read()==raw,name
    print(name,'archive verified:',hashlib.sha256(raw).hexdigest())
runs=json.loads((work/'solver-receipts.json').read_text())
assert runs['input_unchanged']
for run in runs['runs']:
    assert run['status']=='UNKNOWN' and run['new_exclusions']==0
    assert not run['drat_replayed'] and run['incomplete_drat_deleted']
    assert run['cnf_sha256']=='be4d419509323419c4612a47ca78bd9c24fd1cfcf466b6ac2c6894813dd70883'
assert not list(work.glob('*.drat*'))
assert (work/'verify-dfull.json').is_file()
print('Two engine UNKNOWN receipts and deleted incomplete traces verified; row OPEN, exclusions 0')
PY2
