#!/bin/bash
# Enumerate all good 3-colourings of K_n for one shard of the candidate
# colour-0 graphs.
#   usage: enumerate_n.sh N RES MOD OUTDIR
# Produces OUTDIR/geng_RES.g6 (candidate colour-0 graphs, graph6),
#          OUTDIR/colourings_RES.txt (one line per good 3-colouring),
#          OUTDIR/log_RES.txt (enumerator diagnostics).
set -euo pipefail
N=$1
RES=$2
MOD=$3
OUT=$4
mkdir -p "$OUT"
HERE=$(cd "$(dirname "$0")/.." && pwd)
case $N in
  14) DEGS=(-t -d3 -D5) ;;
  15) DEGS=(-t -d4 -D5) ;;
  16) DEGS=(-t -d5 -D5) ;;
  *) echo "unsupported n=$N" >&2; exit 2 ;;
esac
nice -n 10 nauty-geng "${DEGS[@]}" "$N" "$RES/$MOD" > "$OUT/geng_$RES.g6" 2> "$OUT/geng_$RES.log"
nice -n 10 "$HERE/src/threecolour" < "$OUT/geng_$RES.g6" > "$OUT/colourings_$RES.txt" 2> "$OUT/log_$RES.txt"
