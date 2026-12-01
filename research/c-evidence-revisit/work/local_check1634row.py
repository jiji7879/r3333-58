import sys, json
from pathlib import Path
BUNDLE=Path('k58/k58-solver').resolve()
sys.path.insert(0,str(BUNDLE)); sys.path.insert(0,str(BUNDLE/'k58'))
sys.path.insert(0,'/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/results/k58-pin-node-closures-2026-11-30/code')
import cover_evidence as ce, k58m7 as K
rows=list(ce.records(Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/.scratch/k58/case-ledger.jsonl.gz')))
row=next(r for r in rows if r['id'].startswith('00457a253b04'))
print(json.dumps(dict(id=row['id'],family=row['family'],placement=row['placement'],charge=row['charge'],
      branch=row['branch'],status=row['status']),indent=1))
nv,clauses=K.parse_cnf(Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf'))
pos=K.colour1_pins(clauses)
print('pos',len(pos),'neg',sum(1 for c in clauses if len(c)==1 and c[0]<0))
others=[(i,j) for (i,j),c in pos.items() if 16 in (i,j) and c==1]
print('marked16 c1 nbrs',sorted(y for (i,j) in others for y in ((j,) if i==16 else (i,))))
f4=K.free_sets(pos,4); f5=K.free_sets(pos,5)
print('|F4|',len(f4),'|F5|',len(f5),'case_count',sum([len(f5)*32*32, len(f4)*31*32, len(f5)*31*32, len(f5)*32*31]))
print('case_list len', len(K.case_list(clauses)))
print('case 1634 is', K.case_list(clauses)[1634])
