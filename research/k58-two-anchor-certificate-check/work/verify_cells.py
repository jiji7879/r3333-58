#!/usr/bin/env python3
"""Compare ideal cell semantics with both the full and reduced physical formulas."""
import gzip, hashlib, itertools, json
from pathlib import Path
from pysat.solvers import Solver


def red(a,b):
    a,b=sorted((a,b));return 1+4*(a*(115-a)//2+b-a-1)


def load(path):
    raw=Path(path).read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    h,b=raw.split(b'\n',1)
    rows=[tuple(map(int,l.split()[:-1])) for l in b.splitlines()]
    return raw,rows


def ideal(start,own):
    allowed=[c for c in range(4) if c!=own]
    for x,y in itertools.combinations(range(start,start+14),2):
        p=[red(x,y)+c for c in allowed]
        yield ('alo',(x,y),tuple(p))
        for u,v in itertools.combinations(p,2):yield ('amo',(x,y),(-u,-v))
    for t in itertools.combinations(range(start,start+14),3):
        for c in allowed:
            yield ('tri',(t,c),tuple(-red(x,y)-c for x,y in itertools.combinations(t,2)))


def main():
    full,fr=load('.scratch/k58-131-2026-12-03/bundle/first-full.cnf')
    assert hashlib.sha256(full).hexdigest()=='0c89c4e6d65a95b4b872cf7c698539a04d05a2d88fdb3a2530a1bd27cb95d538'
    reduced,rr=load('.scratch/k58-global-red-2026-12-03/bundle/14b_111_global_continuation.cnf.gz')
    assert hashlib.sha256(reduced).hexdigest()=='84c7d6cd824d486fc68486b5cd70e86368ba1089ef1ebd9d8e6518ace7325481'
    fs=set(fr)
    out={'full_missing_verbatim':[], 'reduced':{}, 'full':{'clauses_checked':0,'counterexamples':[]}}
    for start,own in ((16,1),(30,2),(44,3)):
        ideals=list(ideal(start,own))
        for kind,key,c in ideals:
            if c not in fs:out['full_missing_verbatim'].append({'kind':kind,'key':key,'clause':c})
        for name,base in [('reduced',rr),('full',fr)]:
            cv={red(x,y)+c for x,y in itertools.combinations(range(start,start+14),2) for c in range(4)}
            local=[c for c in base if all(abs(x) in cv for x in c)]
            bad=out[name].setdefault('counterexamples',[])
            out[name]['clauses_checked']=out[name].get('clauses_checked',0)+len(ideals)
            with Solver(name='cadical153',bootstrap_with=local) as s:
                for kind,key,cc in ideals:
                    if s.solve(assumptions=[-x for x in cc]):
                        bad.append({'cell':start,'kind':kind,'key':key,'clause':cc})
            out[name][str(start)]={'local_clauses':len(local),'ideal_clauses':len(ideals),'failures':len(bad)}
            assert not bad,(name,start,bad[:3])
            print(name,start,len(ideals),'implications: all UNSAT on negation',flush=True)
    assert len(out['full_missing_verbatim'])==47,len(out['full_missing_verbatim'])
    out['status']='PASS'
    out['scope']='Exact logical implication, not verbatim presence; full pinned forms can be shorter than ideal clauses.'
    p=Path('research/k58-two-anchor-certificate-check/checks/cell-ideal-verification.json')
    p.write_text(json.dumps(out,indent=2)+'\n')
    print('PASS',len(out['full_missing_verbatim']),'full ideal clauses are shorter pinned forms, but all implications hold')

if __name__=='__main__':main()
