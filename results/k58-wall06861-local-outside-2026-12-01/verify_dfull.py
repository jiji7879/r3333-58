#!/usr/bin/env python3
"""Independent audit of the complete guarded rainbow-D3 CNF extension."""
import hashlib,itertools,json,random
from pathlib import Path
from pysat.solvers import Solver
HERE=Path(__file__).resolve().parent
SOURCE=HERE/"work/06861-c18-dpair-dglobal.cnf"; TARGET=HERE/"work/06861-c18-dfull.cnf"
M=json.loads((HERE/"work/dfull-manifest.json").read_text())
SENDERS=tuple(x for x in range(18,33)); U=tuple(json.loads((HERE/"work/dpair-manifest.json").read_text())["outside_universe"])
EDGES=list(itertools.combinations(range(58),2)); EI={e:i for i,e in enumerate(EDGES)}
def lit(u,v,c=1):return 4*EI[tuple(sorted((u,v)))]+c+1
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def parse(p):
 lines=p.read_text().splitlines(); active=[s for s in lines if s and not s.startswith("c")]
 h=active[0].split();assert h[:2]==["p","cnf"]
 nv,nc=int(h[2]),int(h[3]);cls=[tuple(map(int,s.split()[:-1])) for s in active[1:]]
 assert len(cls)==nc and all(s.split()[-1]=="0" for s in active[1:])
 assert all(a and abs(a)<=nv for c in cls for a in c)
 return nv,cls

def main():
 assert sha(SOURCE)==M["source_sha256"] and sha(TARGET)==M["sha256"]
 snv,source=parse(SOURCE);tnv,target=parse(TARGET)
 assert (snv,len(source))==(M["source_variables"],M["source_clauses"])
 assert (tnv,len(target))==(M["variables"],M["clauses"]) and target[:len(source)]==source
 extra=target[len(source):];assert len(extra)==M["added_clauses"]
 pos=0;canonical=None;first_block=None;first_record=None;fresh=set()
 orientations=list(itertools.permutations((0,2,3)))
 for senders in itertools.combinations(SENDERS,3):
  start=pos;ts=[]
  for orientation in orientations:
   edges=[lit(17,s,d) for s,d in zip(senders,orientation)]
   block=extra[pos:pos+4];pos+=4
   # Recover t from the first product clause and require the equivalence exactly.
   t=-block[0][0];assert t>32217;ts.append(t);fresh.add(t)
   assert block==[(-t,a) for a in edges]+[tuple([-a for a in edges]+[t])]
  r=-extra[pos][0];pos+=1;fresh.add(r)
  assert r>32217 and extra[pos-1]==tuple([-r]+ts)
  assert extra[pos:pos+6]==[(-t,r) for t in ts];pos+=6
  qs=[]
  for z in U:
   edges=[lit(s,z,1) for s in senders]
   q=-extra[pos][0];pos+=1;fresh.add(q);qs.append(q)
   assert q>32217 and extra[pos-1]==tuple([-q]+edges)
   assert extra[pos:pos+3]==[(-a,q) for a in edges];pos+=3
  card=extra[pos:pos+315];pos+=315
  assert all(c[0]==-r for c in card)
  rawcard=[c[1:] for c in card]
  aux=sorted({abs(a) for c in rawcard for a in c}-set(qs));assert len(aux)==162
  assert all(a>32217 for a in aux);fresh.update(aux)
  numbering={v:i+1 for i,v in enumerate(qs)};numbering.update({v:28+i for i,v in enumerate(aux)})
  norm=[tuple(numbering[abs(a)]*(1 if a>0 else -1) for a in c) for c in rawcard]
  if canonical is None:
   canonical=norm;first_block=extra[start:pos]
   first_record={"senders":senders,"r":r,"qs":qs}
  else:assert norm==canonical
 assert pos==len(extra) and len(fresh)==455*196 and len(fresh)==tnv-snv
 # Use the complete first-triple block, including its colour/product/r definitions.
 fs=first_record["senders"];r=first_record["r"];qs=first_record["qs"]
 solver=Solver(bootstrap_with=first_block);rainbow_tests=0;pattern_tests=0
 def colour_assumptions(colours):
  return [lit(17,s,d) if d==chosen else -lit(17,s,d)
          for s,chosen in zip(fs,colours) for d in (0,2,3)]
 def q_assumptions(true_set):return [q if i in true_set else -q for i,q in enumerate(qs)]
 rng=random.Random(4559009)
 for colours in itertools.product((0,2,3),repeat=3):
  rainbow=len(set(colours))==3;ca=colour_assumptions(colours)
  assert solver.solve(assumptions=ca+q_assumptions(set(range(27)))+[r])==rainbow
  assert solver.solve(assumptions=ca+q_assumptions(set(range(27)))+[-r])==(not rainbow)
  pattern_tests+=2
  sizes=[0,8,9,27]
  samples=[set(range(k)) for k in sizes]
  samples += [set(rng.sample(range(27),k)) for k in (8,8,9,9)]
  for chosen in samples:
   verdict=solver.solve(assumptions=ca+q_assumptions(chosen))
   assert verdict==((not rainbow) or len(chosen)>=9),(colours,len(chosen),verdict)
   pattern_tests+=1
 # Complete low boundary for one active rainbow orientation.
 ca=colour_assumptions((0,2,3))
 for k in range(5):
  for chosen in itertools.combinations(range(27),k):
   assert not solver.solve(assumptions=ca+q_assumptions(set(chosen)))
   rainbow_tests+=1
 for k in list(range(9,28))+[9]*512:
  chosen=set(rng.sample(range(27),k))
  assert solver.solve(assumptions=ca+q_assumptions(chosen))
  rainbow_tests+=1
 solver.delete()
 receipt={"status":"PASS","target_sha256":M["sha256"],
  "source_prefix_clauses":len(source),"triples":455,"fresh_variables":len(fresh),
  "exact_product_rainbow_or_and_conditional_clauses":len(extra),
  "isomorphic_conditional_counters":455,"colour_pattern_semantic_checks":pattern_tests,
  "active_rainbow_boundary_checks":rainbow_tests,
  "scope":"encoding verification only; no target SAT/UNSAT verdict"}
 (HERE/"work/verify-dfull.json").write_text(json.dumps(receipt,indent=2)+"\n")
 print(json.dumps(receipt,indent=2))
if __name__=="__main__":main()
