#!/bin/sh
# Reproduce every claim of REPORT.md that does not need a fresh solve.
# Run from anywhere; the script cd's to the member directory.
set -e
M5=/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/.ultramath/smx2ohdb1/m5
cd "$M5/work"

echo "== 1. row structure + case space (125,248 / 8,128 hard / block ranges)"
python3 verify_structure.py | head -60

echo "== 2. the 18 closed formulas rebuilt from row.cnf (expect 18/18 twice)"
python3 check18.py

echo "== 3. A / AC coverage recomputed from the node ids (expect 30720 / 9705 / 40425, exact-pin rule)"
python3 cover_check.py | tail -12

echo "== 4. the 15-literal no-good coverages (expect 1 / 63 / 63 / 3008)"
python3 - <<'EOF'
import json
d = json.load(open('nogood_check.json'))
print({k: v['count'] for k, v in d.items()})
EOF

echo "== 5. optional: refute case 1089 afresh with both solvers (about 5 minutes)"
if [ "$1" = "--with-solves" ]; then
  python3 runk.py --cases 1089 --seconds 300 --jobs 1 --tag repro_kissat
  M5_NOPROOF=1 python3 batch.py --cases 1089 --seconds 300 --jobs 1 --tag repro_cadical
fi

echo "== 6. optional: a witness sweep over hard parents (about 12 minutes for 8 cases)"
if [ "$1" = "--with-sweep" ]; then
  python3 runk.py --cases 14349,16397,17421,32781,64525,104429,115341,1091 --seconds 100 --jobs 4 --tag repro_sweep
fi
