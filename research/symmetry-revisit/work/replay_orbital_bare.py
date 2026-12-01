import concurrent.futures,hashlib,json,os,subprocess,time
RIDS=['6ff2487f','099c4fec']
FULL=['6ff2487f754731fec72f215ac99f30493b77b11700e1df3453be9d1d4196e958','099c4fec05d6d9486fe6392a7c8fa92e2c90a6342073a1712d5507b80078a251']
def one(t):
 tag,rid=t;cnf=f'.ultramath/smx54v3b8/m2/work/r{tag}.bare.cnf'
 out=f'research/symmetry-revisit/checks/orbital-{tag}-bare'
 drat=out+'.drat';t=time.time()
 p=subprocess.run(['.scratch/satcheck/bin/kissat','-q','--time=120',cnf,drat],capture_output=True,text=True)
 res={'row':rid,'rc':p.returncode,'seconds':round(time.time()-t,2),'cnf_sha256':hashlib.sha256(open(cnf,'rb').read()).hexdigest()}
 if p.returncode==20:
  q=subprocess.run(['.scratch/satcheck/bin/drat-trim',cnf,drat],capture_output=True,text=True)
  text=q.stdout+q.stderr;open(out+'.trim.log','w').write(text)
  res.update(verified='s VERIFIED' in text,notes=[l.strip() for l in text.splitlines() if any(z in l for z in ('VERIFIED','clauses in core','RAT lemmas'))])
 os.remove(drat)
 print(json.dumps(res),flush=True);return res
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
 rs=list(ex.map(one,zip(RIDS,FULL)))
assert all(r['rc']==20 and r.get('verified') for r in rs)
