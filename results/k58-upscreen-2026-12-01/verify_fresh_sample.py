"""Independent sample checks of the narrowly scoped UP-screen."""
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
WORK = HERE / "work"
CHECKER = HERE / "bin/drat-trim"
ROW = ROOT / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
spec = importlib.util.spec_from_file_location("encoder", ROOT / "results/k58-pin-node-closures-2026-11-30/code/k58m7.py")
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)
nv, clauses = K.parse_cnf(ROW)
cases = K.case_list(clauses)
screen = {int(a): int(b) for a, b in (line.split() for line in (WORK / "up-all.txt").read_text().splitlines())}
assert len(screen) == len(cases) == 125248
assert hashlib.sha256(ROW.read_bytes()).hexdigest() == "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
previous = json.loads((HERE / "out/screen-validation.json").read_text())
old_sample = {r["case"] for r in previous["records"]}
cells = {}
for i, result in screen.items():
    cells.setdefault((cases[i][0], result), []).append(i)
rng = random.Random(20261202)
sample = []
for key, ids in sorted(cells.items()):
    for i in rng.sample(ids, len(ids)):
        if i not in old_sample:
            sample.append(i)
            if sum(1 for t in sample if (cases[t][0], screen[t]) == key) == 2:
                break
assert len(sample) == 16 and len(set(sample)) == 16
assert not set(sample).intersection(old_sample)
raw = ROW.read_text().splitlines()
h = next(i for i, line in enumerate(raw) if line.startswith("p "))
body = "\n".join(line.strip() for line in raw[h+1:] if line.strip()) + "\n"
proof = WORK / "empty.drat"
proof.write_text("0\n")
assert proof.read_bytes() == b"0\n"
base_units = [c[0] for c in clauses if len(c) == 1]


def naive_up(units):
    """A completely separate naive fixpoint propagation, no watches."""
    values = {}
    for lit in base_units + list(units):
        if values.get(abs(lit), lit > 0) != (lit > 0):
            return False, len(values)
        values[abs(lit)] = lit > 0
    rounds = 0
    while True:
        rounds += 1
        changed = False
        for clause in clauses:
            if any(values.get(abs(l)) == (l > 0) for l in clause):
                continue
            remaining = [l for l in clause if abs(l) not in values]
            if not remaining:
                return False, len(values)
            if len(remaining) == 1:
                lit = remaining[0]
                if values.get(abs(lit), lit > 0) != (lit > 0):
                    return False, len(values)
                values[abs(lit)] = lit > 0
                changed = True
        if not changed:
            return True, len(values)


records = []
for cid in sorted(sample):
    units = list(K.case_pins(cases[cid]))
    assert len(units) == len(set(units)) == 47
    text = f"p cnf {nv} {len(clauses)+47}\n" + body + "".join(f"{u} 0\n" for u in units)
    cnf = WORK / "sample.cnf"
    cnf.write_text(text)
    # Test the actual two bytes, not a modified negative control.
    start = time.monotonic()
    proc = subprocess.run([str(CHECKER), str(cnf), str(proof), "-p", "-U", "-W", "-I", "-t", "300"], capture_output=True, text=True, timeout=330)
    elapsed = time.monotonic() - start
    log = proc.stdout + proc.stderr
    output = log.upper()
    assert "WARNING" not in output and "ERROR" not in output
    marker = "VERIFIED" if "s VERIFIED" in proc.stdout.splitlines() else "NOT VERIFIED"
    assert marker in {"VERIFIED", "NOT VERIFIED"}
    expected = bool(screen[cid])
    assert (marker == "VERIFIED") == expected, (cid, marker, screen[cid], log)
    naive_ok, assigned = naive_up(units)
    assert naive_ok == (not expected), (cid, naive_ok, expected)
    record = {"case": cid, "shape": cases[cid][0], "screen": screen[cid],
              "drat": marker, "naive_fixpoint_no_conflict": naive_ok,
              "assigned_literals": assigned, "checker_seconds": round(elapsed, 3),
              "cnf_sha256": hashlib.sha256(text.encode()).hexdigest(),
              "proof_sha256": hashlib.sha256(b"0\n").hexdigest(),
              "proof_bytes": 2}
    records.append(record)
    print(json.dumps(record), flush=True)
assert not set(r["case"] for r in records).intersection(old_sample)
summary = {"status": "PASS", "count": len(records), "records": records,
           "note": "distinct fresh stratified sample; drat-trim validated empty proof bit-exactly and independently compared with naive fixpoint unit propagation"}
(HERE / "out/fresh-sample.json").write_text(json.dumps(summary, indent=1) + "\n")
print("PASS: fresh 16-case four-shape/two-polarity sample; independent byte and fixpoint agreement")
