#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd ../../.. && pwd)
CHECKER="$ROOT/.ultramath/smx2ohdb1/m6/bin/drat-trim"
CNF="out/case1500-D2-union-ge3.cnf"
PROOF="work/case1500-D2-union-ge3.drat"
LOG="logs/case1500-D2-union-ge3.drat-trim.log"
expected=737ca07694afbfa1967300e56029ac5959e12464dd8cd9ee24dae616c6e7aca3
[ -s "$PROOF" ]
[ "$(sha256sum "$CNF" | cut -d' ' -f1)" = "$expected" ]
mkdir -p logs
{
  echo "cnf=$CNF"
  echo "cnf_sha256=$expected"
  echo "proof=$PROOF"
  echo "proof_bytes=$(stat -c %s "$PROOF")"
  echo "proof_sha256=$(sha256sum "$PROOF" | cut -d' ' -f1)"
  echo "checker=$CHECKER"
  echo "checker_sha256=$(sha256sum "$CHECKER" | cut -d' ' -f1)"
} > "$LOG"
set +e
/usr/bin/time -v -o logs/case1500-D2-union-ge3.drat-trim.time \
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
# RAT lemmas are not expected with --factor=false; report any unexpected core.
rg -q '0 RAT lemmas in core' "$LOG"
tail -30 "$LOG"
echo "INDEPENDENT DRAT REPLAY: PASS"
