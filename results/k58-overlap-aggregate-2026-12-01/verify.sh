#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
cd "$HERE"
export LEAN_PATH="$REPO/lean:${LEAN_PATH:-}"
printf '== Lean source and axiom check ==\n'
lean -j1 -o work/OverlapAggregate.olean work/OverlapAggregate.lean 2>&1 | tee work/OverlapAggregate-build.log
if rg -n '\b(sorry|admit|native_decide)\b' work/OverlapAggregate.lean; then
  echo 'forbidden proof placeholder found' >&2
  exit 1
fi
if rg -n 'sorryAx|ofReduceBool|Lean\.trustCompiler' work/OverlapAggregate-build.log; then
  echo 'unexpected axiom found' >&2
  exit 1
fi
python3 work/check_overlap_aggregate.py > work/check_overlap_aggregate.log
cat work/check_overlap_aggregate.log
sha256sum -c work/SHA256SUMS | tee work/sha256-check.log
