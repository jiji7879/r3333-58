#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
python3 "$here/audit39.py" "$repo"
python3 "$here/check_table.py"
python3 "$here/replay_wave_a.py" "$repo"
python3 "$here/inventory_cnf_drat.py" "$repo"
