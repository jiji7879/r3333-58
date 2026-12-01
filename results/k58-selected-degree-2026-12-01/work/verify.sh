#!/usr/bin/env bash
set -euo pipefail
PKG=$(cd "$(dirname "$0")/.." && pwd)
ROOT=$(cd "$PKG/../.." && pwd)
OUT="$PKG/.scratch"
mkdir -p "$OUT"
export LEAN_PATH="$ROOT/lean:$ROOT/lean/replay/.catalogue/lib:${LEAN_PATH:-}"
lean -o "$OUT/RefinedRainbow.olean" "$PKG/work/RefinedRainbow.lean" 2>&1 | tee "$PKG/work/RefinedRainbow-build.log"
count=$(grep -Ec "^'K58\.[A-Za-z0-9_]+' depends on axioms: \[propext, Classical.choice, Quot.sound\]$" "$PKG/work/RefinedRainbow-build.log")
[ "$count" -eq 9 ] || { echo "expected 9 accepted axiom lines, got $count" >&2; exit 1; }
[ "$(wc -l < "$PKG/work/RefinedRainbow-build.log")" -eq 9 ] || { echo "unexpected Lean diagnostic" >&2; exit 1; }
(cd "$PKG" && python3 work/check_refined_rainbow.py) 2>&1 | tee "$PKG/work/check-refined-rainbow.log"
python3 - "$PKG/work/RefinedRainbow.lean" <<'PY'
from pathlib import Path
import re,sys
s=Path(sys.argv[1]).read_text()
assert not re.search(r'^\s*(?:axiom|opaque)\s',s,re.M)
assert not re.search(r'\b(?:sorry|native_decide)\b',s)
print('Selected-degree D: nine foundational-axiom reports and finite checks PASS')
PY
(cd "$PKG" && sha256sum -c work/SHA256SUMS)
