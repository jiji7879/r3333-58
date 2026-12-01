#!/usr/bin/env python3
"""Triage a candidate case ID before spending any checker or solver time.

Usage: python3 code/triage.py <case_id> [<case_id> ...]

For each case it reports, in order of cost:
  1. is it in the accepted union?                       (set lookup)
  2. if not: is it refuted by unit propagation alone?    (`rupcheck --upscreen`, ~12 us/case)
     If yes, the certificate is the 2-byte proof "0" and drat-trim verifies it in ~0.23 s.
  3. if not: does any retained donor core (14-15 pins) lie inside its pins?
     If yes, the donor proof can be replayed directly on its exact CNF.
  4. otherwise: it needs a genuinely new non-UP proof on row.cnf + its 47 pins.
"""
import importlib.util, json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[3]
WORK = HERE.parent/"work"
ROW = REPO/"research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
spec = importlib.util.spec_from_file_location("k58m7", REPO/"results/k58-pin-node-closures-2026-11-30/code/k58m7.py")
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
nv, row = K.parse_cnf(ROW); cases = K.case_list(row)

U = set()
folder = REPO/"results/k58-pin-node-closures-2026-11-30"
for n in ("rup58754.json","ac40425.json","direct18.json","bare-core-222.json","new-cases.json"):
    U |= set(json.loads((folder/n).read_text()))
U |= set(json.loads((REPO/"results/k58-new-hard-parents-2026-11-30/new-cases.json").read_text()))
U |= {13319,63495,1634,1166,1825,1828,1044,1047,1189,1198,1281,1285}

cores = []
for line in (HERE.parent/"out"/"core-rescan.jsonl").read_text().splitlines():
    r = json.loads(line); cores.append((r["donor"], set(r["used"])))
for line in (REPO/"results/k58-six-parent-exclusions-2026-12-01/core-scan/records.jsonl").read_text().splitlines():
    r = json.loads(line); cores.append((f"bare{r['case']}", set(r["used"])))

ids = [int(a) for a in sys.argv[1:]]
if not ids:
    print(__doc__); sys.exit(2)
with tempfile.TemporaryDirectory() as td:
    sel = Path(td)/"sel.txt"
    sel.write_text("".join("%d %s 0\n" % (i, " ".join(map(str, K.case_pins(cases[i])))) for i in ids))
    out = Path(td)/"res.txt"
    subprocess.run([str(HERE/"rupcheck"), "--upscreen", str(ROW), str(sel), str(out)], check=True,
                   stdout=subprocess.DEVNULL)
    screen = {int(a): int(b) for a, b in (l.split() for l in out.read_text().splitlines())}
for i in ids:
    pins = set(K.case_pins(cases[i]))
    if i in U:
        print(f"case {i}: already in the accepted 65,796 union"); continue
    if screen[i]:
        print(f"case {i}: UP-refuted -> admissible with the 2-byte proof '0' (0.23 s drat-trim)")
        continue
    hits = [t for t, c in cores if c <= pins]
    if hits:
        print(f"case {i}: not UP, but donor core(s) {hits} lie inside its pins -> replay that donor proof on its exact CNF")
    else:
        print(f"case {i}: not UP, no retained core covers it -> needs a new non-UP proof on row.cnf + 47 pins")
