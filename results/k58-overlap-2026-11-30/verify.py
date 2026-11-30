#!/usr/bin/env python3
import collections,csv,hashlib,importlib.util,json,math
from pathlib import Path
from scipy.stats import fisher_exact
REPO=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('case_encoder',REPO/'results/k58-pin-node-closures-2026-11-30/code/k58m7.py')
K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
ROWPATH=REPO/'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf'
NV,R=K.parse_cnf(ROWPATH)
CASES=K.case_list(R);assert len(CASES)==125248
raw=ROWPATH.read_text().splitlines();head=next(i for i,l in enumerate(raw) if l.startswith('p '))
base_body='\n'.join(l.strip() for l in raw[head+1:] if l.strip())+'\n'
assert base_body.count('\n')==len(R)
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

# Cross-check all 63 direct closures, including the earlier 18 rather than only new45.
def case_k(i):
 shape,a,cc,dd=CASES[i]
 return sum(v in K.SPEC_C for v in cc)+sum(v in K.SPEC_D for v in dd)
prev18=set(json.load(open(REPO/'results/k58-pin-node-closures-2026-11-30/direct18.json')))
assert len(prev18)==18 and not prev18&new45
closed63=prev18|new45
closed63_by_k=dict(sorted(collections.Counter(case_k(i) for i in closed63).items()))
assert closed63_by_k=={2:6,3:39,4:17,5:1}
k2_ids=sorted(i for i in closed63 if case_k(i)==2)
assert k2_ids==[1059,1089,1090,1092,1093,14501]

# Distinct-attempt and distinct-UNSAT maps for block and cell statistics.
attempted={}
unsat={}
for r in u:
 attempted.setdefault(r['case'],r)
 if r['result']=='UNSAT':unsat.setdefault(r['case'],r)
def block_stat(shape,aset,kk):
 ids={i for i,r in attempted.items() if r['shape']==shape and set(r['A'])==aset and k(r)==kk}
 return len(ids&set(unsat)),len(ids)
def cell_stat(shape,jc,jd):
 ids={i for i,r in attempted.items() if r['shape']==shape and k(r)==3 and
      sum(v in K.SPEC_C for v in r['C'])==jc and sum(v in K.SPEC_D for v in r['D'])==jd}
 return len(ids&set(unsat)),len(ids)
b555=block_stat('555',{1,3,6,7,12},3)
b455=block_stat('455',{1,3,6,7},3)
assert b555==(21,120) and b455==(13,107)
shape_fisher=fisher_exact([[b555[0],b555[1]-b555[0]],[b455[0],b455[1]-b455[0]]]).pvalue
assert math.isclose(shape_fisher,0.271243583418,rel_tol=0,abs_tol=1e-12)
cells555={(jc,jd):cell_stat('555',jc,jd) for jc,jd in ((0,3),(1,2),(2,1),(3,0))}
cells455={(jc,jd):cell_stat('455',jc,jd) for jc,jd in ((0,3),(1,2),(2,1),(3,0))}
assert cells555=={(0,3):(0,10),(1,2):(10,50),(2,1):(11,50),(3,0):(0,10)}
assert cells455=={(0,3):(2,10),(1,2):(6,50),(2,1):(5,47),(3,0):(0,0)}
assert sum(v[0] for v in cells555.values())==b555[0]

# Descriptive Fisher comparisons; these are not corrected significance claims.
def compare_k(x,y):
 ax=len([i for i in attempted if k(attempted[i])==x]);ay=len([i for i in attempted if k(attempted[i])==y])
 cx=len([i for i in unsat if k(unsat[i])==x]);cy=len([i for i in unsat if k(unsat[i])==y])
 return fisher_exact([[cx,ax-cx],[cy,ay-cy]]).pvalue
fishers={'k2_vs_k3':compare_k(2,3),'k2_vs_k4':compare_k(2,4),
         'k3_vs_k4':compare_k(3,4),'k4_vs_k5':compare_k(4,5),'k5_vs_k6':compare_k(5,6)}
expected={'k2_vs_k3':0.000639486079390,'k2_vs_k4':0.357002495085,
          'k3_vs_k4':0.000832940395514,'k4_vs_k5':0.00167041401197,'k5_vs_k6':1.0}
assert all(math.isclose(fishers[key],expected[key],rel_tol=0,abs_tol=1e-12) for key in expected)
# k=5 against every attempted k>=6 stratum, rather than k=6 alone.
a5=len([i for i in attempted if k(attempted[i])==5]);c5=len([i for i in unsat if k(unsat[i])==5])
a6=len([i for i in attempted if k(attempted[i])>=6]);c6=len([i for i in unsat if k(unsat[i])>=6])
fishers['k5_vs_all_k_ge_6']=fisher_exact([[c5,a5-c5],[c6,a6-c6]]).pvalue
assert (a5,c5,a6,c6)==(252,1,315,0)
assert math.isclose(fishers['k5_vs_all_k_ge_6'],0.444444444444,rel_tol=0,abs_tol=1e-12)

# Rebuild the accepted old union to identify timeout records on already certified formulas.
old=set()
for path in ('rup58754.json','ac40425.json','direct18.json','bare-core-222.json','new-cases.json'):
 old.update(json.load(open(REPO/'results/k58-pin-node-closures-2026-11-30'/path)))
old.update({13319,63495})
assert len(old)==65741 and not old&new45
open_ids={r['case'] for r in opens}
already_open=sorted(open_ids&old)
assert already_open==[1089,1090,1092,1093,1094,1095,1099,1102,1103,1104,1105,1106,1107,1108,1109]
# Rebuild all earlier formulas byte-for-byte, then compare the 15 repeated timeout formulas.
previous=[json.loads(l) for l in open(REPO/'.ultramath/smx2h1nhy/m6/data/rowcensus/records.jsonl')]
assert {r['index'] for r in previous}==prev18
open_by_case={r['case']:r for r in opens}
old_hash_matches=[];repeat_hash_matches=[]
for previous_r in previous:
 i=previous_r['index'];units=list(K.case_pins(CASES[i]));assert len(units)==47
 text=(f'p cnf {NV} {len(R)+len(units)}\n'+base_body+''.join(f'{lit} 0\n' for lit in units))
 digest=hashlib.sha256(text.encode()).hexdigest()
 if digest==previous_r['formula_sha256']:old_hash_matches.append(i)
 if i in open_by_case and digest==open_by_case[i]['cnf_sha256']:repeat_hash_matches.append(i)
assert len(old_hash_matches)==18 and sorted(repeat_hash_matches)==already_open
never_attempted=set(owner)-set(attempted)
assert len(open_ids-old)==1053 and len(never_attempted)==7012
assert len(open_ids-old)+len(never_attempted)==8065

# The pinning and cap limitations are explicit, not inferred from timeouts.
pinned=[r for r in rs if r['kind'] in ('pos','neg')]
assert len(pinned)==10 and not any(k(r)==2 for r in pinned)
assert not any(k(r)>=8 for r in rs)
assert closed[1059]['cap_s']==30 and math.isclose(closed[1059]['wall_s'],23.07)
assert closed[14501]['cap_s']==30 and math.isclose(closed[14501]['wall_s'],28.93)

out={'status':'PASS','owner_TSV_rows_checked':len(owner),
     'new_closed_by_k':{str(kv):len([r for r in closed.values() if k(r)==kv]) for kv in sorted(set(map(k,closed.values())))},
     'open_by_k':{str(kv):len([r for r in opens if k(r)==kv]) for kv in sorted(set(map(k,opens)))},
     'k2_exceptions':[1059,14501], 'four_set_closures':[r['case'] for r in sorted(closed455,key=lambda r:r['case'])],
     'all_63_direct_closed_by_k':closed63_by_k,'all_63_k2_ids':k2_ids,
     'k3_shape_555_cells':{f'{jc},{jd}':list(v) for (jc,jd),v in cells555.items()},
     'k3_shape_455_cells':{f'{jc},{jd}':list(v) for (jc,jd),v in cells455.items()},
     'k3_shape_comparison':{'555_closed_attempted':list(b555),'455_closed_attempted':list(b455),
                            'fisher_two_sided_p':shape_fisher},
     'descriptive_fisher_p':fishers,
     'timeout_records_already_certified':already_open,
     'earlier_formula_hashes_rebuilt':len(old_hash_matches),
     'repeated_timeout_formula_hash_matches':len(repeat_hash_matches),
     'timeouts_on_not_already_certified_cases':len(open_ids-old),
     'hard_parents_never_attempted':len(never_attempted),
     'k2_pinned_records':0,'k_ge_8_attempt_records':0,
     'current_total_exclusions':len(old|new45),'effective_cases_remaining':94528-len(old|new45),
     'hard_parents_remaining':len(open_ids-old)+len(never_attempted)}
print(json.dumps(out,indent=2))
