#!/usr/bin/env python3
"""Re-check every claim made in proof.md from scratch.

Run from .ultramath/smx51s2by/m1. Requires code/rupcheck to be built
(gcc -O2 -march=native -o code/rupcheck code/rupcheck.c).
"""
import hashlib, importlib.util, json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[2]
WORK = HERE/"work"; OUT = HERE/"out"
ROW = REPO/"research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + str(extra)) if extra else ""))
    if not cond: fails.append(name)

# 1. object identities
check("row.cnf sha256", hashlib.sha256(ROW.read_bytes()).hexdigest() == "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71")
spec = importlib.util.spec_from_file_location("k58m7", REPO/"results/k58-pin-node-closures-2026-11-30/code/k58m7.py")
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
nv, row = K.parse_cnf(ROW)
check("row size 17847/169339", (nv, len(row)) == (17847, 169339), (nv, len(row)))
cases = K.case_list(row)
check("125,248 listed cases", len(cases) == 125248, len(cases))
check("case pins are 47 literals", all(len(K.case_pins(c)) == 47 for c in cases[:2000]))

# 2. six target CNFs rebuild to the recorded hashes
recs = [json.loads(l) for l in (REPO/"results/k58-six-parent-exclusions-2026-12-01/certification-records.jsonl").read_text().splitlines()]
raw = ROW.read_text().splitlines()
h = next(i for i, l in enumerate(raw) if l.startswith("p "))
body = "\n".join(l.strip() for l in raw[h+1:] if l.strip()) + "\n"
ok = True
for r in recs:
    cid = r["target"]
    text = f"p cnf {nv} {len(row)+47}\n" + body + "".join(f"{u} 0\n" for u in K.case_pins(cases[cid]))
    got = hashlib.sha256(text.encode()).hexdigest()
    ok &= (got == r["target_cnf_sha256"])
check("six target CNFs rebuild to recorded sha256", ok)

# 3. accepted union size
folder = REPO/"results/k58-pin-node-closures-2026-11-30"
union = set()
for name in ("rup58754.json","ac40425.json","direct18.json","bare-core-222.json","new-cases.json"):
    union |= set(json.loads((folder/name).read_text()))
union |= set(json.loads((REPO/"results/k58-new-hard-parents-2026-11-30/new-cases.json").read_text()))
union |= {13319,63495,1634,1166,1825,1828,1044,1047,1189,1198,1281,1285}
check("accepted union is 65,796", len(union) == 65796, len(union))

# 4. re-run the screen from scratch and compare
pins = WORK/"case-pins.txt"
if not pins.exists():
    subprocess.run([sys.executable, str(HERE/"code/make_case_pins.py")], check=True)
sres = WORK/"up-all-verify.txt"
subprocess.run([str(HERE/"code/rupcheck"), "--upscreen", str(ROW), str(pins), str(sres)], check=True)
screen = {int(a): int(b) for a, b in (l.split() for l in sres.read_text().splitlines())}
P = {i for i, v in screen.items() if v == 1}
rup = set(json.loads((folder/"rup58754.json").read_text()))
check("propagation count = 58,754", len(P) == 58754, len(P))
check("propagation set equals rup58754.json", P == rup, (len(P-rup), len(rup-P)))
check("propagation inside the union", P <= union, len(P-union))
check("union minus propagation = 7,042", len(union - P) == 7042, len(union-P))
check("six new IDs are non-UP", not (P & {1044,1047,1189,1198,1281,1285}))

# 5. core rescan
cr = json.loads((OUT/"core-rescan.json").read_text())
check("8 donors rescanned", len(cr) == 8, len(cr))
check("every rescanned donor has 15 used pins, coverage 1, no open extension",
      all(r["used_count"] == 15 and r["extensions"] == 1 and r["open_extensions"] == [] for r in cr))

# 6. screen validation
sv = json.loads((OUT/"screen-validation.json").read_text())
check("64/64 screen-vs-drat-trim agreement (4 shapes x 2 polarities)", sv["all_agree"] and len(sv["records"]) == 64)

# 7. trim measurement totals
tm = json.loads((OUT/"trim-measurement.json").read_text())
check("six certificates, all verdicts preserved",
      len(tm) == 6 and all(r["baseline_ok"] and r["trim_ok"] and r["trimmed_ok"] for r in tm))
check("baseline bytes total 136,540,611", sum(r["raw_bytes"] for r in tm) == 136540611)
check("trimmed bytes total 124,818,092", sum(r["trimmed_bytes"] for r in tm) == 124818092)

print()
print("ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILED: {fails}")
sys.exit(0 if not fails else 1)
