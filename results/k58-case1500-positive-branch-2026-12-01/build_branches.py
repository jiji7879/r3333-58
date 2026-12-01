#!/usr/bin/env python3
"""Append the exact full-D2 condition to the two complementary 1500 branches."""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
SENDER=REPO / 'research/k58-row-00457a253b04/K58-row-update-2/sender_cases/sender_cases.py'
PLACEMENT=REPO / '.ultramath/smx2ohdb1/m6/data/placements/1500.json'
BASE=HERE/'out/case1500-base.cnf'
FULL=HERE/'out/case1500-D2-union-ge3.cnf'
EXPECTED_POS='d3a930594cde4d4bb0d37eac75a7fc8508b15f99867d07f1b19e412be903c03f'
EXPECTED_NEG='cc30268cf02f9098e1a5ee80688a681868df1ae932ed8a21334689e6edccc37e'


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def parse(p):
    lines=[s.strip() for s in p.read_text().splitlines() if s.strip()]
    tag,kind,nv,nc=lines[0].split(); assert (tag,kind)==('p','cnf')
    clauses=[]
    for line in lines[1:]:
        t=line.split(); assert t[-1]=='0'; clauses.append(tuple(map(int,t[:-1])))
    assert len(clauses)==int(nc)
    return int(nv),clauses

def main():
    assert sha(BASE)=='56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e'
    assert sha(FULL)=='737ca07694afbfa1967300e56029ac5959e12464dd8cd9ee24dae616c6e7aca3'
    spec=importlib.util.spec_from_file_location('sender_for_branch_check',SENDER)
    S=importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
    _,_,pins=S.load(REPO/'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf')
    case=list(S.cases(pins))[1500]
    data=json.loads(PLACEMENT.read_text())
    assert data['case']==1500 and tuple(data['A'])==case[1]
    assert tuple(data['C'])==case[2] and tuple(data['D'])==case[3]
    placement=data['placements'][0]
    z=(0,)+case[1]+case[2]+case[3]
    edges=list(itertools.combinations(z,2))
    assert len(placement)==120
    assert [(u,v) for u,v,c in placement]==edges
    colours={(u,v):c for u,v,c in placement}
    assert set(colours.values())<={0,2,3}
    for (u,v),c in colours.items():
        if (u,v) in pins: assert pins[u,v]==c,(u,v,c,pins[u,v])
    for a,b,c in itertools.combinations(z,3):
        tri=[colours[tuple(sorted(e))] for e in ((a,b),(a,c),(b,c))]
        assert len(set(tri))>1,(a,b,c,tri)
    lits=[S.var(u,v,c) for u,v,c in placement if (u,v) not in pins]
    assert len(lits)==50 and len(set(lits))==50
    bnv,base=parse(BASE); fnv,full=parse(FULL)
    assert bnv==17847 and fnv==19254
    assert full[:len(base)]==base
    dclauses=full[len(base):]
    assert len(dclauses)==2820
    # Preserve base clause order and the exact D auxiliary layer. The two
    # branch-base hashes must match the earlier, independently audited objects.
    posbase=base+[(u,) for u in lits]
    negbase=base+[tuple(-u for u in lits)]
    def write(path,nv,clauses):
        path.write_text(f'p cnf {nv} {len(clauses)}\n'+''.join(
            ' '.join(map(str,c))+' 0\n' for c in clauses))
        pnv,parsed=parse(path); assert pnv==nv and parsed==clauses
    pb=HERE/'out/case1500-pos-base.cnf'; nb=HERE/'out/case1500-neg-base.cnf'
    write(pb,bnv,posbase); write(nb,bnv,negbase)
    assert sha(pb)==EXPECTED_POS,(sha(pb),EXPECTED_POS)
    assert sha(nb)==EXPECTED_NEG,(sha(nb),EXPECTED_NEG)
    records={}
    for name,branchbase in [('pos',posbase),('neg',negbase)]:
        output=HERE/f'out/case1500-{name}-D2-union-ge3.cnf'
        write(output,fnv,branchbase+dclauses)
        records[name]={'base':str((pb if name=='pos' else nb).relative_to(HERE)),
                       'base_sha256':sha(pb if name=='pos' else nb),
                       'formula':str(output.relative_to(HERE)),
                       'formula_sha256':sha(output),'variables':fnv,
                       'clauses':len(branchbase)+len(dclauses),
                       'placement_extra_clauses':len(branchbase)-len(base),
                       'D_clauses':len(dclauses)}
    result={'status':'BUILD PASS; NO SOLVER VERDICT YET','case':1500,
            'placement_sha256':sha(PLACEMENT),'placement_index':0,
            'placement_edges_checked':120,'placement_triangles_checked':560,
            'placement_unpinned_literals':lits,
            'complementarity':'pos units are exactly the 50 literals whose negations form the sole neg clause',
            'records':records,
            'scope':'Both UNSAT DRATs close case 1500; one UNSAT only closes that branch; UNKNOWN closes nothing.'}
    (HERE/'branches-manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
