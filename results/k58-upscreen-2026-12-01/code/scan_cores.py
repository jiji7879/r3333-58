#!/usr/bin/env python3
"""Exhaustive exact-formula core scan: every retained row.cnf+47-pin certificate
whose core was never used for containment coverage.

For each donor we (1) rebuild the donor's exact target CNF from the frozen row,
(2) replay its retained proof with drat-trim -c to extract the core clause set,
(3) read off the pins that the core actually uses, and (4) compute the exact
containment coverage over all 125,248 listed cases, minus the accepted union.
Nothing is claimed as an exclusion here: an 'open' candidate is only a candidate
until its own exact CNF has been rebuilt and the proof replayed on it.
"""
import gzip, hashlib, importlib.util, json, os, shutil, subprocess, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
WORK = HERE.parent / "work"
CHECKER = REPO / ".ultramath/smx2ohdb1/m6/bin/drat-trim"
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"

spec = importlib.util.spec_from_file_location("k58m7", REPO/"results/k58-pin-node-closures-2026-11-30/code/k58m7.py")
K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)

def sha(p):
    h = hashlib.sha256()
    with open(p,'rb') as f:
        while True:
            b = f.read(1<<20)
            if not b: break
            h.update(b)
    return h.hexdigest()

def accepted_union():
    ans=set(); folder = REPO/"results/k58-pin-node-closures-2026-11-30"
    for name in ("rup58754.json","ac40425.json","direct18.json","bare-core-222.json","new-cases.json"):
        ans.update(json.loads((folder/name).read_text()))
    ans.update(json.loads((REPO/"results/k58-new-hard-parents-2026-11-30/new-cases.json").read_text()))
    ans.update((13319,63495,1634,1166,1825,1828))
    ans.update((1044,1047,1189,1198,1281,1285))
    return ans

def clauses(path):
    out=[]
    for line in Path(path).read_text().splitlines():
        f=line.split()
        if len(f)>=2 and f[-1]=="0" and f[0].lstrip("-").isdigit():
            out.append(tuple(map(int,f[:-1])))
    return out

def main():
    nv, row = K.parse_cnf(ROW)
    cases = K.case_list(row)
    pinsets = [set(K.case_pins(c)) for c in cases]
    raw = ROW.read_text().splitlines()
    h = next(i for i,l in enumerate(raw) if l.startswith("p "))
    body = "\n".join(l.strip() for l in raw[h+1:] if l.strip()) + "\n"
    union = accepted_union()
    assert len(union)==65796, len(union)
    donors = []
    for cid in (1044,1047,1189,1198,1281,1285):
        donors.append((f"new{cid}", cid, REPO/f"results/k58-six-parent-exclusions-2026-12-01/certified-proofs/case{cid}.normalized.drat.gz", True))
    m6 = REPO/".ultramath/smx2ohdb1/m6/data/proofs"
    for cid in (1096,1097):
        donors.append((f"m6-case{cid}", cid, m6/f"units{cid}_v1.drat.gz", False))
    out = WORK/"trim"; out.mkdir(parents=True, exist_ok=True)
    recs=[]
    for tag, cid, pz, ascii_mode in donors:
        cnf = out/f"{tag}.cnf"; proof = out/f"{tag}.drat"; core = out/f"{tag}.core.cnf"
        units = list(K.case_pins(cases[cid]))
        cnf.write_text(f"p cnf {nv} {len(row)+47}\n" + body + "".join(f"{u} 0\n" for u in units))
        with gzip.open(pz,'rb') as s, open(proof,'wb') as d: shutil.copyfileobj(s,d)
        t0=time.monotonic()
        run = subprocess.run([str(CHECKER),str(cnf),str(proof),*(("-p","-U","-W","-I") if ascii_mode else ("-p","-U","-W")),"-t","1800","-c",str(core)],
                             capture_output=True,text=True)
        secs=time.monotonic()-t0
        ok = run.returncode==0 and "s VERIFIED" in run.stdout.splitlines()
        assert ok, (tag, run.stdout[-2000:], run.stderr[-2000:])
        cs = set(clauses(core))
        used = [u for u in units if (u,) in cs]
        us = set(used)
        ext = [i for i,ps in enumerate(pinsets) if us <= ps]
        openx = [i for i in ext if i not in union]
        recs.append({"donor":tag,"case":cid,"cnf_sha256":sha(cnf),"proof_gzip_sha256":sha(pz),
                     "proof_bytes":proof.stat().st_size,"checker_seconds":round(secs,2),
                     "core_clauses":len(cs),"used_count":len(used),"used":used,
                     "extensions":len(ext),"open_extensions":openx,"core":str(core),"cnf":str(cnf),"proof":str(proof)})
        print(f"{tag:12s} case={cid:5d} core={len(cs):6d} used={len(used):2d} ext={len(ext):3d} open={openx} {secs:6.1f}s", flush=True)
    path = HERE.parent/"out"/"core-rescan.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            r = json.loads(line)
            done.add(r["donor"]); recs.append(r)
    deltas = [r for r in recs if r["donor"] not in done]
    with path.open("a") as f:
        for r in recs:
            if r["donor"] not in done:
                f.write(json.dumps(r) + "\n")
    allrecs = [json.loads(l) for l in path.read_text().splitlines()]
    (HERE.parent/"out"/"core-rescan.json").write_text(json.dumps(allrecs, indent=1))

if __name__=="__main__":
    main()
