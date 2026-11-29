"""Recompute both budget sums for the pilot tree: k52cc.status() vs NestedRun.spent_records().

Read-only over .scratch/nested-cc-pilot/run; no solver is run.
"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
run = REPO / ".scratch/nested-cc-pilot/run"
status_sum = records_sum = cover = 0.0
for p in run.glob("nodes/r*/receipt.json"):
    r = json.loads(p.read_text())
    cover += r.get("conditional_cover_repair_seconds", 0.0)
    status_sum += r.get("accounted_wall_s", r.get("elapsed_wall_s", r.get("split_wall_s", 0.0)))
    records_sum += r.get("accounted_wall_s",
                         r.get("elapsed_wall_s",
                                r.get("split_wall_s", 0.0) + r.get("conditional_cover_repair_seconds", 0.0)))
print("k52cc.status sum: %.3f" % status_sum)
print("spent_records sum: %.3f" % records_sum)
print("conditional_cover_repair_seconds total: %.3f" % cover)
print("difference equals cover repair:", abs((records_sum - status_sum) - cover) < 1e-9)
