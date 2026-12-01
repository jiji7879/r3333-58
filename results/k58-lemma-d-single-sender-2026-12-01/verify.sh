#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(git -C "$HERE" rev-parse --show-toplevel)
export LEAN_PATH="$ROOT/lean:${LEAN_PATH:-}"
cd "$HERE"

python3 check_single_sender.py 2>&1 | tee check-single-sender.log
lean -o LemmaDSingleSender.olean LemmaDSingleSender.lean 2>&1 \
  | tee LemmaDSingleSender-build.log

python3 - <<'PY'
from pathlib import Path
import re
source = Path('LemmaDSingleSender.lean').read_text()
assert not re.search(r'^\s*(?:axiom|opaque)\s', source, re.M)
assert not re.search(r'\b(?:sorry|native_decide)\b', source)
expected = [
    'cpart_subset_outside',
    'degree_add_overlap_add_residual_le',
    'degree_add_overlap_add_residual_le_twenty_seven',
    'critical_overlap_add_residual_le_twelve',
    'degree_sixteen_overlap_add_residual_le_eleven',
    'outside_eq_cpart_of_tight',
    'partner_sixteen_and_outside_eq_cpart_of_boundary',
]
lines = Path('LemmaDSingleSender-build.log').read_text().splitlines()
wanted = [
    f"'K58.{name}' depends on axioms: [propext, Classical.choice, Quot.sound]"
    for name in expected
]
assert lines == wanted, (lines, wanted)
print('Source restrictions and all 7 foundational-axiom reports PASS')
PY

sha256sum LemmaDSingleSender.lean LemmaDSingleSender-build.log \
  check_single_sender.py check-single-sender.log verify.sh README.md \
  > SHA256SUMS
printf 'SHA-256 artifacts written to %s/SHA256SUMS\n' "$HERE"
