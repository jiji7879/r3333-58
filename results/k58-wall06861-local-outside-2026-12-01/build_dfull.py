#!/usr/bin/env python3
"""Append every guarded rainbow-sender D3 outside-union constraint."""
import hashlib, itertools, json
from pathlib import Path
from pysat.card import CardEnc, EncType

HERE=Path(__file__).resolve().parent
SOURCE=HERE/"work/06861-c18-dpair-dglobal.cnf"
OUT=HERE/"work/06861-c18-dfull.cnf"
EXPECTED="559ae7ea54b135778a30aa4e81e7641253f6155cf1dfc1172b5384131b9bf505"
M=json.loads((HERE/"work/dpair-manifest.json").read_text())
SENDERS=tuple(M["senders"]); U=tuple(M["outside_universe"])
EDGES=list(itertools.combinations(range(58),2)); EI={e:i for i,e in enumerate(EDGES)}
def lit(u,v,c=1): return 4*EI[tuple(sorted((u,v)))]+c+1
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def parse(p):
 lines=p.read_text().splitlines(); active=[s for s in lines if s and not s.startswith("c")]
 h=active[0].split(); assert h[:2]==["p","cnf"]
 nv,nc=int(h[2]),int(h[3]); cls=[tuple(map(int,s.split()[:-1])) for s in active[1:]]
 assert len(cls)==nc and all(s.split()[-1]=="0" for s in active[1:])
 assert all(a and abs(a)<=nv for c in cls for a in c)
 return lines,nv,cls

def main():
 assert sha(SOURCE)==EXPECTED
 raw,nv,source=parse(SOURCE); assert (nv,len(source))==(32217,210913)
 colours=(0,2,3); orientations=list(itertools.permutations(colours))
 added=[]; records=[]; nextvar=nv
 for senders in itertools.combinations(SENDERS,3):
  ts=[]; definition_start=len(added)
  for orientation in orientations:
   edges=[lit(17,s,d) for s,d in zip(senders,orientation)]
   nextvar+=1; t=nextvar; ts.append(t)
   added.extend([(-t,a) for a in edges])
   added.append(tuple([-a for a in edges]+[t]))
  nextvar+=1; r=nextvar
  added.append(tuple([-r]+ts)); added.extend([(-t,r) for t in ts])
  rainbow_clauses=len(added)-definition_start
  assert rainbow_clauses==31
  qs=[]
  for z in U:
   nextvar+=1; q=nextvar; qs.append(q)
   edges=[lit(s,z,1) for s in senders]
   added.append(tuple([-q]+edges)); added.extend([(-a,q) for a in edges])
  card=CardEnc.atleast(lits=qs,bound=9,top_id=nextvar,encoding=EncType.seqcounter)
  conditional=[tuple([-r]+list(c)) for c in card.clauses]
  nextvar=card.nv; added.extend(conditional)
  records.append({"senders":senders,"rainbow_variable":r,
    "product_variables":ts,"q_first":qs[0],"q_last":qs[-1],
    "rainbow_clauses":31,"or_clauses":108,"conditional_card_clauses":len(conditional),
    "max_variable":nextvar})
 assert len(added)==455*454
 h=next(i for i,s in enumerate(raw) if s.startswith("p "))
 raw[h]=f"p cnf {nextvar} {len(source)+len(added)}"
 raw.extend(" ".join(map(str,c))+" 0" for c in added)
 tmp=OUT.with_suffix(".tmp"); tmp.write_text("\n".join(raw)+"\n")
 outraw,onv,ocls=parse(tmp); assert onv==nextvar and ocls[:len(source)]==source
 assert ocls[len(source):]==[tuple(c) for c in added]; tmp.replace(OUT)
 manifest={
  "target":"parent+C18 + complete local pairwise/rainbow D outside-union family at centre 17",
  "source":"work/06861-c18-dpair-dglobal.cnf","source_sha256":EXPECTED,
  "source_variables":nv,"source_clauses":len(source),
  "triple_count":455,"orientations_per_triple":6,
  "added_clauses_per_triple":454,"added_clauses":len(added),
  "variables":nextvar,"clauses":len(ocls),"bytes":OUT.stat().st_size,"sha256":sha(OUT),
  "encoding":"t<->three edge literals; r<->OR six rainbow products; q<->OR three outside edge literals; every atleast9 counter clause guarded by -r",
  "parent_sha256":M["frozen_parent_sha256"],"c18_source_sha256":M["source_plain_sha256"],
  "triples":records,
  "scope":"exact semantic strengthening only until complete solver and DRAT verdicts"
 }
 (HERE/"work/dfull-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
 print(json.dumps({k:v for k,v in manifest.items() if k!="triples"},indent=2))
if __name__=="__main__":main()
