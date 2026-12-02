#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
printf 'LEAN VERSION\n'
lean --version
printf '\nREPRODUCTION\n'
python3 repro/check_heisenberg_ce.py > repro/check_heisenberg_ce.txt
python3 repro/check_gk_one_dimensional.py > repro/check_gk_one_dimensional.txt
printf 'Both finite reproduction scripts passed.\n'
printf '\nSOURCE HASHES\n'
if [ -d source/cache ]; then
  (cd source/cache && sha256sum -c ../SHA256SUMS)
else
  printf 'SKIP: exact PDF/full-text cache not present locally; download primary sources.first source hash data in source/SOURCE.md\n'
  printf 'Only the independent numerical/Lean audit will run.\n'
fi
printf '\nCLEAN LEAN BUILD\n'
cd lean
rm -rf .build
mkdir -p .build/Paper
for module in Defs Scope Boundary External Audit; do
  printf 'compile Paper/%s.lean: ' "$module"
  LEAN_PATH=".build${LEAN_PATH:+:$LEAN_PATH}" lean -R . \
    -o ".build/Paper/${module}.olean" "Paper/${module}.lean"
  printf 'exit 0\n'
done
LEAN_PATH=".build${LEAN_PATH:+:$LEAN_PATH}" lean -R . Paper/Audit.lean > audit.txt 2>&1
printf 'Audit kernel output:\n'
cat audit.txt
for theorem in \
  Paper.Heisenberg.bracketCoeff_jacobi \
  Paper.Heisenberg.bracketCoeff_central \
  Paper.Heisenberg.bracketCoeff_antisymm \
  Paper.Heisenberg.firstDifferential_mulVec \
  Paper.Heisenberg.second_comp_first \
  Paper.Heisenberg.image_firstDifferential \
  Paper.Heisenberg.exteriorDimensions \
  Paper.Boundary.no_identification_C0_C1 \
  Paper.Scope.nilpotentPremise_iff; do
  rg -q "'${theorem}'" audit.txt || { printf 'MISSING AXIOM RECORD: %s\n' "$theorem" >&2; exit 1; }
done
if rg -n 'sorryAx|native|Lean\.ofReduceBool|Lean\.trustCompiler|\bexternal_[A-Za-z0-9_]+\b' audit.txt; then
  printf 'FAIL: forbidden/non-foundational proof dependency found\n' >&2
  exit 1
fi
if rg -n '\bsorry\b|\badmit\b|\bnative_decide\b|\+native|^axiom ' Paper Paper.lean; then
  printf 'FAIL: proof hole, native computation or unregistered axiom\n' >&2
  exit 1
fi
printf 'All required axiom records are present; no forbidden declarations or dependencies.\n'
