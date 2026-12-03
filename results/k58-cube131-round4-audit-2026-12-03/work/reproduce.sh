#!/bin/bash
# Reproduce every check of this audit from the repository's hash-bound inputs.
# Run from anywhere: the script cd's into its own directory.
# Requires: repo tree at REPO, kissat 4.0.4 (m8 build), trusted drat-trim (smx2ohdb1/m6).
set -u
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
R=../../..
K=$R/.ultramath/smx71kety/m8/work/kissat-src/build/kissat
DT=$R/.ultramath/smx2ohdb1/m6/bin/drat-trim

echo "== 0. tool identities"
$K --version; ls -la "$DT"

echo "== 1. the named round-4 tags do not exist"
for t in 14b_111_round4 4bc_111_round4; do
  n=$(find "$R" -path "$R/.git" -prune -o -name "*${t}*" -print 2>/dev/null | wc -l)
  echo "  pattern *${t}* : $n hits"
done
echo "  files containing 'round4' in the name:"
find "$R" -path "$R/.git" -prune -o -name '*round4*' -print 2>/dev/null | sed 's/^/    /'

echo "== 2. rebuild the pin instance of the clean red model into first-full.cnf"
python3 pin_clean.py pin_full.cnf                 # writes pin_full.cnf sha256 108d4cd2...
$K pin_full.cnf proof_full.drat > kissat_pin_full.log 2>&1
echo "  kissat: $(grep -m1 '^s ' kissat_pin_full.log)  $(grep -m1 'c conflicts:' kissat_pin_full.log)"
$DT pin_full.cnf proof_full.drat -c core_full.cnf | tr '\r' '\n' | grep -E '^s |in core'
echo "  expected: s VERIFIED, 26 of 469988 clauses in core"

echo "== 3. independence encoding self test, then the DRAT-checked independence numbers"
python3 indep_check.py
python3 indep_driver.py

echo "== 4. clause-level replay of the round-4 and terminal models"
timeout 250 python3 sat_check.py

echo "== 5. the seven red-literal clauses, rebuilt and replayed"
timeout 280 python3 clauses_replay.py

echo "== 6. the 4bc_111 guarded job: model check and invariants"
python3 check_4bc.py

rm -rf __pycache__ m5_pinned.cnf m5_pinned.drat g0_pin.cnf g1_pin.cnf g2_pin.cnf g3_pin.cnf g4_pin.cnf g5_pin.cnf g6_pin.cnf 4bc_111_guarded.cnf
echo "== 6b. m5's UNSAT_UNCHECKED extension test, replayed with the trusted drat-trim"
timeout 280 python3 m5_extend_replay.py

echo "== 6c. the round-4 certificate file, field by field"
timeout 120 python3 r4_cert_check.py

echo "== 7. model hashes of every verdict above"
sha256sum indep_report.json sat_report.json clauses_replay.json 4bc_report.json D_indep.json i4_report.json pin_build.json r4_cert_report.json m5_replay.json
