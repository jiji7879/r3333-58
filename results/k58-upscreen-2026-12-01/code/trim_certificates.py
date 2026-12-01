#!/usr/bin/env python3
"""Measure certificate compaction for the six admitted second-sender certificates.

For each certificate we do, back to back under the same machine contention:
  A. baseline: replay the retained normalized proof (drat-trim -p -U -W -I);
  B. trim:     the same replay plus -l (core lemmas) and -c (core CNF);
  C. trimmed:  replay the trimmed proof against the SAME original target CNF.
A. and C. are the numbers that matter for an audit; B. is the one-off cost of
producing a smaller artifact.  Nothing here changes the verdict or the CNF.
"""
import gzip, hashlib, json, shutil, subprocess, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
WORK = HERE.parent/"work"
OUT = WORK/"trim6"; OUT.mkdir(parents=True, exist_ok=True)
CHECKER = HERE.parent / "bin/drat-trim"
TGT = WORK/"targets"
PROOFS = REPO/"results/k58-six-parent-exclusions-2026-12-01/certified-proofs"

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        while True:
            b=f.read(1<<20)
            if not b: break
            h.update(b)
    return h.hexdigest()

def run(args, timeout=1800):
    t0=time.monotonic()
    r=subprocess.run([str(CHECKER)]+args, capture_output=True, text=True, timeout=timeout)
    return r, time.monotonic()-t0

recs=[]
for cid in (1044,1047,1189,1198,1281,1285):
    cnf = TGT/f"case{cid}.cnf"
    raw = WORK/"raw"/f"case{cid}.drat"
    if not raw.exists():
        with gzip.open(PROOFS/f"case{cid}.normalized.drat.gz",'rb') as s, open(raw,'wb') as d:
            shutil.copyfileobj(s,d)
    trim = OUT/f"case{cid}.trim.drat"; core = OUT/f"case{cid}.core.cnf"
    rA,tA = run([str(cnf),str(raw),"-p","-U","-W","-I","-t","1800"])
    okA = rA.returncode==0 and "s VERIFIED" in rA.stdout.splitlines()
    rB,tB = run([str(cnf),str(raw),"-p","-U","-W","-I","-t","1800","-l",str(trim),"-c",str(core)])
    okB = rB.returncode==0 and "s VERIFIED" in rB.stdout.splitlines()
    rC,tC = run([str(cnf),str(trim),"-p","-U","-W","-I","-t","1800"])
    okC = rC.returncode==0 and "s VERIFIED" in rC.stdout.splitlines()
    def coreline(txt):
        for l in txt.splitlines():
            if "clauses in core" in l or "lemmas in core" in l: pass
        return [l.strip() for l in txt.splitlines() if "in core" in l]
    rec = {"case":cid,"cnf_sha256":sha(cnf),"baseline_ok":okA,"trim_ok":okB,"trimmed_ok":okC,
           "baseline_seconds":round(tA,2),"trim_pass_seconds":round(tB,2),"trimmed_seconds":round(tC,2),
           "raw_bytes":raw.stat().st_size,"trimmed_bytes":trim.stat().st_size,
           "core_clauses_bytes":core.stat().st_size,
           "baseline_core":coreline(rA.stdout),"trimmed_core":coreline(rC.stdout),
           "trimmed_sha256":sha(trim)}
    recs.append(rec)
    print(f"case {cid}: base {tA:6.2f}s {rec['raw_bytes']:>10d}B -> trimmed {tC:6.2f}s {rec['trimmed_bytes']:>10d}B "
          f"({100*rec['trimmed_bytes']/rec['raw_bytes']:.1f}%) ok={okA}/{okB}/{okC}", flush=True)
json.dump(recs, open(HERE.parent/"out"/"trim-measurement.json","w"), indent=1)
tb=sum(r['baseline_seconds'] for r in recs); tc=sum(r['trimmed_seconds'] for r in recs)
print(f"TOTAL baseline {tb:.1f}s / {sum(r['raw_bytes'] for r in recs)}B  trimmed {tc:.1f}s / {sum(r['trimmed_bytes'] for r in recs)}B")
