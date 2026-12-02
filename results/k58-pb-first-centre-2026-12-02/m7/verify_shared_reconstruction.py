#!/usr/bin/env python3
"""Rebuild and byte-compare both delivered shared-role CNFs, without solving."""
import gc, hashlib, json, time
from pathlib import Path
import reconstruct_shared as rs
HERE=Path(__file__).resolve().parent

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def compare(f,path,expected):
    header=f'p cnf {f.top} {len(f.cl)}\n'.encode()
    h=hashlib.sha256(header)
    with path.open('rb') as src:
        assert src.readline()==header
        count=0
        CHANNEL=1<<20
        for clause in f.cl:
            line=(' '.join(map(str,clause))+' 0\n').encode()
            assert src.readline()==line,('clause identity',path,count)
            h.update(line); count+=1
        assert src.read()==b''
    assert count==1411244 and (f.top,len(f.cl))==(162303,1411244)
    actual=sha(path)
    assert actual==expected==h.hexdigest(),(actual,expected,h.hexdigest())
    assert path.stat().st_size==30354899
    return {'path':path.name,'bytes':path.stat().st_size,'variables':f.top,'clauses':count,'sha256':actual,'byte_compared_clauses':count}

start=time.monotonic(); out=[]
# Separate statements ensure the first large formula is released before the second build.
f,meta=rs.build('U',('U',0,0))
r=compare(f,HERE.parent/'m2/U-U0-root0.shared.cnf','f8242345018ddc1786c90a1da13514055c6637d49593221be0288540631114db')
r['base']=meta['base']; out.append(r)
del f,meta,r; gc.collect()
f,meta=rs.build('U',('U',0,1))
r=compare(f,HERE/'candidate-shared-U-U0-root1.cnf','fcb7331377ca32ae05c6c74818c3f75c12f9577655003476ac84d4eb443df373')
r['base']=meta['base']; out.append(r)
result={'schema':'pb58-dual-shared-reconstruction-replay/v1','status':'PASS_BYTE_IDENTITY_NOT_SOLVED',
        'targets':out,'solver_calls':0,'wall_seconds':time.monotonic()-start,
        'scope':'independent m7 builder regenerated both exact CNFs; no K58 solve or runtime claim'}
(HERE/'shared-reconstruction-replay.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2,sort_keys=True))
