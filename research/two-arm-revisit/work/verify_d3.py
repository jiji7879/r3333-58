"""Coordinator's independent check of swarm smx4t4hl6 m3/D3.

For every design record: rebuild the cube from the design alone, compare the CNF
sha256 with the member's log, solve fresh with CaDiCaL, and replay the fresh proof
with drat-trim (no -i/-w). Proofs are deleted after checking; only the log remains.
"""
import hashlib, json, os, subprocess, sys, time, glob

M3 = ".ultramath/smx4t4hl6/m3"
sys.path.insert(0, os.path.join(M3, "tools"))
from jrun import ALL_FAM, CADICAL, DRATTRIM, make_instance, check_design  # noqa

OUT = "research/two-arm-revisit/work/d3check"
os.makedirs(OUT, exist_ok=True)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

recs = []
for f in sorted(glob.glob(os.path.join(M3, "log/*.jsonl"))):
    for line in open(f):
        r = json.loads(line); r["src"] = f; recs.append(r)
extra = os.path.join(M3, "log/L3wit_design.json")
if os.path.exists(extra):
    r = json.load(open(extra)); r["src"] = extra; recs.append(r)

logpath = os.path.join(OUT, "verify.jsonl")
done = set()
if os.path.exists(logpath):
    for line in open(logpath):
        done.add(json.loads(line)["key"])
log = open(logpath, "a", buffering=1)

for i, r in enumerate(recs):
    key = f"{r['src']}:{r['tag']}"
    if key in done:
        continue
    design = [tuple(sorted(s)) for s in r["design"]]
    legal = check_design(design)
    inst = os.path.join(OUT, "cube.cnf"); proof = os.path.join(OUT, "cube.drat")
    t0 = time.time()
    cnf, cell, prs, slots, idx = make_instance(design, ALL_FAM, inst)
    build_s = round(time.time() - t0, 2)
    h = sha(inst)
    p = subprocess.run([CADICAL, "-t", "60", inst, proof], capture_output=True, text=True)
    verdict = {10: "SAT", 20: "UNSAT"}.get(p.returncode, "UNKNOWN")
    verified = False; notes = []
    if p.returncode == 20:
        q = subprocess.run([DRATTRIM, inst, proof], capture_output=True, text=True)
        o = q.stdout + q.stderr
        verified = "s VERIFIED" in o
        notes = [l.strip() for l in o.splitlines() if "VERIFIED" in l or "RAT lemmas" in l
                 or "clauses in core" in l]
    rec = {"key": key, "tag": r["tag"], "src": r["src"], "legal": legal,
           "nv": cnf.nv, "ncl": len(cnf.clauses),
           "cnf_sha_matches_log": h == r["cnf_sha256"],
           "rc": p.returncode, "verdict": verdict, "drat_verified": verified,
           "notes": notes, "build_s": build_s,
           "member_conflicts": r.get("conflicts"), "member_verdict": r.get("verdict")}
    log.write(json.dumps(rec) + "\n")
    for f in (inst, proof):
        if os.path.exists(f): os.remove(f)
    print(i + 1, "/", len(recs), key, verdict, verified,
          "hashmatch" if rec["cnf_sha_matches_log"] else "HASH-MISMATCH", flush=True)
print("DONE", len(recs))
