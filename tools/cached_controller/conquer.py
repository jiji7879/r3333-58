"""Solve a live representative, applying physically replayed arm rules before limited CDCL search."""
import argparse
import gzip
import fcntl
import json
import math
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import pysolvers
from pysat.solvers import Cadical195
from common import canonical,put,sha,source
from campaign_solver import live_at,mapping,physical_receipt,rule,strengthened
from compile import append, binary
from cover_proofs import rup
from one_second import load_cnf
from parent_pass import proof_from_file
from problem import check_model,read_dimacs,require
from timed50 import timed_solve
from shared_backend import search as shared_search

DIRECT = {'OPEN', 'VERIFIED_SAT', 'VERIFIED_UNSAT'}


def cached(raw, meta, work):
    old = json.loads((work / 'receipt.json').read_bytes())
    digest = sha(raw)
    require(old['query'] == digest and old['base_sha'] == meta['base_sha']
            and old['color'] == meta['color'], 'receipt belongs to a different query or branch')
    status = old['status']
    require(status in DIRECT, 'unsupported direct receipt status')
    require(type(old['seconds']) in (int, float) and math.isfinite(old['seconds'])
            and old['seconds'] > 0, 'invalid cached search budget')
    require(old.get('backend', 'cadical') in ('cadical', 'shared'), 'unknown cached search backend')
    if status == 'VERIFIED_UNSAT':
        evidence = old['proof']
        proof = gzip.decompress((work / (digest + '.drat.gz')).read_bytes())
        require(evidence['query'] == digest and evidence['proof'] == sha(proof)
                and evidence['bytes'] == len(proof), 'proof identity mismatch')
        with TemporaryDirectory() as tmp:
            q, p = Path(tmp) / 'query', Path(tmp) / 'proof'
            q.write_bytes(raw)
            p.write_bytes(proof)
            require(rup(q, p), 'cached proof failed strict replay')
    elif status == 'VERIFIED_SAT':
        model = json.loads(gzip.decompress((work / 'model.json.gz').read_bytes()))
        require(sha(canonical(model)) == old['model'], 'model identity mismatch')
        n, clauses = read_dimacs(raw)
        check_model(clauses, meta['cube'], model, n)
    return old


def run(raw,meta,seconds,work,backend='cadical'):
    if backend=='auto':
        backend='shared' if seconds>=3 else 'cadical'
    require(backend in ('shared', 'cadical'), 'unknown search backend')
    memo=work/'receipt.json'
    if memo.exists():
        old = cached(raw, meta, work)
        if old['status'] in ('VERIFIED_SAT', 'VERIFIED_UNSAT'):
            return old
        if old['status'] == 'OPEN' and old['seconds'] >= seconds and old.get('backend','cadical') == backend:
            return old
    if backend=='shared':
        if seconds<1:raise ValueError('a shared search needs at least one second per call')
        digest=sha(raw)
        with TemporaryDirectory() as tmp:
            folder=Path(tmp);q=folder/'parent.cnf';q.write_bytes(raw)
            result,answer=shared_search(meta['row_id'],int(seconds),folder,q,digest)
            r=dict(query=digest,base_sha=meta['base_sha'],seconds=seconds,worker_seconds=int(seconds),
                   backend='shared',color=meta['color'],**result)
            require(r['status'] in DIRECT, 'unknown direct worker status')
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

def binary_cover(rooted, rid, n, rule_data):
    colors = sorted(map(int, rule_data['branches']))
    require(len(colors) == 2 and len(set(colors)) == 2 and set(colors) <= {0,1,2},
            'expected two distinct in-palette branches')
    lit = mapping(rid,n)[0]
    pivots = [lit(*rule_data['pivot'],c) for c in colors]
    require(pivots[0] != pivots[1], 'duplicate physical branch')
    raw = append(rooted,[[-v] for v in pivots])[1]
    proof = binary([])
    with TemporaryDirectory() as tmp:
        q, p = Path(tmp)/'uncovered.cnf', Path(tmp)/'empty.rup'
        q.write_bytes(raw)
        p.write_bytes(proof)
        require(rup(q,p,['-U']), 'two signed children do not cover the strengthened parent')
    return dict(colors=colors,literals=pivots,query=sha(raw),proof=sha(proof))


def check_coloring(model, vertices=58):
    """Decode all four-colour edge variables and check every physical triangle."""
    present = set(model)
    colors = {}
    for i,(u,v) in enumerate(combinations(range(vertices),2)):
        hits = [c for c in range(4) if 4*i+c+1 in present]
        require(len(hits)==1, 'physical edge lacks a unique colour')
        colors[u,v] = hits[0]
    require(all(colors[x,y]!=colors[x,z] or colors[x,y]!=colors[y,z]
                for x,y,z in combinations(range(vertices),3)), 'monochromatic physical triangle')


def conquer(index,seconds,out,policy,backend='auto',verify_only=False):
    if not math.isfinite(seconds) or seconds<=0:raise ValueError('positive search seconds required')
    rid,p=live_at(index);n=source(rid)[1]['size'];r=rule(n,p)
    identity=dict(index=index,row_id=rid,pair=list(p),n=n,space='live')
    ident=out/'identity.json'
    require(policy in ('parent','adaptive') and backend in ('auto','cadical','shared'),'unknown policy or backend')
    if verify_only or ident.exists():
        require(json.loads(ident.read_bytes())==identity,'output belongs to another parent')
    if not verify_only:put(ident,canonical(identity))
    cert=physical_receipt(n,p,rid)
    if verify_only:
        require(json.loads((out/'physical.json').read_bytes())==cert, 'physical proof binding mismatch')
    else:put(out/'physical.json',canonical(cert))
    def obtain(raw, meta, budget, work):
        result = cached(raw,meta,work) if verify_only else run(raw,meta,budget,work,backend)
        require(result['status'] in DIRECT,'invalid result from a direct call')
        return result
    rooted,meta=strengthened(rid,p)
    require(meta['base_sha']==cert['representative'] and meta.get('formula_sha',sha(rooted))==sha(rooted),
            'physical replay and search have different parents')
    sat_folder=out/'parent'
    allow=policy=='adaptive' and len(r['branches'])==2 and all(b['forbidden'] for b in r['branches'].values())
    if not verify_only and backend=='shared' and seconds<(4 if allow else 1):
        raise ValueError('select auto or allow at least one second per shared call')
    root=obtain(rooted,meta,seconds/2 if allow else seconds,out/'parent')
    final=dict(**identity,policy=policy,backend=backend,certified_input=cert['representative'],status=root['status'],root=root,children={})
    if allow and root['status']=='OPEN':
        cover = binary_cover(rooted,rid,n,r)
        for c in cover['colors']:
            query,mc=strengthened(rid,p,c)
            require(mc['base_sha']==meta['base_sha'] and mc['color']==c,'child belongs to another base or color')
            child=obtain(query,mc,seconds/4,out/f'color-{c}')
            final['children'][str(c)]=child
            if child['status']=='VERIFIED_SAT':
                sat_folder=out/f'color-{c}'
                final['status']='VERIFIED_SAT'
                break
        if set(final['children'])==set(map(str,cover['colors'])) and all(v['status']=='VERIFIED_UNSAT' for v in final['children'].values()):
            final['status']='VERIFIED_UNSAT_BY_COVER'
    if final['status']=='VERIFIED_SAT':
        model=json.loads(gzip.decompress((sat_folder/'model.json.gz').read_bytes()))
        nv,cs=read_dimacs(rooted)
        check_model(cs,meta['cube'],model,nv)
        check_coloring(model)
    if verify_only:
        stored = json.loads((out/'answer.json').read_bytes())
        stored.setdefault('backend', 'cadical')  # Original direct-only archive format.
        require(stored == final, 'aggregate differs from reconstructed evidence')
    else:
        put(out/'answer.json',canonical(final))
    return final

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--index',type=int,required=True)
    p.add_argument('--seconds',type=float,default=3);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--policy',choices=['parent','adaptive'],default='parent')
    p.add_argument('--backend',choices=['auto','shared','cadical'],default='auto')
    p.add_argument('--verify-only',action='store_true',help='regenerate the indexed queries and check the saved aggregate without searching')
    o=p.parse_args()
    if o.verify_only:
        saved=json.loads((o.out/'answer.json').read_bytes())
        o.policy=saved['policy'];o.backend=saved.get('backend','cadical')
        out=conquer(o.index,o.seconds,o.out,o.policy,o.backend,verify_only=True)
        print(json.dumps(dict(index=o.index,status=out['status'],verification='reconstructed')))
        raise SystemExit(0)
    o.out.mkdir(parents=True,exist_ok=True)
    with (o.out/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        out=conquer(o.index,o.seconds,o.out,o.policy,o.backend)
    print(json.dumps(dict(index=o.index,status=out['status'],children={c:b['status'] for c,b in out['children'].items()})))
