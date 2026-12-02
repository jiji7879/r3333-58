#!/usr/bin/env python3
"""Regenerate only missing ZIP-only CNFs from the independent m7 builder."""
import gc,hashlib,json,os
from pathlib import Path
import reconstruct_shared as rs
HERE=Path(__file__).resolve().parent
TARGETS=[(HERE.parent/'m2/U-U0-root0.shared.cnf',('U',0,0),'f8242345018ddc1786c90a1da13514055c6637d49593221be0288540631114db'),
         (HERE/'candidate-shared-U-U0-root1.cnf',('U',0,1),'fcb7331377ca32ae05c6c74818c3f75c12f9577655003476ac84d4eb443df373')]
restored=[]
for path,case,expected in TARGETS:
    if path.exists():
        assert hashlib.sha256(path.read_bytes()).hexdigest()==expected,path
        continue
    f,meta=rs.build('U',case)
    assert meta['final_cnf_sha256']==expected
    temporary=path.with_name(path.name+'.tmp')
    assert not temporary.exists(),temporary
    h=hashlib.sha256()
    with temporary.open('xb') as out:
        header=f'p cnf {f.top} {len(f.cl)}\n'.encode(); out.write(header); h.update(header)
        for clause in f.cl:
            line=(' '.join(map(str,clause))+' 0\n').encode(); out.write(line); h.update(line)
    assert h.hexdigest()==expected and temporary.stat().st_size==30354899
    os.replace(temporary,path)
    restored.append({'path':str(path.relative_to(HERE.parent)),'sha256':expected,'bytes':path.stat().st_size})
    del f,meta; gc.collect()
print(json.dumps({'status':'PASS_RESTORED_MISSING_ZIP_ONLY_CNFS','restored':restored,'solver_calls':0},indent=2))
(HERE.parent/'verification/cnf-restoration.json').write_text(json.dumps({'restored':restored,'solver_calls':0},indent=2,sort_keys=True)+'\n')
