#!/usr/bin/env bash
# One exact new-formula pilot; refuses to exceed the shared two-solver limit.
set -euo pipefail
cd "$(dirname "$0")"
INPUT=work/06861-c18-dfull.cnf
EXPECTED=be4d419509323419c4612a47ca78bd9c24fd1cfcf466b6ac2c6894813dd70883
printf '%s  %s\n' "$EXPECTED" "$INPUT" | sha256sum -c -
ACTIVE=$(ps -eo comm= | awk '$1=="cadical" || $1=="kissat" {n++} END {print n+0}')
printf 'active solver processes before launch=%s\n' "$ACTIVE"
if [ "$ACTIVE" -ge 2 ]; then
  echo 'refusing launch: shared solver capacity is occupied' >&2
  exit 75
fi
export TMPDIR="$PWD/work"
set +e
/usr/bin/time -v -o work/pilot.time /opt/lean/bin/cadical -t 600 \
  "$INPUT" work/pilot.drat > work/pilot.cadical.log 2>&1
RC=$?
set -e
printf '%s\n' "$RC" > work/pilot.exit
printf 'returncode=%s\n' "$RC"
tail -50 work/pilot.cadical.log
exit 0
