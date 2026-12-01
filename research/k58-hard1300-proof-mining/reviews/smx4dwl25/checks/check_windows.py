"""Independent native CaDiCaL solves plus explicit model validation on local windows."""
from pathlib import Path
import subprocess,json,hashlib
R=Path.cwd();M=R/'.ultramath/smx4dwl25/m2/work';OUT=R/'.scratch/hard1300-mining-review/smx4dwl25'
def read(p):
 ls=p.read_text().splitlines();nv,nc=int(ls[0].split()[2]),int(ls[0].split()[3]);cs=[tuple(map(int,l.split()[:-1])) for l in ls[1:] if l and not l.startswith(('p','c'))];assert nc==len(cs);return nv,cs
def solve(p):
 r=subprocess.run(['cadical',str(p)],capture_output=True,text=True,timeout=60)
 (OUT/(p.stem+'.log')).write_text(r.stdout+r.stderr)
 sat='s SATISFIABLE' in r.stdout;unsat='s UNSATISFIABLE' in r.stdout
 assert r.returncode in ([10] if sat else [20]),(p,r.returncode,r.stdout[-1000:])
 assert sat!=unsat
 if unsat:return 'UNSAT',None
 ass={}
 for line in r.stdout.splitlines():
  if line.startswith('v '):
   for x in map(int,line.split()[1:]):
    if x:ass[abs(x)]=x>0
 nv,cs=read(p)
 covered={abs(x) for c in cs for x in c}
 assert covered<=set(ass),(p,len(covered-set(ass)))
 bad=next((c for c in cs if not any(ass[abs(x)]==(x>0) for x in c)),None)
 assert bad is None,(p,bad,{x:ass.get(abs(x)) for x in bad})
 return 'SAT',{'variables_asserted':len(ass),'variables_relevant':len(covered),'clauses_evaluated':len(cs)}
def query(base,C,tag):
 nv,cs=read(M/base);cs+= [(-l,) for l in C]
 p=OUT/(tag+'.cnf');p.write_text(f'p cnf {nv} {len(cs)}\n'+'\n'.join(' '.join(map(str,c))+' 0' for c in cs)+'\n')
 return p
C=(-354,-368,347,351)
rec=[]
for p,expect in [(M/'WU20.cnf','SAT'),(M/'W12.cnf','SAT'),(query('WU20.cnf',C,'m2-valid-star-pair'),'UNSAT'),(query('WT20.cnf',C,'m2-wrong-template'),'SAT'),(query('WU20.cnf',C[:-1],'m2-strengthened'),'SAT')]:
 verdict,model=solve(p);assert verdict==expect,(p,verdict,expect)
 rec.append(dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),native=verdict,model_validation=model,clauses=len(read(p)[1])))
 print(p.name,verdict,model)
OUT.joinpath('windows.json').write_text(json.dumps(rec,indent=2)+'\n')
OUT.joinpath('windows.log').write_text('\n'.join(json.dumps(x) for x in rec)+'\n')
