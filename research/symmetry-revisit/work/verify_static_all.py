import concurrent.futures,hashlib,json,os,re,subprocess,time
BASE=".ultramath/smx54v3b8/m1/work"
OUT="research/symmetry-revisit/work/static-replays"
os.makedirs(OUT,exist_ok=True)
records=[json.loads(l) for l in open(BASE+"/cnf/runs.jsonl")]
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b)
 return h.hexdigest()
def parse(log,prefix):
 def get(name):
  m=re.search(r'c '+name+r':\s+(\d+)',log)
  return int(m.group(1)) if m else None
 return {k:get(k) for k in ('conflicts','decisions','propagations')}
def one(r):
 key=f"{r['tag']}.{r['mode']}.seed{r['seed']}"
 cnf=f"{BASE}/cnf/{r['tag']}.{r['mode']}.cnf";out=f"{OUT}/{key}.json"
 if os.path.exists(out):return json.load(open(out))
 res={"key":key,"cnf_sha_match":sha(cnf)==r['formula_sha256']};proof=f"{OUT}/{key}.drat"
 t=time.time();p=subprocess.run([".scratch/satcheck/bin/kissat","-s","--time=120",f"--seed={r['seed']}",cnf,proof],capture_output=True,text=True)
 solverlog=p.stdout+p.stderr;open(f"{OUT}/{key}.solver.log","w").write(solverlog)
 res.update(rc=p.returncode,solve_wall=round(time.time()-t,2),counts=parse(solverlog,'c'))
 res["counter_match"]=all(res["counts"][k]==r[k] for k in ("conflicts","decisions","propagations"))
 res["proof_sha_match"]=r.get('drat_sha256') is not None and sha(proof)==r['drat_sha256']
 if p.returncode==20:
  t=time.time();q=subprocess.run([".scratch/satcheck/bin/drat-trim",cnf,proof],capture_output=True,text=True)
  txt=q.stdout+q.stderr;open(f"{OUT}/{key}.trim.log","w").write(txt)
  res.update(drat_verified="s VERIFIED" in txt,trim_seconds=round(time.time()-t,2),
             notes=[l.strip() for l in txt.splitlines() if any(z in l for z in ("VERIFIED","clauses in core","RAT lemmas"))])
 if os.path.exists(proof):os.remove(proof)
 json.dump(res,open(out,"w"),indent=1);print(json.dumps(res),flush=True);return res
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rs=list(ex.map(one,records))
 ok=all(r['rc']==20 and r.get('drat_verified') and r['cnf_sha_match'] and r['counter_match'] and r['proof_sha_match'] for r in rs)
 print("DONE",len(rs),"all_exact_and_verified",ok,flush=True)
 json.dump({"all_exact_and_verified":ok,"n":len(rs)},open(OUT+"/summary.json","w"))
 assert ok
