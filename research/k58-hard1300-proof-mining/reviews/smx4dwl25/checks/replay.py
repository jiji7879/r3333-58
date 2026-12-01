"""Fresh coordinator drat-trim invocations, preserving all queries/proofs."""
from pathlib import Path
import hashlib,json,os,subprocess,sys
ROOT=Path.cwd();OUT=ROOT/'.scratch/hard1300-mining-review/smx4dwl25'
DRAT=ROOT/'tools/color-resolved-wallcc/bin/drat-trim'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def parse(p):
 lines=[l for l in Path(p).read_text().splitlines() if l.strip()]
 phead=next(l for l in lines if l.startswith('p ')).split();nv,ncl=map(int,phead[2:4])
 clauses=[tuple(map(int,l.split()[:-1])) for l in lines if not l.startswith(('p ','c'))]
 assert len(clauses)==ncl,(p,len(clauses),ncl)
 assert all(l.split()[-1]=='0' for l in lines if not l.startswith(('p ','c')))
 return nv,clauses
queries=[]
def native(q,p,tag,expected=True,verify_hash=None):
 q,p=Path(q),Path(p)
 if verify_hash is not None: assert (sha(q),sha(p))==verify_hash,(tag,sha(q),sha(p),verify_hash)
 r=subprocess.run([str(DRAT),str(q),str(p)],text=True,capture_output=True)
 ok=r.returncode==0 and 's VERIFIED' in r.stdout
 warnings=[l for l in r.stdout.splitlines() if 'WARNING' in l.upper()]
 assert ok==expected,(tag,r.returncode,r.stdout[-1500:],r.stderr[-1500:])
 assert not warnings,(tag,warnings)
 log=OUT/(tag+'.log');log.write_text(r.stdout+r.stderr)
 queries.append(dict(tag=tag,query=q.name,proof=p.name,query_sha256=sha(q),proof_sha256=sha(p),query_bytes=q.stat().st_size,proof_bytes=p.stat().st_size,exit=r.returncode,verified=ok,warnings=warnings,rat=[l for l in r.stdout.splitlines() if 'RAT' in l],verdict_lines=[l for l in r.stdout.splitlines() if l.startswith(('s ','c ERROR','c WARNING'))]))
 print(tag,'VERIFIED' if ok else 'NOT VERIFIED','query',sha(q),'proof',sha(p),'warnings',len(warnings))
# m1 exact saved binary query/proof bytes.
for tag,qh,ph in [('C1_UTmpl_b2','0d334a7e2591f3b206458041c5bfd6d42e00e7c242d2d67bca6cb11f55d370f6','a58716dc6528da52cbdcec98550e35f74bd9ee3416bacaf90a05ee6bca95ee3f'),('C2_Ttmpl_b1','e319ba3064061b124096aee44f049b8125b932b1d66e5d3b35c0e9e760150635','5a52d241d0ed071b277cb829f8c1f4dabd6797e931b845bed9ffdff376e35138')]:
 w=ROOT/'.ultramath/smx4dwl25/m1/work';q=w/f'q_{tag}.cnf';p=w/f'p_{tag}.drat'
 native(q,p,'m1-'+tag,verify_hash=(qh,ph))
# m4 exact saved positive and negative queries/proof bytes.
w=ROOT/'.ultramath/smx4dwl25/m4/work'
assert sha(w/'rank1289-parent.cnf')=='669910a518534c1504ac42dfb8328acf1814156142615fda975847c822fb51d9'
nv,P=parse(w/'rank1289-parent.cnf');assert (nv,len(P))==(29942,211564)
for name,expect in [('cascade_rank1289',True),('ctl_altered_colour_1289',False),('ctl_dropped_literal_1289',False)]:
 native(w/f'q_{name}.cnf',w/f'p_{name}.drat','m4-'+name,expect)
# m3 regenerate the exact clause plus its false cube; all artifacts stay in coordinator scratch.
m3=ROOT/'.ultramath/smx4dwl25/m3/work';sys.path.insert(0,str(m3))
import phys
from cap1298 import build_prefix,NV
P98,units98,S98=build_prefix()
assert sha(m3/'rank1298-parent.cnf')=='7af7ba5d5a329fb232bc3b00cd56327728c6a9f71f0c4ff2196d1c68cd8e628d'
assert len(S98)==135367 and len(units98)==372
# Independently confirm the cap's underlying every-six-set condition from template units.
import itertools
U={c[0] for c in P98 if len(c)==1}
six=list(phys.GROUPS[1][:6]);
def dec6(vs,c=0):
 return [(a,b,c) for a,b in itertools.combinations(vs,2) if phys.var(a,b,c) in U]
assert len(dec6(six))>0
cap=tuple(-phys.var(31,v,0) for v in six)
assert cap==(-3225,-3385,-3541,-3693,-3841,-3985)
def make(tag,P,S,clause,nvQ=NV):
 trail,bad=phys.up_trail(S,nvQ,[-l for l in clause]);assert bad
 q=OUT/(tag+'.cnf');p=OUT/(tag+'.drat')
 with q.open('w') as f:
  f.write(f'p cnf {nvQ} {len(P)+len(clause)}\n')
  for c in P:f.write(' '.join(map(str,c))+' 0\n')
  for l in clause:f.write(f'{-l} 0\n')
 with p.open('w') as f:
  for l in trail:f.write(f'{l} 0\n')
  f.write('0\n')
 native(q,p,tag,True)
 return len(trail),p.stat().st_size,q.stat().st_size
assert make('m3-cap6-rank1298',P98,S98,cap)==(919,6841,4024764)
sp97,tm97=phys.structural_units(('T','T','T','-'))
P97=phys.read_cnf(str(ROOT/'.scratch/hard1300-proof-mining/rank1297-parent.cnf'))[1]
S97=[list(c) for c in phys.HOST]+[[l] for l in sp97+tm97]
assert make('m3-cap6-rank1297-transfer',P97,S97,cap,nvQ=29942)==(919,6841,4058510)
# m2 exact U-template window star-pair certificate, rebuilt from encoded trail.
m2=ROOT/'.ultramath/smx4dwl25/m2/work'
os.chdir(m2)
meta=[tuple(c) for c,_ in json.load(open('u20meta.json'))]
C=(-354,-368,347,351);pos=meta.index(C)+1
trail=[int(l.split()[0]) for l in open(f'outP1298u20.txt.trail.{pos}')]
assert trail[-1]==0;trail.pop()
PARENT=ROOT/'.scratch/new-proofs-v1/P1298-actual-parent.cnf'
assert sha(PARENT)=='7af7ba5d5a329fb232bc3b00cd56327728c6a9f71f0c4ff2196d1c68cd8e628d'
nv,P=parse(PARENT);assert (nv,len(P))==(29782,209056)
q=OUT/'m2-U-star-pair.cnf';p=OUT/'m2-U-star-pair.drat'
with q.open('w') as f:
 f.write(f'p cnf {nv} {len(P)+4}\n')
 f.write('\n'.join(' '.join(map(str,c))+' 0' for c in P)+'\n')
 for l in C:f.write(f'{-l} 0\n')
with p.open('w') as f:
 for l in trail:f.write(f'{l} 0\n')
 f.write('0\n')
cert_m2=json.load(open('cert_main.json'))
assert cert_m2['query_sha']=='5e045d287caab5227b4dc4f4db19e894fbf3148f88fe74ccb123c00b724e521e'
native(q,p,'m2-U-star-pair',True,(cert_m2['query_sha'],cert_m2['proof_sha']))
(ROOT/'.scratch/hard1300-mining-review/smx4dwl25/native.json').write_text(json.dumps(queries,indent=2)+'\n')
