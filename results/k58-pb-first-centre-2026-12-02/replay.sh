#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${1:-"$HERE/.replay-work"}
mkdir -p "$WORK"
export K58_PB_ATTACHMENTS="$HERE/inputs"
export K58_PB_WORK=$(cd "$WORK" && pwd)
export K58_REPO_ROOT=${K58_REPO_ROOT:-$(cd "$HERE/../.." && pwd)}
export PYTHONDONTWRITEBYTECODE=1
python3 "$HERE/replay.py"
python3 "$HERE/seal.py"
python3 "$HERE/seal.py" --repository
python3 "$HERE/verify_manifest.py"
python3 "$HERE/verify_manifest.py" --repository
