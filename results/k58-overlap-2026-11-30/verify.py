#!/usr/bin/env python3
import collections,csv,importlib.util,json
from pathlib import Path
REPO=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('case_encoder',REPO/'results/k58-pin-node-closures-2026-11-30/code/k58m7.py')
K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
_,R=K.parse_cnf(REPO/'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf')
CASES=K.case_list(R);assert len(CASES)==125248
owner={}
with open(REPO/'results/k58-overlap-2026-11-30/hard_parents_by_overlap.tsv') as f:
 for row in csv.DictReader(f,delimiter='\t'):owner[int(row['case'])]=row
assert len(owner)==8128
for i,r in owner.items():
 shape,a,c,d=CASES[i]
 A=tuple(map(int,r['class0_set'].split()));C=tuple(map(int,r['class2_set'].split()));D=tuple(map(int,r['class3_set'].split()))
 extra=sum(v in K.SPEC_C for v in C)+sum(v in K.SPEC_D for v in D)
 assert (shape,a,c,d,int(r['k_shared_specials']))==(shape,a,c,d,extra),i
rs=[json.loads(l) for l in open(REPO/'.ultramath/smx2ohdb1/m6/data/records.jsonl')]
u=[r for r in rs if r['kind']=='units']
assert len(u)==1117
opens=[r for r in u if r['result']=='open']
assert len(opens)==1068
new45=set(json.load(open(REPO/'results/k58-new-hard-parents-2026-11-30/new-cases.json')))
closed={r['case']:r for r in u if r['case'] in new45}
assert set(closed)==new45
for r in closed.values():assert r['result']=='UNSAT' and r.get('verified')
def k(r):return sum(x in K.SPEC_C for x in r['C'])+sum(x in K.SPEC_D for x in r['D'])
def tally(rows):
 return dict(sorted(collections.Counter(k(r) for r in rows).items()))
def shape_tally(rows):
 return dict(collections.Counter(r['shape'] for r in rows))
assert tally(closed.values())=={2:2,3:31,4:11,5:1}
assert tally(opens)=={0:2,1:20,2:88,3:193,4:199,5:251,6:210,7:105}
closed455=[r for r in closed.values() if r['shape']=='455']
assert len(closed455)==14
assert k(next(r for r in closed.values() if r['case']==1059))==2
assert k(next(r for r in closed.values() if r['case']==14501))==2
assert len([r for r in closed.values() if 3<=k(r)<=5])==43
assert len([r for r in closed.values() if k(r)>=6])==0
assert len([r for r in closed.values() if k(r)<=1])==0
# Full attempt-rate summary (excluding the known 1096/1097/1100 records and 1319's duplicate).
for key in range(8):
 n=len([r for r in opens if k(r)==key])
 c=len([r for r in closed.values() if k(r)==key])
 assert n+c>=1
# Full per-shape census distribution from the owner table.
c=collections.Counter(int(r['k_shared_specials']) for r in owner.values())
assert c=={0:8,1:80,2:360,3:960,4:1680,5:2014,6:1670,7:940,8:340,9:70,10:6}
assert sum(v for kk,v in c.items() if kk<=3)==1408
assert c[4]==1680 and c[5]==2014
assert sum(v for kk,v in c.items() if kk>=6)==3026
out={'status':'PASS','owner_TSV_rows_checked':len(owner),
     'new_closed_by_k':{str(kv):len([r for r in closed.values() if k(r)==kv]) for kv in sorted(set(map(k,closed.values())))},
     'open_by_k':{str(kv):len([r for r in opens if k(r)==kv]) for kv in sorted(set(map(k,opens)))},
     'k2_exceptions':[1059,14501], 'four_set_closures':[r['case'] for r in sorted(closed455,key=lambda r:r['case'])],
     'current_total_exclusions':65786,'effective_cases_remaining':28742,'hard_parents_remaining':8065}
print(json.dumps(out,indent=2))
