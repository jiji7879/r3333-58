#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON="${K52CC_PYTHON:-${1:-python3}}"
export PIP_DISABLE_PIP_VERSION_CHECK=1
"$PYTHON" - <<'PY'
import platform,sys
major,minor=sys.version_info[:2]
if platform.python_implementation() != 'CPython' or not (3,10) <= (major,minor) < (3,14):
    raise SystemExit('k52cc needs CPython 3.10, 3.11, 3.12 or 3.13; select K52CC_PYTHON accordingly')
if sys.platform != 'linux' or platform.machine() != 'x86_64':
    raise SystemExit('k52cc native binaries require Linux x86-64')
print(f'Using CPython {sys.version.split()[0]} on {platform.machine()} for offline k52cc setup')
PY
"$PYTHON" -m venv --clear "$ROOT/.venv"
PIP_NO_INDEX=1 "$ROOT/.venv/bin/python" -m pip install --no-cache-dir --no-deps \
    --find-links "$ROOT/vendor/wheels" python-sat==1.9.dev22 six==1.17.0
export PYTHONNOUSERSITE=1
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$ROOT/tools/color-resolved-wallcc:$ROOT/tools/color-resolved-wallcc/frozen"
exec "$ROOT/k52cc" doctor
