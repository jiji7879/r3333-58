#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
ROW=../../../research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf
sha256sum "$ROW"
python3 -B audit_encoding.py > audit-run.log
python3 -B audit_symmetry.py > symmetry-run.log
mkdir -p comparison/out
{
  echo 'Update-7 exporter versus independent builder'
  for k in 199.62 0.0; do
    python3 -B comparison/near_split.py export --parent 1500 --x 18 --case "$k" \
      --formula "$ROW" --out comparison/out
    cmp "comparison/out/1500_x18_case${k}.cnf" "evidence/1500_x18_case${k}.cnf"
    echo "cmp $k: IDENTICAL"
  done
} > comparison/export-check.log 2>&1
sha256sum comparison/out/*.cnf evidence/*.cnf evidence/*.json \
  audit_encoding.py audit_symmetry.py REPORT.md verify.sh > SHA256SUMS
cat comparison/export-check.log
printf 'PASS: encoding, counter, orbit, and aux-symmetry audits; no solver verdict\n'
