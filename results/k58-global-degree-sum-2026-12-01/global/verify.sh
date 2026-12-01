#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../.." && pwd)
export LEAN_PATH="$ROOT/lean:$ROOT/lean/replay/.catalogue/lib:$LEAN_PATH"
lean -o "$HERE/GlobalDegreeSum.olean" "$HERE/GlobalDegreeSum.lean" 2>&1 | tee "$HERE/build.log"
cd "$HERE"
python3 verify.py | tee verify.log
sha256sum GlobalDegreeSum.lean verify.py small-models.json verify.sh > SHA256SUMS
sha256sum -c SHA256SUMS
