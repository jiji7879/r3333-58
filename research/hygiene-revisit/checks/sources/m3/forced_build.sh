#!/usr/bin/env bash
# Forced (unconditional) K58 build, replicating lean/build.sh's loop exactly
# (same order.txt order, same `lean -j1 -o`), with per-module wall times.
# Usage: bash forced_build.sh [LIMIT] [LOG]
#   LIMIT: build only the first N modules of order.txt (0 = all)
set -uo pipefail
cd "$(dirname "$0")"
export LEAN_PATH="$PWD:$PWD/replay/.catalogue/lib:$LEAN_PATH"
limit="${1:-0}"; log="${2:-forced_build.log}"
: > "$log"
n=0
while read -r f; do
  [ -z "$f" ] && continue
  n=$((n+1)); [ "$limit" -gt 0 ] && [ "$n" -gt "$limit" ] && break
  src="K58/$f.lean"; obj="K58/$f.olean"
  rm -f "$obj"
  t0=$(date +%s.%N)
  lean -j1 -o "$obj" "$src" >> "$log" 2>&1
  rc=$?
  t1=$(date +%s.%N)
  printf 'MOD %-24s rc=%d %.2fs\n' "$f" "$rc" "$(echo "$t1 - $t0" | bc)" | tee -a "$log.times"
  [ $rc -ne 0 ] && { echo "FAILED: $f"; exit $rc; }
done < order.txt
echo "ALL OK ($n modules)"; wc -c "$log"
