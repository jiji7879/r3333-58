import concurrent.futures,hashlib,itertools,json,os,re,subprocess,sys,time
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
BASE='.ultramath/smx54v3b8/m1/work/cnf'
OUT='research/methods-revisit/work/degreecaps'
os.makedirs(OUT,exist_ok=True)
TAGS=['6ff2487f754731fe','f5bf4ebf9bd3c18d','a223f3eb99a2afee','d0c32fbe2a712f66','fcbc911974cabf8b','62f448099f09e295','a5d302b2af1820aa','e7c6474a019085f4']
RECORDS=[json.loads(l) for l in open(BASE+'/runs.jsonl')]
def sha(p):return hashlib.sha256(open(p,'rb').read()).hexdigest()
def count(log,k):
 m=re.search(r'c '+k+r':\s+(\d+)',log);return int(m.group(1)) if m else None
# Cardinality semantic control on a small 57-literal cap.
for true_count in range(15,18):
 lits=list(range(1,58));vp=IDPool(start_from=58)
 e=CardEnc.atmost(lits=lits,bound=16,vpool=vp,encoding=EncType.kmtotalizer)
 cnf=[list(c) for c in e.clauses]+[[i] for i in range(1,true_count+1)]
 from pysat.solvers import Glucose3
 with Glucose3(bootstrap_with=cnf) as s:r=s.solve()
 assert r==(true_count<=16),(true_count,len(e.clauses),r)
print('PASS kmtotalizer 57-at-most-16 controls 15/16 SAT 17 UNSAT',flush=True)
def lit(u,v,c):
 if u>v:u,v=v,u
 i=u*(116-u-1)//2+(v-u-1)
 return 4*i+1+c
def one(tag):
 src=f'{BASE}/{tag}.bare.cnf';dst=f'{OUT}/{tag}.km.cnf';drat=f'{OUT}/{tag}.drat'
 vp=IDPool(start_from=6613);extra=[]
 for v in range(58):
  for c in range(4):
   L=[lit(v,w,c) for w in range(58) if w!=v]
   extra.extend(CardEnc.atmost(lits=L,bound=16,vpool=vp,encoding=EncType.kmtotalizer).clauses)
 base=[];header=None
 for line in open(src):
  if line.startswith('p'):header=line.strip();continue
  if line.startswith('c') or not line.strip():continue
  base.append(list(map(int,line.split()[:-1])))
 with open(dst,'w') as g:
  g.write(f'p cnf {max(vp.top,6612)} {len(base)+len(extra)}\n')
  for c in base+extra:g.write(' '.join(map(str,c))+' 0\n')
 r={'tag':tag,'base_cnf_sha256':sha(src),'cap_cnf_sha256':sha(dst),'bare_vars':6612,'bare_clauses':len(base),
    'cap_vars':max(vp.top,6612),'added_clauses':len(extra),'cap_clauses':len(base)+len(extra)}
 t=time.time();p=subprocess.run(['.scratch/satcheck/bin/kissat','-s','--seed=0','--conflicts=2000000','--time=300',dst,drat],capture_output=True,text=True)
 log=p.stdout+p.stderr;open(f'{OUT}/{tag}.solver.log','w').write(log)
 r.update(rc=p.returncode,wall=round(time.time()-t,3),**{k:count(log,k) for k in ('conflicts','decisions','propagations')})
 if p.returncode==20:
  q=subprocess.run(['.scratch/satcheck/bin/drat-trim',dst,drat],capture_output=True,text=True)
  txt=q.stdout+q.stderr;open(f'{OUT}/{tag}.trim.log','w').write(txt)
  r.update(drat_verified='s VERIFIED' in txt,proof_bytes=os.path.getsize(drat),
           notes=[l.strip() for l in txt.splitlines() if any(z in l for z in ('VERIFIED','clauses in core','RAT lemmas'))])
 bare=next(x for x in RECORDS if x['tag']==tag and x['mode']=='bare' and x['seed']==0)
 r['bare_rec']=bare
 if os.path.exists(drat):os.remove(drat)
 os.remove(dst)
 json.dump(r,open(f'{OUT}/{tag}.json','w'),indent=1);print(json.dumps({k:v for k,v in r.items() if k!='bare_rec'}),flush=True)
 return r
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rs=list(ex.map(one,TAGS))
 done=[r for r in rs if r['rc']==20 and r.get('drat_verified')]
 print('COMPLETED VERIFIED',len(done),'of',len(rs),flush=True)
