#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../.." && pwd)
cd "$HERE"
export LEAN_PATH="$ROOT/lean:$ROOT/lean/replay/.catalogue/lib:${LEAN_PATH:-}"
export PYTHONDONTWRITEBYTECODE=1
/usr/bin/time -f 'lean wall=%e user=%U sys=%S maxrss=%MKB' \
  lean BalancedGlobal.lean 2>&1 | tee lean-check.log
python3 root_support_bank.py | tee root_support_bank.log
python3 measure_extension.py > extension_counts.log
python3 audit_case_pins.py > case_pin_audit.log
python3 pair_overlap_receipt.py > pair_overlap_receipt.log
python3 centre_link_codegree.py > centre_link_codegree.log
python3 counter_semantics.py > counter_semantics.log
python3 - <<'PY'
import json
for path in ('root_support_bank.json', 'extension_counts.json', 'case_pin_audit.json',
             'pair_overlap_bound.json', 'centre_link_codegree.json', 'counter_semantics.json'):
    with open(path) as h:
        json.load(h)
print('JSON receipts parse: OK')
PY
sha256sum BalancedGlobal.lean lean-check.log root_support_bank.py \
  root_support_bank.json measure_extension.py extension_counts.json \
  audit_case_pins.py case_pin_audit.json pair_overlap_receipt.py \
  pair_overlap_bound.json centre_link_codegree.py centre_link_codegree.json \
  counter_semantics.py counter_semantics.json README.md > receipt-sha256.txt
cat receipt-sha256.txt
