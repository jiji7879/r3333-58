"""Solve a live representative, applying physically replayed arm rules before limited CDCL search."""
import argparse
import gzip
import fcntl
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import pysolvers
from pysat.solvers import Cadical195
from common import canonical,put,sha,source
from campaign_solver import live_at,physical_receipt,rule,strengthened
from cover_proofs import rup
from one_second import load_cnf
from parent_pass import proof_from_file
from problem import check_model,read_dimacs
from timed50 import timed_solve
from shared_backend import search as shared_search

def run(raw,meta,seconds,work,backend='cadical'):
    if backend=='auto':
        backend='shared' if seconds>=3 else 'cadical'

    memo=work/'receipt.json'
    # Recheck retained terminal evidence before relying on it.
    if memo.exists():
        old=json.loads(memo.read_bytes())
        if old['query']!=sha(raw):raise ValueError('output belongs to a different formula')
        if old['status']=='VERIFIED_UNSAT':
            proof=gzip.decompress((work/(old['query']+'.drat.gz')).read_bytes())
            assert sha(proof)==old['proof']['proof']
            with TemporaryDirectory() as tmp:
                a,b=(Path(tmp)/n for n in ('query','proof'));a.write_bytes(raw);b.write_bytes(proof)
                assert rup(a,b)
            return old
        if old['status']=='VERIFIED_SAT':
            model=json.loads(gzip.decompress((work/'model.json.gz').read_bytes()))
            assert sha(canonical(model))==old['model']
            n,cs=read_dimacs(raw);check_model(cs,meta['cube'],model,n)
            return old
        if old['seconds']>=seconds and old.get('backend','cadical')==backend:return old
    if backend=='shared':
        if seconds<1:raise ValueError('a shared search needs at least one second per call')
        digest=sha(raw)
        with TemporaryDirectory() as tmp:
            folder=Path(tmp);q=folder/'parent.cnf';q.write_bytes(raw)
            result,answer=shared_search(meta['row_id'],int(seconds),folder,q,digest)
            r=dict(query=digest,base_sha=meta['base_sha'],seconds=seconds,worker_seconds=int(seconds),
                   backend='shared',color=meta['color'],**result)
            if r['status']=='VERIFIED_UNSAT':
                proof=proof_from_file(raw,(answer/'trim.drat').read_bytes(),work)
                if proof is None:raise ValueError('shared certificate failed native replay')
                r['proof']=proof
            elif r['status']=='VERIFIED_SAT':
                model=json.loads((answer/'model.json').read_bytes())
                n,cs=read_dimacs(raw);check_model(cs,meta['cube'],model,n)
                blob=canonical(model);put(work/'model.json.gz',blob);r['model']=sha(blob)
        put(memo,canonical(r))
        return r
    with Cadical195(with_proof=True) as sat:
        load_cnf(sat,raw);t=monotonic();answer=timed_solve(sat,seconds)
        r=dict(query=sha(raw),base_sha=meta['base_sha'],seconds=seconds,elapsed=monotonic()-t,
               status='OPEN',backend='cadical',conflicts=sat.accum_stats()['conflicts'],color=meta['color'])
        if answer is False:
            pysolvers.flushpr(sat.prfp);sat.prfile.seek(0)
            proof=proof_from_file(raw,sat.prfile.read(),work)
            if proof is None:raise RuntimeError('could not verify the terminal proof')
            r.update(status='VERIFIED_UNSAT',proof=proof)
        elif answer is True:
            n,cs=read_dimacs(raw);model=sat.get_model();check_model(cs,meta['cube'],model,n)
            put(work/'model.json.gz',canonical(model));r.update(status='VERIFIED_SAT',model=sha(canonical(model)))
    put(memo,canonical(r))
    return r

def conquer(index,seconds,out,policy,backend='auto'):
    if not math.isfinite(seconds) or seconds<=0:raise ValueError('positive search seconds required')
    rid,p=live_at(index);n=source(rid)[1]['size'];r=rule(n,p)
    identity=dict(index=index,row_id=rid,pair=list(p),n=n,space='live')
    ident=out/'identity.json'
    if ident.exists() and json.loads(ident.read_bytes())!=identity:raise ValueError('output belongs to another parent')
    put(ident,canonical(identity))
    cert=physical_receipt(n,p,rid);put(out/'physical.json',canonical(cert))
    rooted,meta=strengthened(rid,p)
    allow=policy=='adaptive' and len(r['branches'])==2 and all(b['forbidden'] for b in r['branches'].values())
    if backend=='shared' and seconds<(4 if allow else 1):
        raise ValueError('select auto or allow at least one second per shared call')
    root=run(rooted,meta,seconds/2 if allow else seconds,out/'parent',backend)
    final=dict(**identity,policy=policy,backend=backend,certified_input=cert['representative'],status=root['status'],root=root,children={})
    if allow and root['status']=='OPEN':
        for c in sorted(map(int,r['branches'])):
            query,mc=strengthened(rid,p,c)
            child=run(query,mc,seconds/4,out/f'color-{c}',backend)
            final['children'][str(c)]=child
            if child['status']=='VERIFIED_SAT':
                final['status']='VERIFIED_SAT'
                break
        if len(final['children'])==2 and all(v['status']=='VERIFIED_UNSAT' for v in final['children'].values()):
            final['status']='VERIFIED_UNSAT_BY_COVER'
    put(out/'answer.json',canonical(final))
    return final

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--index',type=int,required=True)
    p.add_argument('--seconds',type=float,default=3);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--policy',choices=['parent','adaptive'],default='parent')
    p.add_argument('--backend',choices=['auto','shared','cadical'],default='auto')
    o=p.parse_args()
    o.out.mkdir(parents=True,exist_ok=True)
    with (o.out/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        out=conquer(o.index,o.seconds,o.out,o.policy,o.backend)
    print(json.dumps(dict(index=o.index,status=out['status'],children={c:b['status'] for c,b in out['children'].items()})))
