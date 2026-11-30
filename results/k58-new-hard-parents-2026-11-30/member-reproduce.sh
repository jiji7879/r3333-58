#!/bin/sh
# Exact reproduction of member m6's deliverables (swarm smx2ohdb1, direction d1).
# Runs from the member directory. Nothing outside .ultramath/smx2ohdb1/m6 is written.
set -e
cd "$(dirname "$0")"

echo "== 1. checker from source"
gcc -O2 -o bin/drat-trim src/drat-trim.c

echo "== 2. inputs and case enumeration"
sha256sum ../../../research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf \
           ../../../research/k58-row-00457a253b04/K58-row-handoff/formulas/capped.cnf \
           bin/drat-trim src/drat-trim.c
python3 src/crosscheck.py               # 125,248 cases, units and variable map vs owner's code

echo "== 3. rebuild every claimed formula and replay every retained DRAT"
python3 src/audit.py                    # prints "problems 0" and writes data/audit_summary.json

echo "== 4. fresh re-solve of one new closure (case 1319, 30 s cap, kissat) and its replay"
python3 src/batch.py --budget 600 --workers 1 --force 1319:units:30

echo "== 5. two-sided regression on case 1100 (already closed; both sides must verify)"
python3 src/batch.py --budget 1200 --workers 1 --force 1100:twoside:300

echo "== 6. totals"
python3 - <<'PY'
import json, collections
rows = [json.loads(l) for l in open('data/records.jsonl')]
u = [r for r in rows if r['kind'] == 'units']
closed = sorted({r['case'] for r in u if r['result'] == 'UNSAT' and r.get('verified')})
PREV = {1089,1090,1092,1093,1094,1095,1096,1097,1099,1100,1102,1103,1104,1105,1106,1107,1108,1109}
new = [c for c in closed if c not in PREV]
print('row-level attempts %d, closures %d, new %d' % (len(u), len(closed), len(new)))
print('new:', new)
PY
