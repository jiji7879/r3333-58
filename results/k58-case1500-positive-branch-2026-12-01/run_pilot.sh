#!/usr/bin/env bash
set -euo pipefail
active=$(ps -eo comm= | awk '$1=="cadical" || $1=="kissat" {n++} END {print n+0}')
if [ "$active" -ge 2 ]; then
  echo "REFUSED: $active solver processes already active; shared limit is two" >&2
  exit 75
fi
ROOT=$(cd ../../.. && pwd)
SOLVER="$ROOT/.ultramath/smx2gikpr/m7/bin/kissat"
CNF="out/case1500-D2-union-ge3.cnf"
PROOF="work/case1500-D2-union-ge3.drat"
LOG="logs/case1500-D2-union-ge3.kissat.log"
RECEIPT="logs/case1500-D2-union-ge3.run.receipt"
TIME="logs/case1500-D2-union-ge3.time"
mkdir -p work logs
expected_cnf=737ca07694afbfa1967300e56029ac5959e12464dd8cd9ee24dae616c6e7aca3
expected_solver=b77de62fb1945d2ffab165b1f05e25c9e8ae7fc43de3a4fb8346fc2c9954097f
[ "$(sha256sum "$CNF" | cut -d' ' -f1)" = "$expected_cnf" ]
[ "$(sha256sum "$SOLVER" | cut -d' ' -f1)" = "$expected_solver" ]
rm -f "$PROOF"
export TMPDIR="$PWD/work"
start=$(date +%s)
set +e
/usr/bin/time -v -o "$TIME" timeout --signal=INT --kill-after=30 660 \
  "$SOLVER" -q --unsat --factor=false --time=600 "$CNF" "$PROOF" > "$LOG" 2>&1
rc=$?
set -e
end=$(date +%s)
result=UNKNOWN
[ "$rc" -eq 20 ] && result=UNSAT
[ "$rc" -eq 10 ] && result=SAT
# A partial trace from SAT/UNKNOWN is not retained as a putative certificate.
if [ "$result" != UNSAT ]; then rm -f "$PROOF"; fi
{
  echo "case=1500"
  echo "constraint=full-D2-outside-union-at-least-3"
  echo "cnf=$CNF"
  echo "cnf_sha256=$expected_cnf"
  echo "solver=$SOLVER"
  echo "solver_sha256=$expected_solver"
  echo "flags=-q --unsat --factor=false --time=600"
  echo "returncode=$rc"
  echo "result=$result"
  echo "wall_seconds=$((end-start))"
  echo "proof_retained=$([ "$result" = UNSAT ] && echo yes || echo no)"
} > "$RECEIPT"
cat "$RECEIPT"
tail -20 "$LOG" || true
if [ -e "$PROOF" ]; then sha256sum "$PROOF"; ls -lh "$PROOF"; fi
