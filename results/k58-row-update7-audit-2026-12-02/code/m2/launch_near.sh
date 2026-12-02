#!/bin/bash
# Exactly one continuous 36000-second attempt at this exact near formula.
# Invoke through shell_exec with background:true; do not append '&' and do not
# use nohup/setsid.  proof_runner.py refuses no ordinary outcome, so UNKNOWN
# remains UNKNOWN and the partial trace is deleted as non-evidence.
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
  --budget 36000 \
  --checker-budget 7200 \
  --memory-gib 6 \
  --disk-floor-gib 20 \
  --label K58_PARENT1500_F18_NEAR_199_62_SINGLE_36000S
