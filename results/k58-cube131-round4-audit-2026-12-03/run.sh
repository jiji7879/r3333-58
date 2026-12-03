#!/usr/bin/env bash
# Uses the hash-bound cube-131 sources retained under .scratch/ and .ultramath/.
set -euo pipefail
cd "$(dirname "$0")/work"
bash reproduce.sh
