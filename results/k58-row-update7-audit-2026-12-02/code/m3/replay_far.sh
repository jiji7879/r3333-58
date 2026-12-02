#!/bin/bash
# Strict independent replay of the single far-0.0 compressed binary DRAT.
# The gzip stream is read to EOF by drat-trim; -U rejects RAT steps and -W
# rejects the first warning.  PIPESTATUS is retained under `set +e` because a
# failing proof must be recorded rather than aborting this receipt writer.
set -u -o pipefail
D=$(realpath ../../../results/k58-case1500-counter-portfolio-2026-12-01/bin/drat-trim)
test "$(sha256sum far-0.0.cnf | cut -d' ' -f1)" = b6db08dcaee42e44a05b579e9ea2907f5a9170ba8684f71e302605f6bb142a7e
test "$(sha256sum far-0.0.drat.gz | cut -d' ' -f1)" = 544bf4081bffd7808e158a3a13e1b48e98dfc3fdab75e0342fa5b1e9cd8785f6
test "$(sha256sum "$D" | cut -d' ' -f1)" = 4716575ea135cd3c52a8e3cdd2a60f5d0c994f5757fb14b6217f7ebf657a656b
start=$(date +%s)
printf 'started_utc=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > far-0.0.replay.receipt
printf 'checker=%s\nchecker_sha256=%s\n' "$D" "$(sha256sum "$D" | cut -d' ' -f1)" >> far-0.0.replay.receipt
printf 'command=gzip -dc far-0.0.drat.gz | prlimit --as=8589934592 -- drat-trim far-0.0.cnf -U -i -t 3300\n' >> far-0.0.replay.receipt
set +e
gzip -dc far-0.0.drat.gz | prlimit --as=8589934592 -- "$D" far-0.0.cnf -U -i -t 3300 > far-0.0.drat-trim.log 2>&1
status=("${PIPESTATUS[@]}")
set -e
end=$(date +%s)
printf 'gzip_exit=%s\nchecker_exit=%s\nelapsed_seconds=%s\nfinished_utc=%s\n' "${status[0]}" "${status[1]}" "$((end-start))" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >> far-0.0.replay.receipt
if [[ ${status[0]} -eq 0 && ${status[1]} -eq 0 ]] && rg -q 's VERIFIED' far-0.0.drat-trim.log; then
  printf 'verdict=STRICT_REPLAY_VERIFIED\n' >> far-0.0.replay.receipt
  exit 0
else
  printf 'verdict=NOT_VERIFIED\n' >> far-0.0.replay.receipt
  exit 1
fi
