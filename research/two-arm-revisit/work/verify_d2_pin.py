import gzip, hashlib, itertools, json, os, subprocess, sys
M1 = ".ultramath/smx4t4hl6/m1"
sys.path.insert(0, os.path.join(M1, "tools"))
from enc2 import build
OUT = "research/two-arm-revisit/work/d2check"
os.makedirs(OUT, exist_ok=True)
pin = json.load(open(os.path.join(M1, "cnf/fixB_U.pin.json")))
cnf, cell, q, slots, idx, armour = build(14, 14, None, None, None, tpl="U")
units = []
for k in range(14):
    v = slots[k]; w = pin["words"][k]
    for a in range(15):
        units.append(f"{cell[v, a, w[a]]} 0")
for i, j in itertools.combinations(range(14), 2):
    f = pin["pairs"][f"{i},{j}"]
    x, y = slots[i], slots[j]
    units.append(f"{q[min(x, y), max(x, y), f]} 0")
cube = [l.strip() for l in open(os.path.join(M1, "cnf/fixB_U.cnf")) if l.strip()]
assert cube[0] == "p cnf 34846 114686", cube[0]
assert len(units) == 301
assert cube[-301:] == units, "pin units do not reproduce from pin.json + enc2"
print("PASS: fixB_U.cnf = L6@U (audited encoder) + exactly the 301 pin units from pin.json", flush=True)
proof = os.path.join(OUT, "fixB_U.drat")
with gzip.open(os.path.join(M1, "log/fixB_U.drat.gz"), "rb") as fi, open(proof, "wb") as fo:
    while True:
        b = fi.read(1 << 20)
        if not b: break
        fo.write(b)
h = hashlib.sha256(open(proof, "rb").read()).hexdigest()
print("raw proof", os.path.getsize(proof), h, flush=True)
assert h == "a05eefd1aab3b9a26ff736a1245eb765229e6bf8812a264a130d984d916c9249"
p = subprocess.run([".scratch/satcheck/bin/drat-trim", os.path.join(M1, "cnf/fixB_U.cnf"), proof],
                   capture_output=True, text=True)
out = p.stdout + p.stderr
open(os.path.join(OUT, "drat-trim.log"), "w").write(out)
print("\n".join(l for l in out.splitlines() if any(k in l for k in ("VERIFIED", "core", "RAT", "verification time"))), flush=True)
assert "s VERIFIED" in out, "PROOF DID NOT VERIFY"
os.remove(proof)
print("DONE", flush=True)
