#!/usr/bin/env bash
# The UP screen is the supported mode; --fresh also checks new two-byte proofs.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p work logs out code
trap 'rm -f -- work/sample.cnf work/empty.drat work/targets/*.cnf work/case-pins.txt work/up-all.txt work/up-all-verify.txt code/rupcheck' EXIT
ROW="$(realpath ../../research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf)"
printf '%s  %s\n' 9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71 "$ROW" | sha256sum -c -
printf '%s  %s\n' 4716575ea135cd3c52a8e3cdd2a60f5d0c994f5757fb14b6217f7ebf657a656b bin/drat-trim | sha256sum -c -
python3 code/make_case_pins.py > logs/verify-case-pins.log
gcc -O2 -march=native -o code/rupcheck code/rupcheck.c
code/rupcheck --upscreen "$ROW" work/case-pins.txt work/up-all.txt > logs/verify-upscreen.log
python3 verify.py > logs/verify-claims.log
python3 code/partition.py > logs/verify-partition.log
cat logs/verify-upscreen.log
cat logs/verify-claims.log
if [ "${1:-}" = "--fresh" ]; then
    python3 verify_fresh_sample.py > logs/verify-fresh.log
    tail -1 logs/verify-fresh.log
elif [ "$#" -ne 0 ]; then
    printf 'usage: bash verify.sh [--fresh]\n' >&2
    exit 2
fi
printf 'ALL SCOPED UP-SCREEN CHECKS PASSED (whole-proof mode NOT approved)\n'
