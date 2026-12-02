#!/usr/bin/env python3
"""Deterministic size receipt for the new counters; never builds/solves a case."""
import json
import root_support_bank as bank

out = {}
for tier in ("endpoint", "cap-only", "all"):
    f = bank.pb58w.F(58)
    added = bank.extend_attached(f, tier)
    out[tier] = {
        "records": len(added),
        "lo_hi_records": sum(r["lo"] is not None for r in added),
        "aux_vars": f.top - 4 * (58 * 57 // 2),
        "clauses": len(f.cl),
        "solver_called": False,
    }
with open("extension_counts.json", "w") as h:
    json.dump(out, h, indent=2, sort_keys=True)
    h.write("\n")
print(json.dumps(out, indent=2, sort_keys=True))
