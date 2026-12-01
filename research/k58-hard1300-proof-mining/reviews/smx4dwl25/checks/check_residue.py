"""Independent residue decode and role-family generation using frozen templates."""
import json,csv,hashlib,importlib.util,itertools
from pathlib import Path
R=Path.cwd();OUT=R/'.scratch/hard1300-mining-review/smx4dwl25'
spec=importlib.util.spec_from_file_location('g',R/'.scratch/massive-clean-install/k58-solver/wallcc/frozen/gluing.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
LIT,HOST=g.host(58);EDGES=list(itertools.combinations(range(58),2))
def dec(l):
 i,c=divmod(abs(l)-1,4);u,v=EDGES[i];return u,v,c,1 if l>0 else -1
B=[tuple(range(1,16)),tuple(range(16,31)),tuple(range(31,46)),tuple(range(46,58))]
def block(v):return next((b for b,A in enumerate(B) if v in A),None)
def local(b,u,v):return u-B[b][0],v-B[b][0]
def match(C,x,b,M):
 D=[dec(l) for l in C]
 if len(D)!=4 or any(u!=x and v!=x for u,v,c,s in D):return False
 if any(block(v if u==x else u)!=b for u,v,c,s in D):return False
 neg=[(v if u==x else u,c) for u,v,c,s in D if s<0]
 pos=[v if u==x else u for u,v,c,s in D if s>0]
 if len(neg)!=2 or len(pos)!=2:return False
 (y1,c1),(y2,c2)=neg
 c3=next((c for u,v,c,s in D if s>0),None)
 if c1==c2 or y1==y2 or len(pos)!=len(set(pos)) or c3 is None or len({c for u,v,c,s in D if s>0})!=1 or c3 in (c1,c2):return False
 c4=next(c for c in range(4) if c not in (c1,c2,c3))
 def col(u,v):i,j=local(b,u,v);return M[i][j]
 return any((col(u,y1),col(u,y2),col(v,y1),col(v,y2),col(u,v))==(c1,c2,c1,c2,c4) for u,v in (pos,pos[::-1]))
stars=[]
for rank in (1297,1300):
 raw=json.load(open(R/f'.ultramath/smx4dwl25/m2/work/casc{rank}.json'))
 assert len(raw)==(267 if rank==1297 else 302)
 for C,D in raw:
  assert [tuple(d) for d in D]==[dec(l) for l in C]
  vertices={v for u,v,c,s in map(dec,C) for v in (u,v)}
  centres=[x for x in vertices if all(u==x or v==x for u,v,c,s in map(dec,C))]
  assert len(centres)<=1,(C,centres)
  stars.append((rank,C,centres[0] if centres else None))
assert len(stars)==569
valid=[];bad=[]
M={b:g.named_template(15,'T',b) for b in range(3)}
for rank,C,x in stars:
 hits=[b for b in range(3) if x is not None and match(C,x,b,M[b])]
 (valid if len(hits)==1 else bad).append(dict(rank=rank,C=C,block=hits))
assert len(valid)==567 and len(bad)==2,(len(valid),bad)
def family(kinds):
 out={};combos={}
 for b,A in enumerate(B):
  if kinds[b]=='-':continue
  M=g.named_template(len(A),kinds[b],b);count=0
  for y1,y2 in itertools.permutations(range(len(A)),2):
   for c1,c2 in itertools.permutations(range(4),2):
    for c3 in range(4):
     if len({c1,c2,c3})<3:continue
     c4=next(c for c in range(4) if c not in (c1,c2,c3))
     P=[y for y in range(len(A)) if y not in (y1,y2) and M[y][y1]==c1 and M[y][y2]==c2]
     if len(P)!=2:continue
     # This implies exactly one pair; no larger collision is generated here.
     if M[P[0]][P[1]]!=c4:continue
     count+=1
     for x in range(58):
      if x in A:continue
      C=(-LIT(x,A[y1],c1),-LIT(x,A[y2],c2),LIT(x,A[P[0]],c3),LIT(x,A[P[1]],c3))
      key=frozenset(C);out.setdefault(key,C)
  combos[b]=count
 return out,combos
fams={}
for kinds in [('T','T','T','-'),('T','T','U','-')]:
 F,com=family(kinds);assert com=={0:720,1:720,2:720},com
 fams[''.join(kinds)]={'combos_per_block':com,'role_occurrences':sum(com.values())*43,'distinct_clauses':len(F)}
 if kinds[2]=='T':TF=F
assert all(frozenset(row['C']) in TF for row in valid)
for C in bad:print('EXCEPTION',C)
# Verify the two fresh-certified clauses from their independently decoded roles.
tests=[]
for C,ib,kind in [((-345,-350,387,395),2,'U'),((-285,-292,318,334),1,'T')]:
 verts={v for u,v,c,s in map(dec,C) for v in (u,v)}
 centres=[x for x in verts if all(u==x or v==x for u,v,c,s in map(dec,C))]
 assert len(centres)==1
 M0=g.named_template(15,kind,ib)
 assert match(C,centres[0],ib,M0)
 tests.append({'clause':C,'block':ib,'kind':kind,'x':centres[0],'valid':True})
# Bind all three physical parents to hard1300.tsv.
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows={int(r['rank']):r for r in csv.DictReader((R/'results/hard-tail-2026-11-27/hard1300.tsv').open(),delimiter='\t')}
paths={1297:R/'.scratch/hard1300-proof-mining/rank1297-parent.cnf',1298:R/'.ultramath/smx4dwl25/m1/work/rank1298-parent.cnf',1289:R/'.ultramath/smx4dwl25/m4/work/rank1289-parent.cnf'}
parents={}
for rank,p in paths.items():
 assert rows[rank]['input_sha256']==sha(p)
 parents[rank]={'case':rows[rank]['id'],'kinds':rows[rank]['kinds'],'sha256':sha(p),'bytes':p.stat().st_size}
assert sha(R/'.scratch/new-proofs-v1/P1298-actual-parent.cnf')==rows[1298]['input_sha256']
# Saved queries must equal the bound parent followed by the target's false cube.
def parse(p):
 lines=p.read_text().splitlines();nv,ncl=int(lines[0].split()[2]),int(lines[0].split()[3]);cs=[tuple(map(int,l.split()[:-1])) for l in lines[1:] if l and l[0] not in 'cp'];assert len(cs)==ncl;return nv,cs
queries=[]
for member,filename,rank,C in [('m1','q_C1_UTmpl_b2.cnf',1298,(-345,-350,387,395)),('m1','q_C2_Ttmpl_b1.cnf',1298,(-285,-292,318,334)),('m4','q_cascade_rank1289.cnf',1289,(-5158,-5152,5123,5139)),('m4','q_ctl_altered_colour_1289.cnf',1289,(-5158,-5152,5123,5140)),('m4','q_ctl_dropped_literal_1289.cnf',1289,(-5158,-5152,5123))]:
 nv,cs=parse(R/f'.ultramath/smx4dwl25/{member}/work'/filename);nv0,pc=parse(paths[rank])
 base=cs[:-len(C)]
 expected=[(-l,) for l in C]
 assert nv==nv0 and base==pc and cs[-len(C):]==expected
 queries.append({'file':filename,'parent_rank':rank,'false_cube_units':len(C),'correct':True})
rec={'valid_star_lemma_instances':len(valid),'exceptions':bad,'families':fams,'role_tests':tests,'parents':parents,'queries':queries}
OUT.joinpath('structure.json').write_text(json.dumps(rec,indent=2)+'\n')
print(json.dumps(rec,indent=2))
