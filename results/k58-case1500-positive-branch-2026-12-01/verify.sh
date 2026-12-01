#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
ROOT="$(cd ../.. && pwd)"
export LEAN_PATH="$ROOT/lean:${LEAN_PATH:-}"
python3 build_d_union.py > independent-build.log
python3 independent_check.py > independent-semantic-check.log
python3 build_branches.py > independent-branch-build.log
lean D2Outside.lean > independent-lean-check.log
python3 - "$ROOT" <<'PY'
import gzip, hashlib, json, sys
from pathlib import Path
repo=Path(sys.argv[1]); pkg=Path.cwd()
info=json.loads((pkg/'proofs/external-paths.json').read_text())
source=repo/info['repo_relative_gzip_path']
assert hashlib.sha256(source.read_bytes()).hexdigest()==info['gzip_sha256']
assert source.stat().st_size==info['gzip_bytes']
for name, expected in (
 ('case1500-base','56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e'),
 ('case1500-pos-D2-union-ge3','4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441'),
 ('case1500-neg-D2-union-ge3','222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9')):
    raw=(pkg/'out'/f'{name}.cnf').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==expected
    with gzip.open(pkg/'out'/f'{name}.cnf.gz','rb') as f:
        assert f.read()==raw,name
    print(name,'rebuilt/identity PASS')
text=(pkg/'logs/independent-positive-drat-trim.log').read_text()
assert 's VERIFIED' in text and '0 RAT lemmas in core' in text
assert 'proof_bytes=845474009' in text and 'checker_returncode=0' in text
assert f"proof_sha256={info['raw_sha256']}" in text
summary=json.loads((pkg/'final-summary.json').read_text())
assert summary['positive_branch_unsat_verified']
assert summary['new_hard_parent_exclusions']==0
assert summary['certified_new_exact_branch_exclusions']==1
assert summary['parent_equisatisfiable_with_negative_residual']
print('Positive branch and residual identities, independent replay receipt, and unchanged parent scope PASS')
PY
if [ "${1:-}" = --replay ]; then
  mkdir -p work
  gzip -cd "$ROOT/.ultramath/smx4rm4m3/m3/proofs/case1500-pos-D2-union-ge3.drat.gz" \
    > work/case1500-pos-D2-union-ge3.drat
  bash replay_branch.sh pos
  rm -f work/case1500-pos-D2-union-ge3.drat
elif [ "$#" -ne 0 ]; then
  echo "usage: $0 [--replay]" >&2
  exit 2
fi
