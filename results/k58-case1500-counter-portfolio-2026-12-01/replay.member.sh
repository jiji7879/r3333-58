#!/bin/bash
# Reproduce the case-1500 exact-encoding comparison of member m3.
#   bash replay.sh            # rebuild every formula (certified SHAs asserted),
#                             # re-run all semantics checks, rebuild experiments.json
#   bash replay.sh --replay   # additionally gunzip the retained portfolio
#                             # certificate and replay it with drat-trim
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../../.." && pwd)
cd "$HERE" || exit 1
mkdir -p .scratch logs

echo "== build =="
TMPDIR=$HERE/.scratch python3 build_compact.py > /dev/null || exit 1
echo "formulas rebuilt, certified identities asserted"

echo "== semantics =="
TMPDIR=$HERE/.scratch python3 semantics_compact.py | head -3 || exit 1
TMPDIR=$HERE/.scratch python3 check_combo.py | head -3 || exit 1

echo "== results table =="
python3 collect_results.py || exit 1

if [ "${1:-}" = "--replay" ]; then
  echo "== drat-trim replay of the retained portfolio certificate =="
  DRAT="$REPO/.ultramath/smx2ohdb1/m6/bin/drat-trim"
  GZ="$HERE/proofs/case1500-pos-portfolio-ge3.drat.gz"
  RAW="$HERE/.scratch/replay-portfolio-pos.drat"
  echo "checker sha256: $(sha256sum "$DRAT" | cut -d' ' -f1)"
  echo "gz sha256:      $(sha256sum "$GZ" | cut -d' ' -f1)"
  gunzip -c "$GZ" > "$RAW" || exit 1
  echo "raw sha256:     $(sha256sum "$RAW" | cut -d' ' -f1)"
  echo "raw bytes:      $(stat -c%s "$RAW")"
  /usr/bin/time -v "$DRAT" "$HERE/out/case1500-pos-portfolio-ge3.cnf" "$RAW" \
    > "$HERE/logs/replay-portfolio-pos.drat-trim.log" 2>&1
  echo "checker rc=$?"
  tr '\r' '\n' < "$HERE/logs/replay-portfolio-pos.drat-trim.log" \
    | grep -E "^c |^s " | tail -8
  rm -f "$RAW"
fi
