#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
root="$(cd "$here/../.." && pwd)"
cd "$root"
python3 "$here/verify_six.py" "$here/inputs"
.scratch/k58/.venv/bin/python "$here/work/verify_cells.py"
