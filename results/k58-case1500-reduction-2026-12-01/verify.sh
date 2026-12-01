#!/usr/bin/env bash
# Verification of the m7 case-1500 deliverable.  Read-only except for logs/.
#   ./verify.sh          hash and certificate audit of what is on disk
#   ./verify.sh --full   additionally re-runs every generator (~5 min)
set -u
cd "$(dirname "$0")/work"
fail=0
say() { printf '%s\n' "$*"; }
chk() { if [ "$2" = "$3" ]; then say "OK   $1"; else say "FAIL $1 (got $2 want $3)"; fail=1; fi; }

say "== 1. exact identities =="
chk base   "$(sha256sum case1500-base.cnf | cut -d' ' -f1)" \
           "56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e"
chk residual "$(sha256sum case1500-neg-D2-union-ge3.cnf | cut -d' ' -f1)" \
           "222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9"
chk positive "$(sha256sum case1500-pos-D2-union-ge3.cnf | cut -d' ' -f1)" \
           "4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441"
chk neg46  "$(sha256sum case1500-neg46.cnf | cut -d' ' -f1)" \
           "97349e1bf8b53639b061f9b16d9ba45c84b5400a6b009fd7b07a6fd67f0db30b"
chk neg40  "$(sha256sum case1500-neg40.cnf | cut -d' ' -f1)" \
           "32ae94fd5d50bbcbb0490adf7e691ac38873701afe0121ab767109a387c51b2d"
chk kissat "$(sha256sum ../bin/kissat | cut -d' ' -f1)" \
           "b77de62fb1945d2ffab165b1f05e25c9e8ae7fc43de3a4fb8346fc2c9954097f"
chk drat-trim "$(sha256sum ../bin/drat-trim | cut -d' ' -f1)" \
           "4716575ea135cd3c52a8e3cdd2a60f5d0c994f5757fb14b6217f7ebf657a656b"

say "== 2. header counts =="
chk neg40-header "$(head -1 case1500-neg40.cnf)" "p cnf 19254 172469"
chk neg46-header "$(head -1 case1500-neg46.cnf)" "p cnf 19254 172211"
chk residual-lines "$(($(wc -l < case1500-neg-D2-union-ge3.cnf) - 1))" "172207"

say "== 3. stage-A RUP certificates (section 1) =="
chk rup-all "$(python3 -c 'import json;print(json.load(open("rup-certificates.json"))["all_RUP"])')" "True"

say "== 4. certificate ledger (section 2b) =="
python3 ledger.py > /dev/null 2>&1 && say "OK   ledger.py" || { say "FAIL ledger.py"; fail=1; }
L=certificate-ledger.json
chk obligations   "$(python3 -c "import json;print(json.load(open('$L'))['distinct_obligations']['total'])")" "264"
chk unit-lemmas   "$(python3 -c "import json;print(json.load(open('$L'))['distinct_obligations']['unit_lemmas'])")" "262"
chk shortenings   "$(python3 -c "import json;print(json.load(open('$L'))['distinct_obligations']['shortening_lemmas'])")" "2"
chk duplicates    "$(python3 -c "import json;print(json.load(open('$L'))['distinct_obligations']['duplicate_unit_variables'])")" "0"
chk stageA-logs   "$(python3 -c "import json;print(json.load(open('$L'))['stages']['A_residual_to_neg46']['logs'])")" "5"
chk stageB-logs   "$(python3 -c "import json;print(json.load(open('$L'))['stages']['B_neg46_to_neg40']['logs'])")" "259"
chk logs-verified "$(python3 -c "import json;print(json.load(open('$L'))['certificate_logs']['verified'])")" "264"
chk one-log-per   "$(python3 -c "import json;print(json.load(open('$L'))['certificate_logs']['one_log_per_obligation'])")" "True"
chk rechecks      "$(python3 -c "import json;print(json.load(open('$L'))['independent_rechecks']['total_checks'])")" "528"
chk noncert-named "$(python3 -c "import json;print(json.load(open('$L'))['non_certificate_runs'][0]['log'])")" "drat-trim-neg46-lemmas.log"
chk rup-logs-verified "$(grep -l 's VERIFIED' ../logs/drat-trim-rup-*.log | wc -l)" "5"
n_logs=$(ls ../logs/drat-trim-chain-*.log 2>/dev/null | wc -l)
n_ver=$(grep -l 's VERIFIED' ../logs/drat-trim-chain-*.log 2>/dev/null | wc -l)
chk chain-all-verified "$n_ver" "$n_logs"
chk chain-exact-count "$n_logs" "259"
chk neg40-width "$(python3 -c 'import json;print(json.load(open("neg40-record.json"))["final"]["placement_clause_width"])')" "40"
chk neg40-refuted "$(python3 -c 'import json;print(json.load(open("neg40-record.json"))["final"]["refuted_by_propagation"])')" "False"

say "== 5. decomposition measurements (section 4) =="
chk cube-count "$(python3 -c 'import json;print(json.load(open("decomposition-measurements.json"))["n_cubes"])')" "46"
chk cubes-dead "$(python3 -c 'import json;print(json.load(open("decomposition-measurements.json"))["cubes_dying_by_unit_propagation"])')" "6"
chk cubes-alive "$(python3 -c 'import json;print(len(json.load(open("decomposition-measurements.json"))["cubes_alive"]))')" "40"

say "== 6. D-support semantics at the exact parameters (section 3) =="
chk d28-pass "$(python3 -c 'import json;print(json.load(open("d28-semantics.json"))["all_pass"])')" "True"
chk d28-clauses "$(python3 -c 'import json;print(json.load(open("d28-semantics.json"))["parameters"]["clauses"])')" "1328"
chk d28-refutation "$(python3 -c 'import json;print(json.load(open("d28-semantics.json"))["C_refutation_checked"])')" "407"

say "== 7. recorded pilot verdicts =="
chk pilot-result "$(grep '^result=' neg40-receipt.txt | cut -d= -f2-)" "UNKNOWN"
chk pilot-wall "$(grep '^wall_seconds=' neg40-receipt.txt | cut -d= -f2-)" "600.00"
chk pos-reduced-sha "$(sha256sum case1500-pos-reduced.cnf | cut -d' ' -f1)" \
           "a38a59b307eeeaca139156dc575ff123d54f143acca469960ced132e8d468eaf"
chk pos-reduced-header "$(head -1 case1500-pos-reduced.cnf)" "p cnf 18550 170844"
chk pos-reduced-pilot "$(grep '^result=' pos-reduced-receipt.txt | cut -d= -f2-)" "UNKNOWN"
chk pos-reduced-role "$(grep '^role=' pos-reduced-receipt.txt | cut -d= -f2-)" \
           "positive control only; NOT an exclusion"

if [ "${1:-}" = "--full" ]; then
  say "== 8. full regeneration =="
  python3 up_analyze.py > /dev/null && say "OK   up_analyze"
  python3 probe.py validate | grep -q VALIDATED && say "OK   probe validate"
  python3 certify_rup.py > /dev/null && say "OK   certify_rup"
  python3 build_reduction.py > /dev/null && say "OK   build_reduction"
  python3 pipeline.py > /dev/null && say "OK   pipeline"
  python3 d28_semantics.py > /dev/null && say "OK   d28_semantics"
  chk neg40-rebuilt "$(sha256sum case1500-neg40.cnf | cut -d' ' -f1)" \
           "32ae94fd5d50bbcbb0490adf7e691ac38873701afe0121ab767109a387c51b2d"
fi

if [ "$fail" = 0 ]; then say "ALL CHECKS PASSED"; else say "FAILURES PRESENT"; fi
exit "$fail"
