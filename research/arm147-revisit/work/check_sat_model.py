import importlib.util,json
BASE='.ultramath/smx4ztpw5/m3'
# Robust standalone DIMACS assignment evaluation.
val={}
for line in open(BASE+'/wit/plain_T_14_7.model'):
    if line.startswith('v'):
        for tok in line.split()[1:]:
            try:i=int(tok)
            except ValueError:continue
            if i: val[abs(i)]=i>0
nv=nc=None;fals=[];count=0
for line in open(BASE+'/cnf/rebuild_T_14_7.cnf'):
    if line.startswith('p'):nv,nc=map(int,line.split()[2:]);continue
    if line.startswith('c') or not line.strip():continue
    cl=list(map(int,line.split()))[:-1];count+=1
    assert all(abs(x) in val for x in cl)
    if not any(val[abs(x)]==(x>0) for x in cl):fals.append((count,cl))
print('DIMACS header',nv,nc,'clauses read',count,'model variables',len(val),'falsified clauses',len(fals))
assert nv==8993 and nc==count==33597 and len(val)==nv and not fals
# The coordinator's independent definition-level audit, unchanged from the 12-witness audit.
spec=importlib.util.spec_from_file_location('witness_audit','research/arm147-revisit/work/audit_witnesses.py')
# Load only its definitions by exec of everything before the bottom driver.
src=open('research/arm147-revisit/work/audit_witnesses.py').read().split('allbad = {}')[0]
ns={};exec(src,ns)
bad=ns['check'](BASE+'/wit/MODEL_Tminus_14_k7.json')
print('independent definition audit failures',len(bad),bad[:10])
assert not bad
print('PASS: exact CNF model and definition-level (14,7)+XT witness')
