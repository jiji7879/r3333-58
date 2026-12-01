#!/usr/bin/env bash
# Reproduce the independent checks without regenerating a solver queue.
# Full proof-replay command assumes the named .scratch evidence bundle is retained.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p .scratch/TMPDIR
export TMPDIR="$PWD/.scratch/TMPDIR"
export LEAN_PATH="$PWD/lean:$PWD/lean/replay/.catalogue/lib:${LEAN_PATH:-}"
python3 tools/verify_parallel.py \
  --bundle .scratch/k58 --evidence .scratch/k58/work/evidence \
  --checker .scratch/satcheck/bin/drat-trim \
  --only .ultramath/smx59ueb4/m1/out/replay_ids_all82.txt --workers 3
python3 .ultramath/smx59ueb4/m1/fixtures/m6_strict_replay.py \
  c488_021-008 c488_021-016 c488_021-010 c488_021-022
(cd tools/adaptive_wall && python3 -u test_campaign_cache.py) 2>&1 | \
  tee research/hygiene-revisit/checks/campaign_cache_tests_final.log
python3 research/hygiene-revisit/checks/verify_checkpoint_identity.py > \
  research/hygiene-revisit/checks/checkpoint-identity.json
python3 research/hygiene-revisit/checks/verify_lean_registry.py > \
  research/hygiene-revisit/checks/lean-registry-coordinator.log
for mod in GapFamilies TicketBudget WallDelimitation; do
  (cd lean && lean -j1 "K58/$mod.lean")
done > research/hygiene-revisit/work/orphan-axioms-combined.stdout
python3 - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, 'research/hygiene-revisit/checks/sources/m3')
from parse_axioms import parse
rows = parse(Path('research/hygiene-revisit/work/orphan-axioms-combined.stdout').read_text())
assert len(rows) == 16
assert all(set(ax) <= {'propext', 'Classical.choice', 'choice', 'Quot.sound'} for _, ax in rows)
print('16 skipped-module axiom prints: PASS; the modules remain outside order.txt')
PY
python3 .skill/siege-workflow/scripts/ledger.py gate research/hygiene-revisit
