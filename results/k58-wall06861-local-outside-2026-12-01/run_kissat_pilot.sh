#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
INPUT=work/06861-c18-dfull.cnf
EXPECTED=be4d419509323419c4612a47ca78bd9c24fd1cfcf466b6ac2c6894813dd70883
ROOT=$(git rev-parse --show-toplevel)
KISSAT="$ROOT/.scratch/k58-candidate-smoke/k58-solver/color-resolved-wallcc/bin/kissat"
printf '%s  %s\n' "$EXPECTED" "$INPUT" | sha256sum -c -
ACTIVE=$(ps -eo comm= | awk '$1=="cadical" || $1=="kissat" {n++} END {print n+0}')
printf 'active solver processes before launch=%s\n' "$ACTIVE"
if [ "$ACTIVE" -ge 2 ]; then exit 75; fi
export TMPDIR="$PWD/work"
set +e
/usr/bin/time -v -o work/kissat.time "$KISSAT" --unsat --factor=false --time=600 \
  "$INPUT" work/kissat.drat > work/kissat.log 2>&1
RC=$?
set -e
printf '%s\n' "$RC" > work/kissat.exit
printf 'returncode=%s\n' "$RC"
tail -50 work/kissat.log
exit 0
