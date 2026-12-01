"""Coordinator's strict verification of smx4t4hl6 m2/D1 (19 arm-B pins)."""
import concurrent.futures, glob, gzip, hashlib, json, os, shutil, subprocess, sys, time
M2 = ".ultramath/smx4t4hl6/m2"
sys.path.insert(0, M2)
sys.path.insert(0, os.path.join(M2, "tools"))
from mkpin import build_pin
OUT = "research/two-arm-revisit/work/d1check"
os.makedirs(OUT, exist_ok=True)
DRAT = ".scratch/satcheck/bin/drat-trim"
CAD = "/opt/lean/bin/cadical"
pool = json.load(open(os.path.join(M2, "out/pool.json")))
records = [json.loads(l) for l in open(os.path.join(M2, "out/results.jsonl"))]
unsat = {r["idx"]: r for r in records if r["verdict"] == "UNSAT"}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def check(k):
    r = unsat[k]
    base = os.path.join(OUT, f"pin_{k:02d}")
    cnf = base + ".cnf"
    body, units, nv, nb, nu = build_pin(pool[k])
    with open(cnf, "w") as f:
        f.write(f"p cnf {nv} {nb+nu}\n"); f.writelines(body); f.writelines(units)
    ch = sha(cnf)
    member_file = os.path.join(M2, f"out/pin_{k:02d}.cnf")
    member_h = sha(member_file)
    out = {"idx": k, "cnf_sha_matches_log": ch == r["cnf_sha256"],
           "cnf_matches_member_file": ch == member_h, "cnf_sha256": ch}
    gz = os.path.join(M2, f"out/proof_{k:02d}.drat.gz")
    proof = base + ".drat"; origin = None
    if os.path.exists(gz):
        with gzip.open(gz, "rb") as fi, open(proof, "wb") as fo:
            shutil.copyfileobj(fi, fo)
        origin = "member-retained"
    else:
        cap = max(700, r["cap"])
        t = time.time()
        p = subprocess.run([CAD, "-t", str(cap), cnf, proof], capture_output=True, text=True)
        out.update(rc=p.returncode, fresh_seconds=round(time.time()-t, 1),
                   fresh_conflicts=next((int(l.split()[2]) for l in p.stdout.splitlines()
                                         if "conflicts:" in l), None))
        if p.returncode != 20:
            out["error"] = "fresh solve did not return UNSAT"
            return finish(out, cnf, proof)
        origin = "fresh-cadical"
    out["proof_origin"] = origin
    out["proof_sha256"] = sha(proof)
    out["proof_sha_matches_log"] = out["proof_sha256"] == r["proof_sha256"]
    t = time.time()
    q = subprocess.run([DRAT, cnf, proof], capture_output=True, text=True)
    text = q.stdout + q.stderr
    open(base + ".trim.log", "w").write(text)
    out.update(drat_seconds=round(time.time()-t, 1),
               drat_verified="s VERIFIED" in text,
               notes=[l.strip() for l in text.splitlines()
                      if any(s in l for s in ("VERIFIED", "clauses in core", "RAT lemmas"))])
    return finish(out, cnf, proof)

def finish(out, cnf, proof):
    key = f"idx_{out['idx']:02d}"
    with open(os.path.join(OUT, key + ".json"), "w") as f: json.dump(out, f, indent=1)
    for p in (cnf, proof):
        if os.path.exists(p): os.remove(p)
    print(json.dumps(out), flush=True)
    return out

if __name__ == "__main__":
    todo = sorted(unsat)
    print("verifying", todo, flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        results = list(ex.map(check, todo))
    ok = all(r.get("drat_verified") and r["cnf_matches_member_file"] and
             r["cnf_sha_matches_log"] for r in results)
    print("DONE", len(results), "all_verified", ok, flush=True)
