#!/usr/bin/env python3
"""Write work/case-pins.txt: one line per listed case, 47 DIMACS pins.

Cases come from the frozen enumerator shared by the campaign
(results/k58-pin-node-closures-2026-11-30/code/k58m7.py), so the enumeration is
not re-derived here; the six admitted targets are rebuilt and hash-checked
against certification-records.jsonl to pin the convention down.
"""
import hashlib, importlib.util, json
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
WORK = HERE.parent/"work"; WORK.mkdir(exist_ok=True)
spec = importlib.util.spec_from_file_location("k58m7", REPO/"results/k58-pin-node-closures-2026-11-30/code/k58m7.py")
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
ROW = REPO/"research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
nv, row = K.parse_cnf(ROW)
assert (nv, len(row)) == (17847, 169339)
assert hashlib.sha256(ROW.read_bytes()).hexdigest() == "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
cases = K.case_list(row)
assert len(cases) == 125248
with (WORK/"case-pins.txt").open("w") as f:
    for i, c in enumerate(cases):
        pins = K.case_pins(c)
        assert len(pins) == 47
        f.write("%d %s 0\n" % (i, " ".join(map(str, pins))))
# convention check: rebuild the six admitted targets and compare hashes
raw = ROW.read_text().splitlines()
h = next(i for i, l in enumerate(raw) if l.startswith("p "))
body = "\n".join(l.strip() for l in raw[h+1:] if l.strip()) + "\n"
recs = [json.loads(l) for l in (REPO/"results/k58-six-parent-exclusions-2026-12-01/certification-records.jsonl").read_text().splitlines()]
(TGT := WORK/"targets").mkdir(exist_ok=True)
for r in recs:
    cid = r["target"]
    text = f"p cnf {nv} {len(row)+47}\n" + body + "".join(f"{u} 0\n" for u in K.case_pins(cases[cid]))
    p = TGT/f"case{cid}.cnf"; p.write_text(text)
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    assert got == r["target_cnf_sha256"], (cid, got, r["target_cnf_sha256"])
print("case-pins.txt:", len(cases), "cases; six target CNF hashes match certification-records.jsonl")
