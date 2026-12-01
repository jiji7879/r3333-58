#!/usr/bin/env bash
set -euo pipefail
branch=${1:?usage: run_branch.sh pos|neg}
[ "$branch" = pos ] || [ "$branch" = neg ]
active=$(ps -eo comm= | awk '$1=="cadical" || $1=="kissat" {n++} END {print n+0}')
if [ "$active" -ge 2 ]; then
  echo "REFUSED: $active solver processes already active; shared limit is two" >&2
  exit 75
fi
cd "$(dirname "$0")"
ROOT=$(git rev-parse --show-toplevel)
SOLVER="$ROOT/.ultramath/smx2gikpr/m7/bin/kissat"
CNF="out/case1500-${branch}-D2-union-ge3.cnf"
PROOF="work/case1500-${branch}-D2-union-ge3.drat"
LOG="logs/case1500-${branch}-D2-union-ge3.kissat.log"
RECEIPT="logs/case1500-${branch}-D2-union-ge3.run.receipt"
TIME="logs/case1500-${branch}-D2-union-ge3.time"
if [ "$branch" = pos ]; then expected=4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441; else expected=222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9; fi
expected_solver=b77de62fb1945d2ffab165b1f05e25c9e8ae7fc43de3a4fb8346fc2c9954097f
[ "$(sha256sum "$CNF" | cut -d' ' -f1)" = "$expected" ]
[ "$(sha256sum "$SOLVER" | cut -d' ' -f1)" = "$expected_solver" ]
mkdir -p work logs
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
if [ "$result" != UNSAT ]; then rm -f "$PROOF"; fi
{
  echo "case=1500 branch=$branch"
  echo "constraint=full-D2-outside-union-at-least-3"
  echo "cnf=$CNF"
  echo "cnf_sha256=$expected"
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
