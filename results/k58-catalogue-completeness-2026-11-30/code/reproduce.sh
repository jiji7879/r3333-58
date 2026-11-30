#!/bin/bash
# Exact reproduction of member m3's results for swarm smx2ohdb1 (direction C).
#
#   ./reproduce.sh all        everything (about 12-15 min of CPU; longer under load)
#   ./reproduce.sh build      compile the enumerator only
#   ./reproduce.sh tests      isomorphism + round-trip regression tests
#   ./reproduce.sh k16        n=16 catalogue check (seconds)
#   ./reproduce.sh k15        n=15 catalogue check (about 80 s CPU)
#   ./reproduce.sh k14        n=14 catalogue check (about 400 s CPU, 4 shards)
#   ./reproduce.sh case64985  case-64985 raw placement count and case-1100 hash check
#   ./reproduce.sh consistency  K14 witness map + all 30 K15 deletions + non-isomorphism
#   ./reproduce.sh sat        independent SAT (cadical) cross-check of the split search
#   ./reproduce.sh bounds     verify all candidate graphs against the degree bounds
#   ./reproduce.sh summary    collect work/summary.json
#
# Requirements: nauty-geng, gcc, python3, cadical (/opt/lean/bin/cadical).
# Nothing outside this directory is written; the only repository inputs read are
#   research/k58-row-00457a253b04/K58-row-handoff/{catalogue,formulas/capped.cnf}
set -euo pipefail
cd "$(dirname "$0")"
STAGE=${1:-all}

build() {
  gcc -O2 -Wall -Wextra -o src/threecolour src/threecolour.c
  gcc -O2 -Wall -Wextra -o src/check_bounds src/check_bounds.c
  echo "built src/threecolour src/check_bounds"
}

bounds() {
  for f in work/n14/geng_*.g6; do ./src/check_bounds 3 5 < "$f"; done
  cat work/n15/geng_*.g6 | ./src/check_bounds 4 5
  ./src/check_bounds 5 5 < work/n16/geng_0.g6
}

case $STAGE in
  build) build ;;
  tests)
    build
    python3 tests/test_cgraph.py          # brute-force iso/class validation, n=5,6,7
    python3 tests/test_pipeline.py        # all 119 catalogue entries round-trip
    ;;
  k16) build; python3 scripts/catalogue_check.py --n 16 --work work/n16 ;;
  k15) build; python3 scripts/catalogue_check.py --n 15 --work work/n15 ;;
  k14)
    build
    rm -rf work/n14; mkdir -p work/n14
    for r in 0 1 2 3; do ( ./scripts/enumerate_n.sh 14 "$r" 4 work/n14 ) & done
    wait
    python3 scripts/classify.py --n 14 --work work/n14
    ;;
  case64985) python3 scripts/case64985.py ;;
  consistency) python3 scripts/k14_k15_consistency.py ;;
  sat)
    python3 tests/sat_splits.py --test-k16
    python3 tests/run_sat_crosscheck.py --n 14 --work work/n14
    python3 tests/run_sat_crosscheck.py --n 15 --work work/n15 --random-zero 5
    ;;
  bounds) bounds ;;
  summary) python3 scripts/summary.py ;;
  all)
    build
    python3 scripts/catalogue_check.py --n 16 --work work/n16
    python3 scripts/catalogue_check.py --n 15 --work work/n15
    rm -rf work/n14; mkdir -p work/n14
    for r in 0 1 2 3; do ( ./scripts/enumerate_n.sh 14 "$r" 4 work/n14 ) & done
    wait
    python3 scripts/classify.py --n 14 --work work/n14
    python3 scripts/k14_k15_consistency.py
    python3 scripts/case64985.py
    python3 tests/sat_splits.py --test-k16
    python3 tests/run_sat_crosscheck.py --n 14 --work work/n14
    python3 tests/run_sat_crosscheck.py --n 15 --work work/n15 --random-zero 5
    python3 tests/test_pipeline.py
    bounds
    python3 scripts/summary.py
    python3 tests/test_cgraph.py
    ;;
  *) echo "unknown stage $STAGE" >&2; exit 2 ;;
esac
