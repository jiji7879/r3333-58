#!/bin/bash
# Fallback after native background:true was refused before launch. This is the
# ONLY actual near solver invocation by m2. 3300 s leaves 300 s of the shell's
# hard 3600 s foreground ceiling for normal UNKNOWN finalization. It is NOT the
# requested 10-hour run; launch_near.sh retains the unexecuted 36000 s config.
set -euo pipefail
expected=648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e
actual=$(sha256sum near_1500_x18_199_62.cnf | cut -d' ' -f1)
[[ "$actual" == "$expected" ]]
exec python3 proof_runner.py \
  --formula near_1500_x18_199_62.cnf \
  --expected-formula-sha256 "$expected" \
  --kissat bin/kissat \
  --drat-trim bin/drat-trim \
  --prefix near_1500_x18_199_62 \
  --budget 3300 \
  --checker-budget 7200 \
  --memory-gib 6 \
  --disk-floor-gib 20 \
  --label K58_PARENT1500_F18_NEAR_199_62_ONLY_ACTUAL_RUN_3300S_FOREGROUND_LIMIT
