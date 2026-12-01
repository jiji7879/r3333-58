import hashlib, json, os, subprocess, time
OUT = "research/two-arm-revisit/work/d1check"
cnf = os.path.join(OUT, "pin_03.cnf")
proof = os.path.join(OUT, "pin_03.drat")
if not os.path.exists(cnf):
    import shutil
    shutil.copyfile(".ultramath/smx4t4hl6/m2/out/pin_03.cnf", cnf)
h = hashlib.sha256(open(cnf, "rb").read()).hexdigest()
t = time.time()
p = subprocess.run(["/opt/lean/bin/cadical", "-t", "700", cnf, proof], capture_output=True, text=True)
open(os.path.join(OUT, "idx_03.cadical.log"), "w").write(p.stdout + p.stderr)
out = {"idx": 3, "cnf_sha256": h, "rc": p.returncode, "seconds": round(time.time()-t, 1),
       "conflicts": next((int(l.split()[2]) for l in p.stdout.splitlines() if "conflicts:" in l), None)}
if p.returncode == 20:
    t = time.time()
    q = subprocess.run([".scratch/satcheck/bin/drat-trim", cnf, proof], capture_output=True, text=True)
    text = q.stdout + q.stderr
    open(os.path.join(OUT, "pin_03.trim.log"), "w").write(text)
    out.update(drat_seconds=round(time.time()-t, 1), drat_verified="s VERIFIED" in text,
               notes=[l.strip() for l in text.splitlines() if any(s in l for s in ("VERIFIED", "clauses in core", "RAT lemmas"))])
json.dump(out, open(os.path.join(OUT, "idx_03.json"), "w"), indent=1)
print(json.dumps(out), flush=True)
for f in (cnf, proof):
    if os.path.exists(f): os.remove(f)
