import sys, hashlib, json
from pathlib import Path
from itertools import combinations
BUNDLE=Path('k58/k58-solver').resolve()
sys.path.insert(0,str(BUNDLE)); sys.path.insert(0,str(BUNDLE/'k58'))
import cover_evidence as ce
from dense import marked_threshold
from gluing import Family, host, units
from pysat.formula import CNF
OUT=Path('work/cnfs'); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0,'/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/results/k58-pin-node-closures-2026-11-30/code')
import k58m7 as K
rows=list(ce.records(Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/.scratch/k58/case-ledger.jsonl.gz')))
want=['d5de51db6dc25796','0807b43e137cc484']
res=[]
for w in want:
    row=next(r for r in rows if r['id'].startswith(w))
    fam=dict(row['family']); fam['profile']=tuple(fam['profile']); fam['root_kinds']=tuple(fam['root_kinds'])
    family=Family(**fam); fixed=units(family,row['placement'])
    _,base=host(58)
    d=dict(id=row['id'], family=dict(profile=list(fam['profile']),root_kinds=list(fam['root_kinds']),
        arm=fam['arm'], mark_position=fam['mark_position'], marked_size=fam['marked_size'],
        marked_kind=fam['marked_kind'], root_position=fam['root_position'], branch=row['branch'],
        placement=row['placement'], charge=row['charge'], status=row['status']), base=len(base), fixed=len(fixed))
    for tag,fr in (('fp',False),('fr',True)):
        extra=marked_threshold(family,fixed,row['charge'],True,True,fr)
        cl=base+fixed+extra
        path=OUT/f'{w}_{tag}.cnf'
        CNF(from_clauses=cl).to_file(str(path))
        d[tag]=dict(clauses=len(cl), extra=len(extra), maxvar=max(max((abs(l) for l in c),default=0) for c in cl),
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size)
    # pin structure of the fp formula
    _,clauses=K.parse_cnf(OUT/f'{w}_fp.cnf')
    pos=K.colour1_pins(clauses)
    d['pos_units']=len(pos); d['neg_units']=sum(1 for c in clauses if len(c)==1 and c[0]<0)
    n1=[y for (i,j),c in pos.items() for y in (j,) if i==16 and c==1]
    others=[ (i,j) for (i,j),c in pos.items() if 16 in (i,j) and c==1]
    d['marked16_colour1_neighbours']=sorted(y for (i,j) in others for y in ((j,) if i==16 else (i,)))
    for shape,ka,kc,kd in K.SHAPES:
        f4=K.free_sets(pos,4); f5=K.free_sets(pos,5)
        d.setdefault('free',{})[shape]=[len(f4),len(f5)]
    d['case_count_est']=3008*len(K.free_sets(pos,5))+992*len(K.free_sets(pos,4))
    res.append(d)
print(json.dumps(res, indent=1))
Path('work/two_rows.json').write_text(json.dumps(res, indent=1))
