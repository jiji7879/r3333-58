#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
PKG="$ROOT/results/k58-lemma-d-instances-2026-12-01"
python3 "$PKG/verify_guards.py" --build | tee "$PKG/build.log"
python3 "$PKG/verify_results.py" | tee "$PKG/verify-results.log"
python3 - "$PKG" <<'PY'
from pathlib import Path
import gzip, hashlib, json, re, sys
pkg=Path(sys.argv[1])
summary=json.loads((pkg/'summary.json').read_text())
assert summary['status']=='ALL SIX FRESH DRAT REPLAYS PASS'
assert summary['new_parent_exclusions']==0
assert not summary['F20_used'] and not summary['theoremC_used_for_these_replays']
for r in summary['records']:
    cnf=pkg/r['cnf']
    raw=cnf.read_bytes()
    with gzip.open(str(cnf)+'.gz','rb') as f:
        archived=f.read()
    assert raw==archived
    assert hashlib.sha256(raw).hexdigest()==r['cnf_sha256']
    text=(pkg/r['log']).read_text()
    assert len(re.findall(r'^s VERIFIED$',text,re.M))==1
    assert 'c 0 RAT lemmas in core' in text
    assert 'returncode=0' in text and 'fresh_extended_formula_verdict=PASS' in text
assert 's VERIFIED' in (pkg/'independent-replay-1166-19.log').read_text()
assert 'fresh_extended_formula_verdict=PASS' in (pkg/'independent-replay-1166-19.log').read_text()
print('PASS: six exact compressed CNFs, six retained verdicts, independent 1166/F19 replay, no new exclusions')
PY
if [ "${1:-}" = '--replay-all' ]; then
  for case_id in 1166 1825 1828; do
    for x in 18 19; do
      python3 "$PKG/verify_guards.py" --replay "$case_id" "$x"
    done
  done
elif [ "$#" -ne 0 ]; then
  echo "usage: $0 [--replay-all]" >&2
  exit 2
fi
