#!/usr/bin/env python3
"""Replay all 144 actual attached nwit=0 physical-unit transfers; no solver."""
import hashlib, importlib, json, os, sys, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ATTACH=Path(os.environ.get('K58_PB_ATTACHMENTS', HERE.parents[2]/'attachments/see-what-you-can-qcx4'))
sys.path.insert(0,str(ATTACH))
import pb58c, pb58w

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
start=time.monotonic()
receipts=json.loads((HERE/'case_transfers.json').read_text())
assert len(receipts)==144
lookup={}
for r in receipts:
    key=(r['rootkind'],r['centre_kind'],r['source_palette'],r['source_root_position'])
    lookup[key]=r
assert len(lookup)==144
def edge_lit(a,b,c):
    if a>b: a,b=b,a
    assert a!=b
    return 4*(a*(115-a)//2+(b-a-1))+c+1

physical={}
for a in range(58):
    for b in range(a+1,58):
        for c in range(4):
            physical[edge_lit(a,b,c)]=(a,b,c)
assert len(physical)==6612
pairs=0
units_compared=0
per_target={}
source_count={}
negative_control=False
for root in 'UT':
    for kind,pi,pos in pb58c.cases():
        rr=lookup[root,kind,pi,pos]
        target=(rr['centre_kind'],rr['target_palette'],rr['target_root_position'])
        tk=(root,*target)
        if tk not in per_target:
            tf=pb58c.build(root,target,0)
            assert (tf.top,len(tf.cl))==(158445,445646)
            per_target[tk]={c[0] for c in tf.cl if len(c)==1}
            assert len(per_target[tk])==295
            del tf
        sf=pb58c.build(root,(kind,pi,pos),0)
        assert (sf.top,len(sf.cl))==(158445,445646)
        units={c[0] for c in sf.cl if len(c)==1}
        assert len(units)==295
        rho=rr['physical_vertex_map']
        assert sorted(rho)==list(range(58)) and rho[:16]==list(range(16))
        mapped=set()
        for lit in units:
            assert abs(lit) in physical,(root,kind,pi,pos,lit)
            a,b,c=physical[abs(lit)]
            na,nb=sorted((rho[a],rho[b]))
            new=edge_lit(na,nb,c)
            mapped.add(new if lit>0 else -new)
        assert mapped==per_target[tk],(root,kind,pi,pos,target)
        bad=set(per_target[tk]); flipped=bad.pop(); bad.add(-flipped)
        assert flipped not in bad and -flipped in bad
        assert mapped!=bad
        negative_control=True
        pairs+=1; units_compared+=len(units)
        source_count[tk]=source_count.get(tk,0)+1
        del sf
counts=list(source_count.values())
assert len(counts)==24 and set(counts)=={6}
reduced=json.loads((HERE/'reduced_cases.json').read_text())
manifest={(r['rootkind'],r['centre_kind'],r['palette'],r['root_position']) for r in reduced}
assert manifest=={k for k in per_target if isinstance(k,tuple)}
assert sha(HERE/'reduced_cases.json')=='fa11c7361f0e955b5f9973a275643fd8af8303ea587446650fb97495ed771327'
result={'schema':'pb58-actual-attached-unit-transfer-replay/v1','status':'PASS_ALL_144_ACTUAL_BUILD_MAPS',
        'source_to_target_unit_maps':pairs,'unit_literals_compared':units_compared,
        'distinct_targets':len(counts),'sources_per_target':sorted(set(counts)),
        'unit_literals_per_case':295,'base_vars':158445,'base_clauses':445646,
        'negative_control_rejects':negative_control,'reduced_cases_sha256':sha(HERE/'reduced_cases.json'),
        'solver_calls':0,'seconds':time.monotonic()-start,
        'scope':'actual attached base-case physical unit transfer; counter/witness auxiliaries re-extend; no solver or UNSAT claim'}
(HERE/'actual-unit-transfers.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2,sort_keys=True))
