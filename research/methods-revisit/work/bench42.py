import hashlib,json,os,re,subprocess,sys,time
sys.path.insert(0,'.ultramath/smwrmwgf7/m1')
import ladder
sys.path.insert(0,'results/hailmary-3')
import cut as hall
sys.path.insert(0,'results/hailmary-6')
import setenc
TPL=ladder.load_col(ladder.TPL_DEFAULT)
W={}
for line in open('results/hailmary-3/source.wit'):
 t=line.split()
 if t and t[0]=='word':W[int(t[1])]=tuple(int(v) for v in t[2:])
# The retained source uses the Lean point order.  Its stated
# Lean-to-file permutation is P; invert it to get ladder.py's native labels.
P=[3,11,1,9,2,8,0,10,14,4,12,6,13,5,7]
inv=[0]*15
for i,p in enumerate(P):inv[p]=i
W=[tuple(W[i][a] for a in inv) for i in range(14)]
assert len(W)==14
for word in W:
 assert word.count(0)==5
 for f in (1,2,3):
  M=[a for a in range(15) if word[a]==f]
  import itertools
  for a,b in itertools.combinations(M,2):assert TPL[a][b]!=f-1,(f,a,b)
OUT='research/methods-revisit/work/42'
os.makedirs(OUT,exist_ok=True)
def build(tag):
 cnf,cell,q,S,N=ladder.build(TPL,[14,14,14],xt=True)
 if tag=='hall':
  rows=hall.load_pattern()
  assert len(rows)==10 and sum(len(c) for c,_ in rows)==116
  cnf,nsub=hall.add_cut(cnf,cell,rows)
 elif tag=='sets':
  for f in (1,2,3):
   for I in setenc.indep_sets(TPL,f-1):
    if not I:continue
    for x in range(N):
     sel=cnf.new()
     for a in I:cnf.add([-sel,cell[x,a,f]],'seldef')
     cnf.add([sel]+[-cell[x,a,f] for a in I],'seldef')
 for x in range(14):
  for a in range(15):cnf.add([cell[x,a,W[x][a]]],'pin')
 return cnf

def evaluate(tag,cnf,conflicts=1000000):
 path=f'{OUT}/{tag}.cnf';proof=f'{OUT}/{tag}.drat';log=f'{OUT}/{tag}.solver.log'
 with open(path,'w') as f:
  f.write('p cnf %d %d\n'%(cnf.nv,len(cnf.cl)));f.writelines(' '.join(map(str,c))+' 0\n' for c in cnf.cl)
 sha=hashlib.sha256(open(path,'rb').read()).hexdigest();t=time.time()
 p=subprocess.run(['.scratch/satcheck/bin/kissat','-s','--seed=0',f'--conflicts={conflicts}','--time=300',path,proof],capture_output=True,text=True)
 out=p.stdout+p.stderr;open(log,'w').write(out);wall=time.time()-t
 def count(k):
  m=re.search(r'c '+k+r':\s+(\d+)',out);return int(m.group(1)) if m else None
 r={'tag':tag,'rc':p.returncode,'vars':cnf.nv,'clauses':len(cnf.cl),'cnf_sha256':sha,'wall':round(wall,3),
    **{k:count(k) for k in ('conflicts','decisions','propagations')}}
 if p.returncode==20:
  q=subprocess.run(['.scratch/satcheck/bin/drat-trim',path,proof],capture_output=True,text=True)
  text=q.stdout+q.stderr;open(f'{OUT}/{tag}.trim.log','w').write(text)
  r.update(drat_verified='s VERIFIED' in text,
           notes=[l.strip() for l in text.splitlines() if any(z in l for z in ('VERIFIED','clauses in core','RAT lemmas'))],
           proof_sha256=hashlib.sha256(open(proof,'rb').read()).hexdigest(),proof_bytes=os.path.getsize(proof))
 if os.path.exists(proof):os.remove(proof)
 os.remove(path)
 json.dump(r,open(f'{OUT}/{tag}.json','w'),indent=1);print(json.dumps(r),flush=True);return r
rs=[]
for tag in ('base','hall','sets'):
 # The selector needs 1,012,054 conflicts: a 1M cap is not a verdict.
 rs.append(evaluate(tag,build(tag),4000000))
print('DONE',[(r['tag'],r['rc'],r.get('drat_verified')) for r in rs],flush=True)
assert all(r['rc']==20 and r.get('drat_verified') for r in rs)
