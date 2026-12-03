#!/usr/bin/env python3
"""Check the prefix and decode every added clause into its K14 support gate."""
import argparse
import collections
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

BASE_SHA='0c89c4e6d65a95b4b872cf7c698539a04d05a2d88fdb3a2530a1bd27cb95d538'
KEY='38d/120:14b/111'


def data(path):
    raw=path.read_bytes()
    return gzip.decompress(raw) if raw.startswith(b'\x1f\x8b') else raw


def clauses(body):
    return [tuple(map(int,line.split()[:-1])) for line in body.splitlines()]


def phys(x,y,c):
    if x>y:x,y=y,x
    assert x<y and 0<=c<4
    return 4*(x*(115-x)//2+y-x-1)+1+c


def edge(var):
    idx,c=divmod(var-1,4)
    for x in range(58):
        nxt=(x+1)*(114-x)//2
        if idx<nxt:
            y=idx-x*(115-x)//2+x+1
            assert phys(x,y,c)==var
            return (x,y),c
    raise AssertionError(var)


def main(a):
    base=data(a.base);assert hashlib.sha256(base).hexdigest()==BASE_SHA
    h0,b0=base.split(b'\n',1);p,k,nv,nc=h0.split();assert (p,k)==(b'p',b'cnf')
    base_rows=clauses(b0);assert len(base_rows)==int(nc)
    full=data(a.extended)
    expected_header=f'p cnf {int(nv)} {len(base_rows)+59180}\n'.encode()
    assert full.startswith(expected_header+b0)
    extra=full[len(expected_header)+len(b0):]
    extra_rows=clauses(extra);assert len(extra_rows)==59180
    fixed={};forbidden=set()
    for row in base_rows:
        if len(row)!=1:continue
        lit=row[0];assert abs(lit)<=6612
        (x,y),c=edge(abs(lit))
        if lit>0:
            assert (x,y) not in fixed or fixed[x,y]==c
            fixed[x,y]=c
        else:forbidden.add((x,y,c))
    def colour(x,y):
        return fixed.get((min(x,y),max(x,y)))
    def banned(x,y,c):return (min(x,y),max(x,y),c) in forbidden
    A={x for x in range(58) if x!=1 and colour(1,x)==0}
    jdata=json.loads(a.jobs.read_bytes())
    stars={1:A,2:set(jdata[KEY]['B']),3:set(jdata[KEY]['C'])}
    assert len(A)==15 and len(stars[2])==len(stars[3])==15
    core=(A|stars[2]|stars[3])|set(range(1,16))
    outside=set(range(58))-core;assert len(outside)==22
    seen=collections.Counter()
    baseset=set(base_rows);newset=set()
    for row in extra_rows:
        assert all(x<0 for x in row) and len(row)==len(set(row))
        assert row not in baseset and row not in newset;newset.add(row)
        assert 2<=len(row)<=7
        gc=[]
        for lit in row[:2]:
            (x,y),c=edge(-lit)
            small=[x for x in (x,y) if x in (1,2,3)]
            large=[x for x in (x,y) if x in outside]
            assert len(small)==len(large)==1
            gc.append((small[0],large[0],c))
        assert len({x[0] for x in gc})==2
        assert gc[0][1:]==gc[1][1:]
        z,c=gc[0][1:]
        h,j=sorted(x[0] for x in gc)
        assert [(h,z,c),(j,z,c)]==[(x,y,c) for x,y,c in gc]
        gate=(h,j,z,c)
        L=sorted(stars[h]&stars[j]);assert h not in L and j not in L
        assert all(colour(h,q)==colour(j,q)==0 for q in L)
        assert all(colour(u,z) is None and not banned(u,z,c) for u in (h,j))
        free=[];k=4
        for q in L:
            old=colour(q,z)
            if old==c:k-=1
            elif old is None and not banned(q,z,c):free.append(q)
        # Decode contacts by physical variable, not by position alone.
        qs=[]
        for lit in row[2:]:
            (x,y),kcol=edge(-lit);assert kcol==c and z in (x,y)
            q=x if y==z else y;assert q in L
            qs.append(q)
        assert row[2:]==tuple(-phys(q,z,c) for q in qs)
        assert qs==sorted(qs)
        expected_width=k+1
        assert expected_width>=1 and expected_width==len(row)-2
        assert set(qs).issubset(set(free))
        seen[gate]+=1
    expected={}
    for h,j in itertools.combinations((1,2,3),2):
        L=sorted(stars[h]&stars[j])
        for z in sorted(outside):
            for c in (1,2,3):
                assert all(colour(u,z) is None and not banned(u,z,c) for u in (h,j))
                k=4;free=[]
                for q in L:
                    old=colour(q,z)
                    if old==c:k-=1
                    elif old is None and not banned(q,z,c):free.append(q)
                expected[h,j,z,c]=math.comb(len(free),k+1) if 0<=k+1<=len(free) else 0
    assert dict(seen)==expected
    report={
        'status':'PASS','base_sha256':BASE_SHA,
        'base_clauses':len(base_rows),'added_clauses':len(extra_rows),
        'added_clause_sha256':hashlib.sha256(extra).hexdigest(),
        'output_uncompressed_sha256':hashlib.sha256(full).hexdigest(),
        'output_file_sha256':hashlib.sha256(a.extended.read_bytes()).hexdigest(),
        'gates':len(seen),'prefix_byte_identical':True,
        'all_clauses_decode_to_complete_K14_gates':True,
        'scope':'Validated strengthening only; not an UNSAT proof or placement closure.'}
    generation=json.loads(a.generation.read_bytes())
    assert generation['output_uncompressed_sha256']==report['output_uncompressed_sha256']
    assert generation['output_sha256']==report['output_file_sha256']
    a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(report,indent=2,sort_keys=True))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('base','extended','jobs','generation','report'):
        p.add_argument('--'+name,type=Path,required=True)
    main(p.parse_args())
