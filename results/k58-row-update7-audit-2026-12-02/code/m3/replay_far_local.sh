#!/bin/bash
# Second full replay using our unmodified, separately compiled drat-trim.c.
set -u -o pipefail
test "$(sha256sum far-0.0.cnf | cut -d' ' -f1)" = b6db08dcaee42e44a05b579e9ea2907f5a9170ba8684f71e302605f6bb142a7e
test "$(sha256sum far-0.0.drat.gz | cut -d' ' -f1)" = 544bf4081bffd7808e158a3a13e1b48e98dfc3fdab75e0342fa5b1e9cd8785f6
test "$(sha256sum drat-trim.c | cut -d' ' -f1)" = d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee
test "$(sha256sum drat-trim-local | cut -d' ' -f1)" = 0ad5257e32a3197ec6cb953bfca933bf76c25feb535014e5e6d065e82f18e55a
start=$(date +%s)
printf 'started_utc=%s\ncommand=gzip -dc far-0.0.drat.gz | prlimit --as=8589934592 -- ./drat-trim-local far-0.0.cnf -U -i -t 3300\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > far-0.0.replay-local.receipt
set +e
gzip -dc far-0.0.drat.gz | prlimit --as=8589934592 -- ./drat-trim-local far-0.0.cnf -U -i -t 3300 > far-0.0.drat-trim-local.log 2>&1
status=("${PIPESTATUS[@]}")
set -e
printf 'gzip_exit=%s\nchecker_exit=%s\nelapsed_seconds=%s\nfinished_utc=%s\n' "${status[0]}" "${status[1]}" "$(( $(date +%s)-start ))" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> far-0.0.replay-local.receipt
if [[ ${status[0]} -eq 0 && ${status[1]} -eq 0 ]] && rg -q 's VERIFIED' far-0.0.drat-trim-local.log; then
  printf 'verdict=STRICT_REPLAY_VERIFIED_LOCALLY_BUILT_CHECKER\n' >> far-0.0.replay-local.receipt
  exit 0
fi
printf 'verdict=NOT_VERIFIED\n' >> far-0.0.replay-local.receipt
exit 1
