#!/usr/bin/env bash
set -euo pipefail
branch=${1:?usage: replay_branch.sh pos|neg}
[ "$branch" = pos ] || [ "$branch" = neg ]
cd "$(dirname "$0")"
ROOT=$(git rev-parse --show-toplevel)
CHECKER="$ROOT/.ultramath/smx2ohdb1/m6/bin/drat-trim"
CNF="out/case1500-${branch}-D2-union-ge3.cnf"
PROOF="work/case1500-${branch}-D2-union-ge3.drat"
LOG="logs/case1500-${branch}-D2-union-ge3.drat-trim.log"
if [ "$branch" = pos ]; then expected=4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441; else expected=222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9; fi
[ -s "$PROOF" ]
[ "$(sha256sum "$CNF" | cut -d' ' -f1)" = "$expected" ]
mkdir -p logs
{
  echo "case=1500 branch=$branch"
  echo "cnf=$CNF"
  echo "cnf_sha256=$expected"
  echo "proof=$PROOF"
  echo "proof_bytes=$(stat -c %s "$PROOF")"
  echo "proof_sha256=$(sha256sum "$PROOF" | cut -d' ' -f1)"
  echo "checker=$CHECKER"
  echo "checker_sha256=$(sha256sum "$CHECKER" | cut -d' ' -f1)"
} > "$LOG"
set +e
/usr/bin/time -v -o "logs/case1500-${branch}-D2-union-ge3.drat-trim.time" \
  timeout --signal=INT --kill-after=30 1830 \
  "$CHECKER" "$CNF" "$PROOF" -t 1800 >> "$LOG" 2>&1
rc=$?
set -e
echo "checker_returncode=$rc" >> "$LOG"
if [ "$rc" -ne 0 ] || ! rg -q 's VERIFIED' "$LOG"; then
  tail -60 "$LOG"
  echo "REPLAY FAILED OR INCOMPLETE" >&2
  exit 1
fi
rg -q '0 RAT lemmas in core' "$LOG"
tail -30 "$LOG"
echo "INDEPENDENT DRAT REPLAY: PASS ($branch)"
