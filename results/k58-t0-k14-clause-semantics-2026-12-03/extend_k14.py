#!/usr/bin/env python3
"""Extend full T0 with the Lean-proved K14 cap at every outside-core centre.

The base clauses are a literal prefix, byte-for-byte after the count-only DIMACS
header change.  No auxiliaries, colourings, relaxations or new combinatorial
assumptions are introduced.  The mathematical theorem proved in Lean is
K58.T0K14.common_support_le_four; nonred_link_card supplies the 14-link cardinal.
"""
import argparse
import gzip
import hashlib
import itertools
import json
from pathlib import Path

EXPECTED_BASE = '0c89c4e6d65a95b4b872cf7c698539a04d05a2d88fdb3a2530a1bd27cb95d538'
KEY = '38d/120:14b/111'


def read_bytes(path):
    data=path.read_bytes()
    return gzip.decompress(data) if data.startswith(b'\x1f\x8b') else data


def serialize(rows):
    return b''.join((' '.join(map(str,row))+' 0\n').encode() for row in rows)


def vertex_of_edge_index(i):
    x=0
    while (x+1)*(114-x)//2 <= i:
        x+=1
    return x,i-x*(115-x)//2+x+1


def phys(x,y,c):
    if x>y:x,y=y,x
    assert x<y and 0<=c<4
    return 4*(x*(115-x)//2+y-x-1)+1+c


def read_cnf(path):
    data=read_bytes(path)
    header,body=data.split(b'\n',1)
    _,kind,nv,nc=header.split()
    assert kind==b'cnf'
    rows=[list(map(int,line.split()[:-1])) for line in body.splitlines()]
    assert len(rows)==int(nc)
    return int(nv),rows,body


def main(args):
    nv,base,body=read_cnf(args.input)
    input_bytes=read_bytes(args.input)
    assert hashlib.sha256(input_bytes).hexdigest()==EXPECTED_BASE
    fixed={};forbidden=set()
    for row in base:
        if len(row)==1:
            lit=row[0];var=abs(lit)
            assert var<=4*1653,(row,'nonphysical degree unit')
            idx,c=divmod(var-1,4)
            x,y=vertex_of_edge_index(idx)
            if lit>0:
                assert (x,y) not in fixed or fixed[x,y]==c
                fixed[x,y]=c
            else:forbidden.add((x,y,c))
    assert sum(len(row)==1 for row in base)==633

    def colour(x,y):
        if x>y:x,y=y,x
        return fixed.get((x,y))

    def banned(x,y,c):
        if x>y:x,y=y,x
        return (x,y,c) in forbidden

    data=json.loads(args.jobs.read_bytes())[KEY]
    A={x for x in range(58) if x!=1 and colour(1,x)==0}
    B=set(data['B']);C=set(data['C'])
    stars={1:A,2:B,3:C}
    assert len(A)==15 and all(len(S)==15 for S in stars.values())
    assert len(A&B)==12 and len(C-(A|B)) in (3,4)
    core=sorted((A|B|C)|set(range(1,16)))
    outside=[z for z in range(58) if z not in core]
    base_rows={tuple(row) for row in base};new=[];new_records=[];new_set=set()
    skipped=0;unconditional=0
    for h,j in itertools.combinations((1,2,3),2):
        L=sorted(stars[h]&stars[j])
        # These are the non-self and distinct-centre hypotheses of the Lean theorem.
        assert h not in L and j not in L
        assert all(colour(h,q)==colour(j,q)==0 for q in L)
        for z in outside:
            assert z!=h and z!=j
            for c in (1,2,3):
                centre=[];guard_false=False
                for u in (h,j):
                    old=colour(u,z)
                    if (old is not None and old!=c) or banned(u,z,c):guard_false=True
                    elif old is None:centre.append(-phys(u,z,c))
                if guard_false:
                    skipped+=1
                    continue
                k=4;free=[]
                for q in L:
                    old=colour(q,z)
                    if old==c:k-=1
                    elif old is None and not banned(q,z,c):free.append(phys(q,z,c))
                if not centre:unconditional+=1
                records=[]
                if k<0:
                    records.append(centre)
                else:
                    width=k+1
                    for Q in itertools.combinations(free,width):
                        records.append(centre+[-q for q in Q])
                for row in records:
                    keyrow=tuple(row)
                    assert keyrow not in new_set
                    new_set.add(keyrow);new_records.append(keyrow)
                    if keyrow not in base_rows:new.append(row)
    output=(f'p cnf {nv} {len(base)+len(new)}\n'.encode()+body+serialize(new))
    assert len(read_cnf_from_bytes(output)[1])==len(base)+len(new)
    out=args.out
    out.parent.mkdir(parents=True,exist_ok=True)
    if out.suffix=='.gz':
        raw=gzip.compress(output,compresslevel=5,mtime=0)
    else:raw=output
    tmp=out.with_name(out.name+'.tmp')
    tmp.write_bytes(raw);tmp.replace(out)
    base_clause_count=len(base)
    report={
        'key':KEY,'base_sha256':EXPECTED_BASE,'input_gzip_sha256':hashlib.sha256(args.input.read_bytes()).hexdigest(),
        'base_variables':nv,'base_clauses':base_clause_count,
        'outside_core_centres':outside,'outside_core_count':len(outside),
        'common_support_sizes':{f'{h},{j}':len(stars[h]&stars[j]) for h,j in itertools.combinations((1,2,3),2)},
        'guard_false_gates_skipped':skipped,'unconditional_gates':unconditional,
        'semantic_clauses':len(new_records),'new_clause_additions':len(new),
        'new_already_in_base':len(new_records)-len(new),'output_variables':nv,
        'output_clauses':len(base)+len(new),'output_uncompressed_sha256':hashlib.sha256(output).hexdigest(),
        'output_sha256':hashlib.sha256(raw).hexdigest(),
        'scope':'A strengthening of the full four-colour placement, not a proof and not a ledger exclusion.'
    }
    rebuilt=read_cnf(out)
    assert len(rebuilt[1])==report['output_clauses']
    assert rebuilt[2].startswith(body)
    assert rebuilt[2][len(body):]==serialize(new)
    args.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(report,indent=2,sort_keys=True))


def read_cnf_from_bytes(data):
    header,body=data.split(b'\n',1)
    _,kind,nv,nc=header.split()
    rows=[list(map(int,line.split()[:-1])) for line in body.splitlines()]
    assert len(rows)==int(nc)
    return int(nv),rows,body


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True)
    p.add_argument('--jobs',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True)
    main(p.parse_args())
