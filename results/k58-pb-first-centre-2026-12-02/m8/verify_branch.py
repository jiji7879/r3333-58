#!/usr/bin/env python3
"""Freshly rebuild and parse the delivered second-level branch. No SAT solver."""
import hashlib,json,os,subprocess,sys,time
from pathlib import Path
import pair_split as split
HERE=Path(__file__).resolve().parent
WORK=Path(os.environ.get('K58_PB_WORK',HERE/'.replay-work'))/'m8'
WORK.mkdir(parents=True,exist_ok=True)
cnf=WORK/'fresh.rebuilt.cnf'; receipt=WORK/'fresh.rebuilt.json'
for p in (cnf,receipt):
    if p.exists(): p.unlink()
start=time.monotonic()
subprocess.run([sys.executable,str(HERE/'pair_split.py'),'--build','--nwit','6',
    '--parent','U,0,1','--child','U,0,1','--overlap','4,4,3',
    '--cnf',str(cnf),'--out',str(receipt),'--max-outer','11'],check=True,stdout=subprocess.DEVNULL)
old=json.loads((HERE/'fresh_branch.json').read_text()); new=json.loads(receipt.read_text())
assert {k:v for k,v in old.items() if k!='output'}=={k:v for k,v in new.items() if k!='output'}
assert old['solver_called'] is False and old['status']=='BUILT_NOT_SOLVED'
assert (old['base_vars'],old['base_clauses'])==(164277,3981416)
assert (old['final_vars'],old['final_clauses'])==(164288,3981451)
assert old['final_vars']-old['base_vars']==11 and old['added_clauses']==35
BASE=old['base_cnf_sha256']; FINAL=old['final_cnf_sha256']
assert BASE=='351688a01783eb698db25597f5220e344a684f995f3cf977fb28657408822229'
assert FINAL=='3b3cb19af76a42a3cb608a43f5d5f352dfe797fea71486fe43259a4fb1ea93a1'
h=hashlib.sha256(); hb=hashlib.sha256(); first=second=None; n=0
with cnf.open('rb') as src:
    header=src.readline(); assert header==b'p cnf 164288 3981451\n'; h.update(header)
    hb.update(b'p cnf 164277 3981416\n')
    for line in src:
        h.update(line)
        fields=line.split(); assert fields and fields[-1]==b'0'
        vals=[int(x) for x in fields]
        assert vals.count(0)==1 and vals[-1]==0 and all(1<=abs(x)<=164288 for x in vals[:-1])
        if n<old['base_clauses']: hb.update(line)
        if n==old['base_clauses']: first=vals
        if n==old['base_clauses']+1: second=vals
        n+=1
assert n==3981451 and h.hexdigest()==FINAL and hb.hexdigest()==BASE
assert first==[158446,0] and second==[158774,0]
assert cnf.stat().st_size==116110118
assert len(split.overlap_vectors((4,5,5),(4,5,5)))==170
assert len(split.overlap_vectors((4,5,5),(5,4,5)))==146
assert (4,4,4) not in split.overlap_vectors((5,5,4),(5,5,4))
assert (4,4,4) in split.overlap_vectors((5,5,4),(5,5,4),False,14)
normal=split.normalization_receipt(); assert (normal['old_parameter_keys'],normal['normal_form_keys'])==(180,12)
stats=split.stats()
assert stats['full_branches_per_parent_min_max']==[27720,27720]
assert stats['normalized_branches_per_parent_min_max']==[1848,1848]
assert stats['physical_branches_per_parent_min_max']==[462,462]
result={'schema':'pb58-second-level-branch-rebuild-replay/v1','status':'PASS_BUILT_NOT_SOLVED',
        'base_sha256':BASE,'final_sha256':FINAL,'base_vars':164277,'final_vars':164288,
        'base_clauses':3981416,'final_clauses':3981451,'added_vars':11,'added_clauses':35,
        'selector_unit':first[0],'host0_position_unit':second[0],
        'parsed_clauses':n,'cnf_bytes':cnf.stat().st_size,
        'equal_margin_overlap_vectors':170,'mixed_margin_overlap_vectors':146,
        'full_branches_per_parent':27720,'normalized_branches_per_parent':1848,
        'physical_branches_per_parent':462,'q444_is_only_negative_control':True,
        'solver_called':False,'wall_seconds':time.monotonic()-start}
(HERE/'second-level-replay.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2,sort_keys=True))
