#!/usr/bin/env bash
# Reproduction of the d4 independent audit (member m2, swarm smx2ohdb1).
# Run from the repository root.  Steps are ordered cheapest first; all are resumable.
set -euo pipefail
M=.ultramath/smx2ohdb1/m2
ROW=research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf
EDGE=.ultramath/smx2bfozl/m1/work/edgeonly.cnf           # row + 378 cuts (input layer under audit)
BASE=.ultramath/smx2bfozl/m1/work/baseline.cnf           # row + cuts + 651 cap counters (input layer)
PROOFS=.ultramath/smx2h1nhy/m6/data/rowcensus/proofs     # retained row-level DRAT proofs of the 18 cases
RECORDS=.ultramath/smx2h1nhy/m6/data/rowcensus/records.jsonl
CASES=.ultramath/smx2bfozl/m1/work/cases.jsonl           # retained 125,248-case list
KISSAT=.ultramath/smx2gikpr/m7/bin/kissat

# 0. tools: drat-trim compiled here from upstream source (sha256 d834b649...)
mkdir -p $M/work $M/logs
[ -x $M/work/drat-trim ] || { cp .ultramath/smx2h1nhy/m6/bin/drat-trim.c $M/work/; gcc -O2 -o $M/work/drat-trim $M/work/drat-trim.c; }

# 1. independent extraction of the 378 cuts and the 651 cap components + geometry check (1 s)
python3 $M/work/caps.py

# 2. coverage arithmetic: 125,248 cases, 8,128 hard, A 30x1024, AC 9,705, union 40,425,
#    15-literal no-good covers exactly case 1100                                     (~45 s)
python3 $M/work/coverage_audit.py

# 3. the 18 row-level closures: rebuild every formula from row.cnf with our own encoder,
#    compare the formula sha256 with the record, decompress the retained trimmed proof,
#    compare its sha256, and check it with drat-trim.  Expect "FULL PASS 18/18"  (~19 min)
python3 $M/work/verify_retained.py

# 4. the 378 pentagon cuts: row.cnf + negated cut is UNSAT, cadical 2.1.2 + drat-trim (~2 min)
python3 $M/work/batch.py cuts 10

# 5a. cap entailment, all 651 components at a 12 s kissat cap (resumable, ~26 min);
#     append-only log $M/logs/caps.jsonl
python3 $M/work/runcaps.py 12 1500

# 5b. optional: fresh solves of the 18 cases with kissat (resumable; ~15 min for 11/18 at 500 s)
python3 $M/work/run18.py 500 800

# summary of the cap log
python3 - <<'PY'
import json,collections
rs=[json.loads(l) for l in open('.ultramath/smx2ohdb1/m2/logs/caps.jsonl')]
ver=[r for r in rs if r['rc']==20 and r.get('trim') and r['trim'][0].startswith('s VERIFIED')]
print('cap components attempted %d, verified %d, open %d, SAT %d'%(len(rs),len(ver),len(rs)-len(ver),sum(1 for r in rs if r['rc']==10)))
for k in sorted(collections.Counter((r['k'],r['natoms']) for r in rs)):
    t=sum(1 for r in rs if (r['k'],r['natoms'])==k)
    o=sum(1 for r in ver if (r['k'],r['natoms'])==k)
    print('  k=%d natoms=%d: %d/%d verified'%(k[0],k[1],o,t))
PY
