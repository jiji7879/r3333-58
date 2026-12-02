#!/usr/bin/env bash
set -euo pipefail
PKG=$(cd "$(dirname "$0")" && pwd)
PYTHON=${PYTHON:-python3}
ROOT=${K58_REPO_ROOT:-}
REPLAY=
WORK=
while [ "$#" -gt 0 ]; do
  case "$1" in
    --repo) ROOT=$2; shift 2 ;;
    --replay) REPLAY=$2; shift 2 ;;
    --work) WORK=$2; shift 2 ;;
    -h|--help)
      printf 'usage: bash verify.sh [--repo ROOT] [--work NEW_DIRECTORY] [--replay far-0.0.drat.gz]\n'
      exit 0 ;;
    *) printf 'unknown argument: %s\n' "$1" >&2; exit 2 ;;
  esac
done
if [ -z "$ROOT" ]; then
  ROOT=$(git -C "$PKG" rev-parse --show-toplevel)
fi
ROOT=$(cd "$ROOT" && pwd)
export K58_REPO_ROOT="$ROOT"
ROW="$ROOT/research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
JSON="$ROOT/.scratch/k58-row-update-7/K58-row-update-7/1500_x18.open.json"
[ -f "$ROW" ] || { printf 'missing frozen row: %s\nSee README.md/install_inputs.py.\n' "$ROW" >&2; exit 1; }
[ -f "$JSON" ] || { printf 'missing records: %s\nSee README.md/install_inputs.py.\n' "$JSON" >&2; exit 1; }
(
 cd "$PKG"
 sha256sum --quiet -c SHA256SUMS
)
"$PYTHON" -c 'import importlib.metadata as m; assert m.version("python-sat") == "1.9.dev22", m.version("python-sat")'
AUTOWORK=0
if [ -z "$WORK" ]; then
  mkdir -p "$ROOT/.scratch"
  WORK=$(mktemp -d "$ROOT/.scratch/k58-row-update7-verify.XXXXXX")
  AUTOWORK=1
elif [ -e "$WORK" ]; then
  printf -- '--work must name a new directory: %s\n' "$WORK" >&2
  exit 2
else
  mkdir -p "$WORK"
  WORK=$(cd "$WORK" && pwd)
fi
cleanup() {
  if [ "$AUTOWORK" = 1 ]; then rm -rf "$WORK"; fi
}
trap cleanup EXIT
mkdir -p "$WORK/members"
cp -a "$PKG/code/." "$WORK/members/"

printf '%s\n' '== exact near/far target reconstruction =='
(
 cd "$WORK/members/m2"
 "$PYTHON" build_near.py --row "$ROW" --open-json "$JSON" \
   --output near_1500_x18_199_62.cnf --manifest rebuilt.near_manifest.json \
   > rebuilt.near.log
)
(
 cd "$WORK/members/m3"
 "$PYTHON" build_far.py --output far-0.0.cnf > rebuilt.far.log
)
cp "$WORK/members/m2/near_1500_x18_199_62.cnf" \
   "$WORK/members/m1/evidence/1500_x18_case199.62.cnf"
cp "$WORK/members/m3/far-0.0.cnf" \
   "$WORK/members/m1/evidence/1500_x18_case0.0.cnf"
cmp "$WORK/members/m3/far-0.0.cnf" \
    "$WORK/members/m1/evidence/1500_x18_case0.0.cnf"
cmp "$WORK/members/m2/near_1500_x18_199_62.cnf" \
    "$WORK/members/m1/evidence/1500_x18_case199.62.cnf"

printf '%s\n' '== encoding, all-input counters and tail orbits =='
# Do not use the preserved member wrapper's depth-sensitive ../../../ path.
# Supply exact absolute inputs instead; the two exported audit scripts are
# otherwise unchanged apart from their explicit repository-root adapter.
(
 cd "$WORK/members/m1"
 "$PYTHON" audit_encoding.py > audit-run.log
 "$PYTHON" audit_symmetry.py > symmetry-run.log
 mkdir -p comparison/out
 for k in 199.62 0.0; do
   "$PYTHON" comparison/near_split.py export --parent 1500 --x 18 --case "$k" \
     --formula "$ROW" --out comparison/out
   cmp "comparison/out/1500_x18_case${k}.cnf" "evidence/1500_x18_case${k}.cnf"
 done
) > "$WORK/m1.log"
cmp "$WORK/members/m1/evidence/identity.json" "$PKG/code/m1/evidence/identity.json"
cmp "$WORK/members/m1/evidence/symmetry.json" "$PKG/code/m1/evidence/symmetry.json"

printf '%s\n' '== bounded UNKNOWN receipt, not a near proof =='
(
 cd "$WORK/members/m2"
 "$PYTHON" audit_run.py > audit_run.rebuilt.log
)
cmp "$WORK/members/m2/near_audit.json" "$PKG/code/m2/near_audit.json"

printf '%s\n' '== full F18/F19/F20 model-symmetry audit =='
(
 cd "$WORK/members/m5"
 "$PYTHON" symmetry_audit.py > audit_stdout.json
)
cmp "$WORK/members/m5/receipt.json" "$PKG/code/m5/receipt.json"

printf '%s\n' '== Lemma D/Theorem C executable semantics =='
(
 cd "$WORK/members/m4"
 "$PYTHON" semantic_checks.py > semantic_checks.rebuilt.log
 "$PYTHON" guard_semantics.py > guard_semantics.rebuilt.log
)
cmp "$WORK/members/m4/semantic_checks.json" "$PKG/code/m4/semantic_checks.json"
cmp "$WORK/members/m4/guard_semantics.json" "$PKG/code/m4/guard_semantics.json"

printf '%s\n' '== 24-formula forced-catalogue family and structural replays =='
(
 cd "$WORK/members/m6"
 "$PYTHON" forced_core.py selftest > selftest.json
 cmp selftest.json "$PKG/code/m6/selftest.json"
 "$PYTHON" forced_core.py manifest > manifest.json
 cmp manifest.json "$PKG/code/m6/manifest.json"
 "$PYTHON" forced_core.py manifest --scheme fixed24 > manifest_fixed24.json
 cmp manifest_fixed24.json "$PKG/code/m6/manifest_fixed24.json"
 "$PYTHON" forced_core.py emit-one --scheme fixed24 --orientation 0 --kind U \
   --out near199_62_fixed00_U.cnf > emit-fixed.log
 "$PYTHON" audit_emitted.py --fixed > artifact_fixed_audit.json
 cmp artifact_fixed_audit.json "$PKG/code/m6/artifact_fixed_audit.json"
 "$PYTHON" forced_core.py emit-one --scheme rotated36 --orientation 12 --kind U \
   --out near199_62_o12_U.cnf > emit-rotated.log
 "$PYTHON" audit_emitted.py > artifact_audit.json
 cmp artifact_audit.json "$PKG/code/m6/artifact_audit.json"
)

printf '%s\n' '== 154-record arithmetic and six-parent reference identities =='
(
 cd "$WORK/members/m8"
 "$PYTHON" near_core_audit.py "$JSON" --json near_core_arithmetic.json
 cmp near_core_arithmetic.json "$PKG/code/m8/near_core_arithmetic.json"
 "$PYTHON" independent_check.py "$JSON" near_core_arithmetic.json --row "$ROW" \
   > independent_check.log
 cmp independent_check.log "$PKG/code/m8/independent_check.log"
)
(
 cd "$WORK/members/m7"
 "$PYTHON" verify_branch_identities.py > branch-verify.log
 cmp branch-verify.log "$PKG/code/m7/branch-verify.log"
 cmp branch-identities.json "$PKG/code/m7/branch-identities.json"
)

printf '%s\n' '== palette quotient: conditional gadget transfer but exact root obstruction =='
# These are symlinks only within the temporary verification directory: the
# palette audits independently read rebuilt formulas, not original swarm data.
mkdir -p "$WORK/semantic-root/.ultramath/smx5jyx8o"
ln -s "$ROOT/research" "$WORK/semantic-root/research"
ln -s "$WORK/members/m6" "$WORK/semantic-root/.ultramath/smx5jyx8o/m6"
ln -s "$WORK/members/m1" "$WORK/semantic-root/.ultramath/smx5jyx8o/m1"
export K58_PALETTE_ROOT="$WORK/semantic-root"
mkdir -p "$WORK/palette-m1" "$WORK/palette-m2" "$WORK/palette-m3" "$WORK/palette-m4"
# This audit deliberately restricts writes to its own script directory; run
# the scratch copy with its output at that same verified temporary path.
cp "$PKG/code/palette-m1/palette_audit.py" "$WORK/palette-m1/palette_audit.py"
"$PYTHON" "$WORK/palette-m1/palette_audit.py" --out-dir "$WORK/palette-m1" \
  > "$WORK/palette-m1/run.log"
cmp "$WORK/palette-m1/palette_receipt.json" "$PKG/code/palette-m1/palette_receipt.json"
cmp "$WORK/palette-m1/palette_residuals.jsonl.gz" "$PKG/code/palette-m1/palette_residuals.jsonl.gz"
"$PYTHON" "$PKG/code/palette-m2/guard_gadget_audit.py" > "$WORK/palette-m2/audit_results.json"
cmp "$WORK/palette-m2/audit_results.json" "$PKG/code/palette-m2/audit_results.json"
"$PYTHON" "$PKG/code/palette-m3/semantic_obstruction.py" > "$WORK/palette-m3/semantic_obstruction.json"
cmp "$WORK/palette-m3/semantic_obstruction.json" "$PKG/code/palette-m3/semantic_obstruction.json"
"$PYTHON" "$PKG/code/palette-m4/obstruction_gate.py" --out "$WORK/palette-m4/obstruction_gate.json" \
  > "$WORK/palette-m4/run.log"
cmp "$WORK/palette-m4/obstruction_gate.json" "$PKG/code/palette-m4/obstruction_gate.json"

printf '%s\n' '== focused Lean sources and axiom gates =='
export LEAN_PATH="$ROOT/lean:$ROOT/lean/replay/.catalogue/lib:${LEAN_PATH:-}"
(
 cd "$WORK/members/m6"
 lean -j1 ForcedCore.lean > forced_core_lean.rebuilt.log
)
(
 cd "$WORK/members/m8"
 lean -j1 SlackArithmetic.lean > slack_arithmetic.rebuilt.log
)
lean -j1 "$PKG/code/palette-m2/PaletteAudit.lean" \
  > "$WORK/palette-m2/PaletteAudit.rebuilt.log"
lean -j1 "$PKG/code/palette-m3/PaletteObstruction.lean" \
  > "$WORK/palette-m3/PaletteObstruction.rebuilt.log"
"$PYTHON" "$PKG/verify_artifacts.py" --pkg "$PKG" --work "$WORK" --row "$ROW" --records "$JSON"

if [ -n "$REPLAY" ]; then
  printf '%s\n' '== optional complete far proof replay: reads all raw proof bytes =='
  printf '0ad5257e32a3197ec6cb953bfca933bf76c25feb535014e5e6d065e82f18e55a  %s\n' "$PKG/bin/drat-trim" | sha256sum -c -
  LOG="$WORK/far-0.0.drat-trim.replay.log"
  set +e
  gzip -dc "$REPLAY" | prlimit --as=8589934592 -- \
    "$PKG/bin/drat-trim" "$WORK/members/m3/far-0.0.cnf" -U -i -t 3300 > "$LOG" 2>&1
  rc=$?
  set -e
  [ "$rc" -eq 0 ] || { cat "$LOG"; printf 'far replay pipeline failed rc=%s\n' "$rc" >&2; exit 1; }
  "$PYTHON" "$PKG/verify_artifacts.py" --pkg "$PKG" --work "$WORK" --row "$ROW" --records "$JSON" --replay-log "$LOG"
fi
printf 'PASS: compact structural/identity checks; no new near/far solver was run.\n'
printf 'Parent 1500, F18, the cover and the Ramsey bound remain unadvanced.\n'
