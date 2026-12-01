#!/usr/bin/env bash
# Rebuild and validate the exact encodings. Optional: independently replay proof.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out .scratch logs
trap 'rm -f -- out/*.cnf .scratch/*.cnf .scratch/replay.drat' EXIT
python3 build_compact.py > logs/verify-build.log
python3 - <<'PY'
import hashlib
from pathlib import Path
local = Path('placements/1500.json')
assert local.exists()
for path in ['bin/kissat', 'bin/drat-trim']:
    assert Path(path).is_file()
print('Local placements and checker binaries present')
PY
python3 semantics_compact.py > logs/verify-semantics-compact.log
python3 check_combo.py > logs/verify-semantics-combo.log
python3 audit_encoding.py > logs/verify-independent-semantics.log
python3 - <<'PY'
import hashlib
import json
from pathlib import Path
for name in ('semantics-compact.json', 'semantics-combo.json', 'audit-encoding.json'):
    result = json.loads(Path(name).read_text())
    assert result['status'] == 'PASS', (name, result['status'])
for name, sha in [
    ('case1500-pos-D2-union-ge3.cnf', '4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441'),
    ('case1500-pos-portfolio-ge3.cnf', 'a730ff2dc2c06baefaeb6a2ce8b72056902c6e80d0cacee8d4bf606473bac21e'),
]:
    assert hashlib.sha256(Path('out', name).read_bytes()).hexdigest() == sha
print('PASS: all generated semantic tests and independent recurrence check')
PY
for name in case1500-pos-D2-union-ge3.cnf case1500-pos-portfolio-ge3.cnf; do
    gzip -cd "targets/$name.gz" | cmp "out/$name" -
done
python3 collect_results.py > logs/verify-collected-measurements.log
printf 'ALL ENCODING CHECKS PASSED; compressed targets match rebuilt CNFs\n'
if [ "$#" -gt 0 ]; then
    case "$1" in
        --replay)
            [ "$#" -eq 2 ] || { printf 'usage: bash verify.sh [--replay CERTIFICATE.drat.gz]\n' >&2; exit 2; }
            [ -f "$2" ] || { printf 'certificate not found: %s\n' "$2" >&2; exit 2; }
            gzip -cd "$2" > .scratch/replay.drat
            printf '%s  %s\n' 9add8a1e9edd8a715b4f233aadedf9cc7b6b5bfe580bc5c8e708c1e4ba28c2dd .scratch/replay.drat | sha256sum -c -
            [ "$(stat -c%s .scratch/replay.drat)" = 768673216 ]
            # Ordinary full backward DRAT replay, same standard as the accepted
            # original positive branch. This does not pretend the failed strict
            # addition-only RUP resource trial succeeded.
            bin/drat-trim out/case1500-pos-portfolio-ge3.cnf .scratch/replay.drat -t 900 > logs/verify-independent-drat.log 2>&1
            python3 - <<'PY'
from pathlib import Path
log = Path('logs/verify-independent-drat.log').read_text()
lines = log.replace('\r', '\n').splitlines()
assert lines.count('s VERIFIED') == 1, lines
assert 's NOT VERIFIED' not in lines
assert any('0 RAT lemmas in core' in line for line in lines), lines
assert not any('WARNING' in line.upper() or 'ERROR' in line.upper() for line in lines), lines
print('drat-trim output gate: VERIFIED, 0 RAT in core, no warnings/errors')
PY
            printf 'INDEPENDENT CERTIFICATE REPLAY: s VERIFIED\n'
            ;;
        *) printf 'usage: bash verify.sh [--replay CERTIFICATE.drat.gz]\n' >&2; exit 2 ;;
    esac
fi
