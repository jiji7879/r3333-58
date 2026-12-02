#!/usr/bin/env python3
"""Producer receipt regressions, without creating fresh solver searches."""
import gzip, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/selfcontained/wallcc/frozen'))
import cover_evidence as ce
WORK = ROOT / '.scratch/revision-closeout'
RESULT = []
def report(name, ok, detail):
    print(('PASS' if ok else 'FAIL'), name, detail, flush=True)
    RESULT.append((name,ok,detail))

# Start with D's known empty-proof / nonexistent-CaDiCaL receipt bytes, copied here.
source = ROOT / 'research/hygiene-revisit/work/receipt-fixture'
base = WORK / 'receipt-fixture-copies'
if base.exists(): shutil.rmtree(base)
shutil.copytree(source, base)
(ledger, row) = (WORK / 'ledger', None)
with gzip.open(ROOT / '.scratch/k58/case-ledger.jsonl.gz','rt') as f:
    for line in f:
        if line.startswith('#'): continue
        r=json.loads(line)
        if r['id']=='944f4a5583e16a177498240d7799ec98a0f8b3c1785c5c712e205c4c1380af63':
            row=r;break
assert row is not None
folder = ce.case_dir(base,row['id'])

# An empty certificate and a hand-written log are inventory only without --checker.
(folder/'cadical.json').rename(folder/'cadical.disabled')
t = ce.inspect_case(base,row)
report('empty-proof inventory is not certificate',t['status']=='CERTIFIED_METADATA_ONLY',
       {'status':t['status'],'raw_proof_bytes':t['proof']['bytes']})
assert t['proof']['bytes']==0

# Restore and reject the famously nonexistent binary, then a real binary with zero hash.
shutil.copy(folder/'cadical.disabled',folder/'cadical.json')
evidence=json.loads((folder/'verified.json').read_text())
try:
    ce.inspect_case(base,row,checker=ROOT/'.scratch/satcheck/bin/drat-trim')
except ValueError as e:
    report('empty proof cannot become semantic certificate','DRAT replay failed' in str(e),
           'strict replay rejected it before secondary processing')
else:
    report('empty proof cannot become semantic certificate',False,'empty DRAT accepted')
try:
    ce.inspect_secondary(folder,evidence)
except FileNotFoundError:
    report('nonexistent CaDiCaL binary',True,'FileNotFoundError')
else:
    report('nonexistent CaDiCaL binary',False,'receipt accepted')
c=json.loads((folder/'cadical.json').read_text())
c['solver']['path']='/opt/lean/bin/cadical'
c['command'][0]='/opt/lean/bin/cadical'
(folder/'cadical.json').write_text(json.dumps(c))
try:
    ce.inspect_case(base,row)
except ValueError as e:
    report('binary identity mismatch', 'does not match receipt' in str(e),str(e).splitlines()[0])
else:
    report('binary identity mismatch',False,'zero hash accepted')

# The actual verify subcommand requires a checker before doing any case enumeration.
p=subprocess.run([sys.executable,str(ROOT/'tools/selfcontained/wallcc/frozen/cover_evidence.py'),
                  '--ledger',str(ROOT/'.scratch/k58/case-ledger.jsonl.gz'),'--root',str(ROOT/'x'),
                  'verify',str(ROOT/'x')],capture_output=True,text=True)
report('verify requires --checker',p.returncode==2 and '--checker' in p.stderr,
       {'exit':p.returncode,'stderr':p.stderr.strip()[-180:]})

# Generate a receipt from a retained, previously checkpoint-matching certificate,
# through the real replay path. This is not a new case claim or a solver sweep.
ids=(ROOT/'research/hygiene-revisit/checks/sources/m1/out/replay_ids_all82.txt').read_text().splitlines()
rid=ids[0]
with gzip.open(ROOT/'.scratch/k58/case-ledger.jsonl.gz','rt') as f:
    good_row=next(r for l in f if (r:=json.loads(l))['id']==rid)
oldroot=ROOT/'.scratch/k58/work/evidence'
old=json.loads((ce.case_dir(oldroot,rid)/'verified.json').read_text())
root=WORK/'valid-native-receipt'
if root.exists():shutil.rmtree(root)
folder=ce.case_dir(root,rid)
folder.mkdir(parents=True)
chunks=ce.formula_chunks(good_row,old['recipe'])
formula=folder/'formula.cnf';ce.write_formula(formula,chunks)
proof=folder/'proof.drat'
with gzip.open(ce.case_dir(oldroot,rid)/'certificate.drat.gz','rb') as src,proof.open('wb') as dst:
    shutil.copyfileobj(src,dst)
logs=ce.replay(str(ROOT/'.scratch/satcheck/bin/drat-trim'),formula,proof)
(folder/'check.log').write_text(logs)
ev=ce.certificate_metadata(good_row,folder,formula,proof,dict(old['recipe']),
                           hashlib.sha256((ROOT/'.scratch/satcheck/bin/drat-trim').read_bytes()).hexdigest(),
                           folder/'check.log')
(folder/'verified.json').write_text(json.dumps(ev,indent=1)+'\n')
native=ce.inspect_case(root,good_row,checker=ROOT/'.scratch/satcheck/bin/drat-trim')
report('genuine replay still certifies',native['status']=='CERTIFIED',native['status'])
meta=ce.inspect_case(root,good_row)
report('same genuine proof needs checker for semantic status',meta['status']=='CERTIFIED_METADATA_ONLY',
       {'metadata_status':meta['status'],'proof_sha':meta['proof']['sha256']})

# Controlled vacuity and corrupt-tag controls; never use -W.
fix=WORK/'small-checker-controls';fix.mkdir(exist_ok=True)
up=fix/'up.cnf';up.write_text('p cnf 1 2\n1 0\n-1 0\n')
empty=fix/'empty.drat';empty.write_bytes(b'')
def run_checker(rcnf,rproof,*flags):
 p=subprocess.run([str(ROOT/'.scratch/satcheck/bin/drat-trim'),str(rcnf),str(rproof),*flags],
                  capture_output=True,text=True,timeout=20)
 return p.returncode,p.stdout
rc,text=run_checker(up,empty)
(fix/'up-empty.log').write_text(text)
report('input vacuity is not nontrivial proof reading',rc==0 and 's VERIFIED' in text.splitlines()
       and empty.stat().st_size==0 and 'bytes from proof file' not in text,
       {'classification':'VACUOUS_INPUT','rc':rc,'provided_proof_bytes':0,
        'proof_reader_present':('bytes from proof file' in text)})
empty_formula=fix/'xor.cnf'
empty_formula.write_bytes((ROOT/'research/hygiene-revisit/work/dratfixture/xor.cnf').read_bytes())
bad=fix/'xor.corrupt.drat'
bad.write_bytes((ROOT/'research/hygiene-revisit/work/dratfixture/xor.corrupt.drat').read_bytes())
good=fix/'xor.valid.drat'
good.write_bytes((ROOT/'research/hygiene-revisit/work/dratfixture/xor.valid.drat').read_bytes())
r_strict,strict_text=run_checker(empty_formula,bad,'-i')
r_lenient,lenient_text=run_checker(empty_formula,bad,'-i','-w')
r_valid,_=run_checker(empty_formula,good,'-i')
report('corrupt tag rejected without -w',r_strict==1 and 's NOT VERIFIED' in strict_text.splitlines(),
       {'rc':r_strict})
report('valid concise binary DRAT control',r_valid==0,{'rc':r_valid})
report('unsafe flag remains only a rejected usage',r_lenient==0 and 's VERIFIED' in lenient_text.splitlines(),
       {'control_only':True,'rc':r_lenient})

out=ROOT/'research/revision-closeout/checks/receipt-regressions.json'
out.write_text(json.dumps(RESULT,indent=1)+'\n')
assert all(x[1] for x in RESULT), RESULT
print('ALL',len(RESULT),'producer and small-checker controls passed')
