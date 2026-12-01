#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
PKG="$ROOT/results/k58-lemma-d-2026-12-01"
OUT="$ROOT/.scratch/lemma-d-package-verifier"
mkdir -p "$OUT"
python3 "$PKG/audit.py" | tee "$PKG/audit.log"
python3 "$PKG/parametric_check.py" | tee "$PKG/parametric-check.log"
export LEAN_PATH="$ROOT/lean:$ROOT/lean/replay/.catalogue/lib:$LEAN_PATH"
(cd "$PKG" && lean -o "$OUT/Axioms.olean" Axioms.lean) | tee "$PKG/lean-verify.log"
count=$(grep -Ec "^'K58\.[A-Za-z0-9_]+' depends on axioms: \[propext, Classical.choice, Quot.sound\]$" "$PKG/lean-verify.log")
[ "$count" -eq 18 ] || { echo "expected 18 accepted axiom lines, got $count" >&2; exit 1; }
[ "$(wc -l < "$PKG/lean-verify.log")" -eq 18 ] || { echo "unexpected Lean diagnostic" >&2; exit 1; }
python3 - "$ROOT" <<'PY'
from pathlib import Path
import re
import sys
source = (Path(sys.argv[1]) / 'lean/K58/LemmaD.lean').read_text()
assert not re.search(r'^\s*(?:axiom|opaque)\s', source, re.M)
assert not re.search(r'\b(?:sorry|native_decide)\b', source)
print('Lemma D: exact checks and 18 foundational-axiom declarations PASS')
PY
