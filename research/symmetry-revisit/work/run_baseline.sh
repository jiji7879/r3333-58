#!/bin/bash
set -uo pipefail
OUT=research/symmetry-revisit/work/row0684
K=.scratch/satcheck/bin/kissat
D=.scratch/satcheck/bin/drat-trim
t0=$(date +%s)
$K -q --time=240 "$OUT/physical.cnf" "$OUT/bare.drat" > "$OUT/bare.log" 2>&1 || rc=$?
rc=${rc:-0}
t1=$(date +%s)
echo "bare rc=$rc seconds=$((t1-t0))" > "$OUT/baseline.json"
if [ "$rc" = 20 ]; then
  $D "$OUT/physical.cnf" "$OUT/bare.drat" > "$OUT/bare.trim.log" 2>&1
  grep -E 'VERIFIED|clauses in core|RAT lemma|verification time' "$OUT/bare.trim.log" | tr '\r' '\n' | tail -4 >> "$OUT/baseline.json"
fi
sha256sum "$OUT/physical.cnf" "$OUT/bare.drat" >> "$OUT/baseline.json"
rm -f "$OUT/bare.drat"
cat "$OUT/baseline.json"
