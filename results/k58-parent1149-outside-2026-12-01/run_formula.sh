#!/usr/bin/env bash
# Reproduce one named 600 s CaDiCaL pilot.  No proof claim on a timeout.
set -euo pipefail
cd "$(dirname "$0")"
name="${1:?usage: ./run_formula.sh FORMULA_BASENAME}"
case "$name" in
  case1149-x18-atmost14|case1149-x19-atmost14|case1149-D2-clique13|case1149-D2-outside3|case1149-D23-rainbow-full) ;;
  *) echo "refusing unknown formula name: $name" >&2; exit 2;;
esac
mkdir -p work logs
cnf="out/$name.cnf"
drat="work/$name.drat"
log="logs/$name-cadical.log"
start=$(date +%s)
set +e
timeout --signal=INT --kill-after=30 660 /opt/lean/bin/cadical -t 600 \
  "$cnf" "$drat" > "$log" 2>&1
rc=$?
set -e
end=$(date +%s)
{
  echo "case=1149 formula=$name"
  echo "cnf=$cnf"
  echo "cnf_sha256=$(sha256sum "$cnf" | cut -d' ' -f1)"
  echo 'solver=/opt/lean/bin/cadical 2.1.2'
  echo 'limit_seconds=600'
  echo "wall_seconds=$((end-start))"
  echo "returncode=$rc"
  rg '^s ' "$log" || true
} > "logs/$name-run.receipt"
if ! rg -q '^s UNSATISFIABLE' "$log"; then
  rm -f "$drat"
  echo 'trace=incomplete-or-no-refutation; deleted; not a certificate' >> "logs/$name-run.receipt"
else
  echo "trace=retained for mandatory drat-trim replay: $drat" >> "logs/$name-run.receipt"
fi
cat "logs/$name-run.receipt"
# Preserve CaDiCaL's verdict-bearing exit code for automation.
exit "$rc"
