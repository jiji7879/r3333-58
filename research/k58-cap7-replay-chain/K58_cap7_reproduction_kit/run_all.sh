#!/usr/bin/env bash
# Replay the whole K58 cap-seven chain.
# Usage: ./run_all.sh <folder holding the archives> [workers] [first_step] [last_step]
# Archives are found by SHA-256, whatever their file names. Logs go to work/logs/.
set -u
SRC=$(cd "${1:?folder with the archives}" && pwd); export W=${2:-4}; FIRST=${3:-1}; LAST=${4:-99}
HERE=$(cd "$(dirname "$0")" && pwd); WORK=$HERE/work; mkdir -p "$WORK/zips" "$WORK/logs"
echo "Indexing archives in $SRC ..."
declare -A BYHASH
while IFS= read -r -d '' f; do BYHASH[$(sha256sum "$f" | cut -d' ' -f1)]="$f"; done < <(find "$SRC" -maxdepth 1 -name '*.zip' -print0)
tail -n +2 "$HERE/MANIFEST.tsv" | while IFS=$'\t' read -r ORDER STAGE NAME SHA BYTES CMDS STATUS; do
  [ "$ORDER" -lt "$FIRST" ] || [ "$ORDER" -gt "$LAST" ] && continue
  LOG="$WORK/logs/$(printf %02d "$ORDER")_${NAME%.zip}.log"
  F=${BYHASH[$SHA]:-}
  if [ -z "$F" ]; then echo "[$ORDER] MISSING $NAME (sha256 $SHA)"; continue; fi
  ln -sf "$F" "$WORK/zips/$NAME"
  DEST="$WORK/${NAME%.zip}"; rm -rf "$DEST"; mkdir -p "$DEST"; unzip -q "$F" -d "$DEST"
  PKG=$(dirname "$(find "$DEST" -name SHA256SUMS | awk '{print length, $0}' | sort -n | head -1 | cut -d' ' -f2-)")
  for z in "$WORK"/zips/*.zip; do ln -sf "$z" "$(dirname "$PKG")/$(basename "$z")"; done   # predecessors at ../
  echo "[$ORDER] $STAGE  ->  $PKG"
  ( cd "$PKG" && sha256sum -c --quiet SHA256SUMS && echo "checksums OK" &&
    IFS=';' read -ra C <<< "$CMDS" && for c in "${C[@]}"; do echo "+ $c"; env -u PYTHONSAFEPATH bash -c "$c" || exit 1; done ) > "$LOG" 2>&1
  if [ $? -eq 0 ]; then echo "[$ORDER] PASS   (log $LOG)"; else echo "[$ORDER] FAIL   (see $LOG; if the failure is an AssertionError comparing .gz bytes, see README)"; fi
done
