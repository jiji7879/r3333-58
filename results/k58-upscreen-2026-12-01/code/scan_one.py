#!/usr/bin/env python3
"""Core scan of one extra exact-formula certificate (same method as scan_cores.py).
Usage: scan_one.py <tag> <case_id> <proof.gz> <ascii 0|1>
Appends to out/core-rescan.jsonl and rewrites out/core-rescan.json."""
import gzip, hashlib, importlib.util, json, shutil, subprocess, sys, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
WORK = HERE.parent/"work"; OUT = HERE.parent/"out"
CHECKER = HERE.parent / "bin/drat-trim"
ROW = REPO/"research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
spec = importlib.util.spec_from_file_location("k58m7", REPO/"results/k58-pin-node-closures-2026-11-30/code/k58m7.py")
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        while True:
            b=f.read(1<<20)
            if not b: break
            h.update(b)
    return h.hexdigest()

tag, cid, pz, ascii_mode = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]=="1"
nv, row = K.parse_cnf(ROW); cases = K.case_list(row)
pinsets = [set(K.case_pins(c)) for c in cases]
raw = ROW.read_text().splitlines()
h = next(i for i,l in enumerate(raw) if l.startswith("p "))
body = "\n".join(l.strip() for l in raw[h+1:] if l.strip()) + "\n"
union=set()
folder = REPO/"results/k58-pin-node-closures-2026-11-30"
for n in ("rup58754.json","ac40425.json","direct18.json","bare-core-222.json","new-cases.json"):
    union |= set(json.loads((folder/n).read_text()))
union |= set(json.loads((REPO/"results/k58-new-hard-parents-2026-11-30/new-cases.json").read_text()))
union |= {13319,63495,1634,1166,1825,1828,1044,1047,1189,1198,1281,1285}
trim = WORK/"trim"; trim.mkdir(parents=True, exist_ok=True)
cnf = trim/f"{tag}.cnf"; proof = trim/f"{tag}.drat"; core = trim/f"{tag}.core.cnf"
units = list(K.case_pins(cases[cid]))
cnf.write_text(f"p cnf {nv} {len(row)+47}\n" + body + "".join(f"{u} 0\n" for u in units))
with gzip.open(pz,'rb') as s, open(proof,'wb') as d: shutil.copyfileobj(s,d)
flags = ["-p","-U"] + (["-I"] if ascii_mode else [])
t0=time.monotonic()
run = subprocess.run([str(CHECKER),str(cnf),str(proof)]+flags+["-t","3000","-c",str(core)], capture_output=True, text=True)
secs=time.monotonic()-t0
ok = run.returncode==0 and "s VERIFIED" in run.stdout.splitlines()
print(run.stdout[-1500:], run.stderr[-500:])
assert ok, (tag, run.returncode)
def clauses(path):
    out=[]
    for line in Path(path).read_text().splitlines():
        f=line.split()
        if len(f)>=2 and f[-1]=="0" and f[0].lstrip("-").isdigit(): out.append(tuple(map(int,f[:-1])))
    return out
cs=set(clauses(core)); used=[u for u in units if (u,) in cs]; us=set(used)
ext=[i for i,ps in enumerate(pinsets) if us <= ps]; openx=[i for i in ext if i not in union]
rec={"donor":tag,"case":cid,"cnf_sha256":sha(cnf),"proof_gzip_sha256":sha(pz),"proof_bytes":proof.stat().st_size,
     "checker_seconds":round(secs,2),"core_clauses":len(cs),"used_count":len(used),"used":used,
     "extensions":len(ext),"open_extensions":openx,"core":str(core),"cnf":str(cnf),"proof":str(proof)}
print(f"{tag} case={cid} core={len(cs)} used={len(used)} ext={len(ext)} open={openx} {secs:.1f}s")
path = OUT/"core-rescan.jsonl"
if path.exists():
    keep=[l for l in path.read_text().splitlines() if json.loads(l)["donor"]!=tag]
    path.write_text("\n".join(keep)+("\n" if keep else ""))
with path.open("a") as f: f.write(json.dumps(rec)+"\n")
(OUT/"core-rescan.json").write_text(json.dumps([json.loads(l) for l in path.read_text().splitlines()], indent=1))
