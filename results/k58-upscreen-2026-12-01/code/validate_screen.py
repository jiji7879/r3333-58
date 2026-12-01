#!/usr/bin/env python3
"""End-to-end validation of `rupcheck --upscreen` against drat-trim.

For a deterministic random sample of listed cases we rebuild the exact
row.cnf + 47-pin CNF and hand drat-trim a two-byte proof ("0").  A propagation
conflict means the empty clause is RUP, so drat-trim must print s VERIFIED; a
non-conflict must print s NOT VERIFIED.  Both directions are required; a screen
that over-claims is worthless as an admission filter.
"""
import gzip, hashlib, importlib.util, json, random, subprocess, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
WORK = HERE.parent/"work"
CHECKER = HERE.parent / "bin/drat-trim"
ROW = REPO/"research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
spec = importlib.util.spec_from_file_location("k58m7", REPO/"results/k58-pin-node-closures-2026-11-30/code/k58m7.py")
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)

nv, row = K.parse_cnf(ROW)
cases = K.case_list(row)
raw = ROW.read_text().splitlines()
h = next(i for i,l in enumerate(raw) if l.startswith("p "))
body = "\n".join(l.strip() for l in raw[h+1:] if l.strip()) + "\n"
screen = dict()
for line in (WORK/"up-all.txt").read_text().splitlines():
    i,v = line.split(); screen[int(i)] = int(v)
assert len(screen)==125248
rng = random.Random(20261201)
# stratified: every shape x every polarity, 8 cases per cell
cells = {}
for i,v in screen.items():
    cells.setdefault((cases[i][0], v), []).append(i)
sample = sorted(i for key, ids in sorted(cells.items()) for i in rng.sample(ids, 8))
print("cells:", {k: len(v) for k,v in sorted(cells.items())})
out = WORK/"screen-validate"; out.mkdir(exist_ok=True)
recs=[]
for cid in sample:
    units = list(K.case_pins(cases[cid]))
    cnf = out/f"case{cid}.cnf"
    cnf.write_text(f"p cnf {nv} {len(row)+47}\n" + body + "".join(f"{u} 0\n" for u in units))
    proof = out/f"case{cid}.empty.drat"; proof.write_text("0\n")
    t0=time.monotonic()
    run = subprocess.run([str(CHECKER),str(cnf),str(proof),"-p","-U","-W","-I","-t","600"],
                         capture_output=True,text=True)
    secs=time.monotonic()-t0
    verdict = "VERIFIED" if "s VERIFIED" in run.stdout.splitlines() else "NOT VERIFIED"
    agree = (verdict=="VERIFIED") == (screen[cid]==1)
    recs.append({"case":cid,"screen_conflict":bool(screen[cid]),"drat_verdict":verdict,
                 "agree":agree,"checker_seconds":round(secs,3),"shape":cases[cid][0],
                 "cnf_sha256":hashlib.sha256(cnf.read_bytes()).hexdigest(),
                 "proof_sha256":hashlib.sha256(proof.read_bytes()).hexdigest(),
                 "proof_bytes":proof.stat().st_size,
                 "drat_tail":"\n".join(run.stdout.splitlines()[-3:])})
    print(f"case {cid:6d} screen={screen[cid]} drat={verdict:12s} agree={agree} {secs:6.3f}s", flush=True)
W = sum(r["checker_seconds"] for r in recs)
json.dump({"records":recs,"all_agree":all(r["agree"] for r in recs),
           "total_checker_seconds":round(W,2),"mean_seconds":round(W/len(recs),4)},
          open(HERE.parent/"out"/"screen-validation.json","w"), indent=1)
print("all_agree:", all(r["agree"] for r in recs), "mean 2-byte-proof admission:", round(W/len(recs),3), "s")
