#!/usr/bin/env python3
"""Fixed-state incidence comparison, independent of chart valuations."""
import hashlib, importlib.util, json, time
from pathlib import Path
import root_shared as rs
import pb58w

spec=importlib.util.spec_from_file_location('m5_fixed_independent',Path('../m5/compact_support.py').resolve())
fixed=importlib.util.module_from_spec(spec); spec.loader.exec_module(fixed)
assert all(fixed.T15[k][i][j]==rs.T15[k][i][j]
           for k in 'UT' for i in range(15) for j in range(15))

def main():
    start=time.monotonic(); a=2; outside=[0]+list(range(16,58))
    cells=[list(range(1,16)),list(range(16,30)),list(range(30,44)),list(range(44,58))]
    root_colour={x:c for c,X in enumerate(cells) if c for x in X}
    shared_f=pb58w.F(58)
    sel,kind_u,y=rs.root_shared_witness(shared_f,a,outside,root_colour,return_metadata=True)[:3]
    ternary=set(); guarded={'U':set(),'T':set()}
    ykeys=set(y.values())
    for cl in shared_f.cl:
        if len(cl)==3 and -cl[0] in ykeys and -cl[1] in ykeys and cl[2]>0:
            ternary.add(tuple(cl))
        elif len(cl)==4 and -cl[0] in ykeys and -cl[1] in ykeys and abs(cl[2])==kind_u:
            # kindU=true activates -kindU; kindU=false activates +kindU.
            k='U' if cl[2]==-kind_u else 'T'
            guarded[k].add((cl[0],cl[1],cl[3]))
    assert len(ternary)==134442 and sum(map(len,guarded.values()))==7392
    rows=[]
    for k,R in rs.STATES:
        f=pb58w.F(58); meta=fixed.add_fixed_witness(f,a,cells,k,0,R)
        fy=meta['y']; inv_fy={lit:key for key,lit in fy.items()}; normalized=[]
        for cl in f.cl[-17472:]:
            assert len(cl)==3
            v,i=inv_fy[-cl[0]]
            w,j=inv_fy[-cl[1]]
            normalized.append((-y[v,i],-y[w,j],cl[2]))
        missing=[cl for cl in normalized if cl not in ternary and cl not in guarded[k]]
        assert not missing,(k,R,missing[:1])
        rows.append({'state':[k,R],'fixed_gluing':len(normalized),'missing':0})
        assert len(normalized)==17472
    out={'status':'PASS_ALL_12_FIXED_STATE_GLUING_SUBSETS',
         'independent_fixed_source_sha256':hashlib.sha256(Path('../m5/compact_support.py').read_bytes()).hexdigest(),
         'states':rows,'occurrences_covered':12*17472,
         'shared_gluing_distinct':141834,'ternary_unguarded':len(ternary),
         'kind_guarded':{k:len(v) for k,v in guarded.items()},
         'note':'Other-state extra clauses are admitted physically only through root support; see ROOT_SHARED_PROOF.md section 4. This is a subset check, not full subformula equivalence or a solve.',
         'elapsed_seconds':time.monotonic()-start,'solver_runs':0}
    with open('branch_union_receipt.json','w') as h: json.dump(out,h,sort_keys=True,indent=2)
    print(json.dumps(out,sort_keys=True,indent=2))
if __name__=='__main__':main()
