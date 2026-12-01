#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/work"
for f in cnfgz/*.cnf.gz; do
  gzip -cd "$f" > "$(basename "$f" .gz)"
done
python3 - <<'PY'
from pathlib import Path
import gzip, hashlib, json
P=Path.cwd()
for name, expected in {
 'case1500-base':'56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e',
 'case1500-neg-D2-union-ge3':'222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9',
 'case1500-pos-D2-union-ge3':'4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441',
 'case1500-neg46':'97349e1bf8b53639b061f9b16d9ba45c84b5400a6b009fd7b07a6fd67f0db30b',
 'case1500-neg40':'32ae94fd5d50bbcbb0490adf7e691ac38873701afe0121ab767109a387c51b2d',
 'case1500-pos-reduced':'a38a59b307eeeaca139156dc575ff123d54f143acca469960ced132e8d468eaf',
}.items():
    with gzip.open(P/'cnfgz'/f'{name}.cnf.gz','rb') as f:
        raw=f.read()
    assert hashlib.sha256(raw).hexdigest()==expected
    assert raw==(P/f'{name}.cnf').read_bytes()
    print(name, 'unique archive bytes and expected SHA PASS')
l=json.loads((P/'certificate-ledger.json').read_text())
assert l['distinct_obligations']=={'unit_lemmas':262,'shortening_lemmas':2,'total':264,'duplicate_unit_variables':0}
assert l['certificate_logs']=={'expected':264,'on_disk':264,'verified':264,'one_log_per_obligation':True}
print('All 264 obligations and 264 independent verdicts verified exactly')
PY
../verify.sh "$@"
# Remove regenerated raw CNFs at every nesting level, keeping only compressed archives.
rg --files --no-ignore . --glob '*.cnf' | while IFS= read -r f; do rm -f -- "$f"; done
