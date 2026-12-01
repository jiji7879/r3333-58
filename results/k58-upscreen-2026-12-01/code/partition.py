#!/usr/bin/env python3
"""Re-derive the propagation partition of the 125,248 listed cases and compare
it with the accepted union ledgers.

Input: work/up-all.txt from `rupcheck --upscreen` (case id, 0/1).
Output: out/rup-partition.json with the exact ID list, the ledger comparison and
the union arithmetic.  The screen is the only engine used; a sample of its
verdicts is separately certified against drat-trim with 2-byte proofs by
code/validate_screen.py.
"""
import hashlib, json
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
WORK = HERE.parent/"work"

def ids(path): return set(json.loads(Path(path).read_text()))

screen = {}
for line in (WORK/"up-all.txt").read_text().splitlines():
    i,v = line.split(); screen[int(i)] = int(v)
assert len(screen) == 125248, len(screen)
prop = sorted(i for i,v in screen.items() if v == 1)
noc  = sorted(i for i,v in screen.items() if v == 0)

folder = REPO/"results/k58-pin-node-closures-2026-11-30"
rup = ids(folder/"rup58754.json")
ac  = ids(folder/"ac40425.json")
d18 = ids(folder/"direct18.json")
bc  = ids(folder/"bare-core-222.json")
nc  = ids(folder/"new-cases.json")
hp  = ids(REPO/"results/k58-new-hard-parents-2026-11-30/new-cases.json")
extra = {13319,63495,1634,1166,1825,1828}
six = {1044,1047,1189,1198,1281,1285}
union = rup|ac|d18|bc|nc|hp|extra|six
P = set(prop)
out = {
 "cases_enumerated": len(screen),
 "propagation_conflicts": len(P),
 "non_conflicts": len(noc),
 "rup_ledger_size": len(rup),
 "propagation_equals_rup_ledger": P == rup,
 "propagation_minus_rup_ledger": sorted(P - rup),
 "rup_ledger_minus_propagation": sorted(rup - P),
 "union_size": len(union),
 "propagation_inside_union": P <= union,
 "propagation_minus_union": sorted(P - union),
 "union_minus_propagation": len(union - P),
 "six_new_cases_are_non_UP": sorted(six & P),
 "screen_sha256": hashlib.sha256((WORK/"up-all.txt").read_bytes()).hexdigest(),
 "ids": prop,
}
(HERE.parent/"out"/"rup-partition.json").write_text(json.dumps(out, indent=1))
for k,v in out.items():
    if k != "ids": print(f"{k}: {v if not isinstance(v,list) else (len(v), v[:10])}")
