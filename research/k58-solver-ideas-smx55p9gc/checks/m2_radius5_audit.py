"""Coordinator audit of every radius-five CNF, unit assignment, and retained core."""
from pathlib import Path
import importlib.util,itertools,json,hashlib,subprocess,time
M=Path('.ultramath/smx55p9gc/m2');W=Path('.scratch/review-smx55p9gc/m2/radius5');OUT=W/'logs';OUT.mkdir(exist_ok=True)
def mod(name,path):
 spec=importlib.util.spec_from_file_location(name,path);x=importlib.util.module_from_spec(spec);spec.loader.exec_module(x);return x
r=mod('radius_repair2',M/'repair2.py');r.OUT=W
enc=r.load_encoder()
print('Calibrating fresh T7 and T8 encoders...',flush=True)
for size,expected in ((7,r.BASE7_SHA),(8,r.BASE8_SHA)):
 C0,N0,pool0=r.build_base(enc,size,W/f'base_T_{size}_B.cnf')
 got=r.sha(W/f'base_T_{size}_B.cnf')
 assert got==expected,(size,got,expected)
print('Fresh T7/T8 bases match accepted hashes',flush=True)
C,N,pool=r.build_base(enc,8,W/'base_T_14_8.cnf')
assert N==22 and C.nv==9770 and len(C.clauses)==36860
raw=(W/'base_T_14_8.cnf').read_bytes();header,body=raw.split(b'\n',1)
assert header==b'p cnf 9770 36860' and r.sha(W/'base_T_14_8.cnf')==r.BASE8_SHA
source=json.loads((M/'out5/repair5-summary.json').read_text())
rows=source['results'];witness=json.loads((r.MODEL_PATH).read_text())
sets=list(itertools.combinations(range(14),5))
assert len(rows)==len(sets)==2002 and source['stop']=='all cubes UNSAT and VERIFIED'
receipts=[];nbytes=0;warnings=0
started=time.monotonic()
for k,S in enumerate(sets):
 row=rows[k];tag='swapB'+'_'.join(map(str,S))+'_T_14_8';assert row['tag']==tag
 free=set(S)|{21}
 expected=r.literal_units(pool,witness,free)
 assert row['units']==expected and len(expected)==240
 data=(M/'out5'/f'{tag}.cnf').read_bytes()
 assert r.sha(M/'out5'/f'{tag}.cnf')==row['cnf_sha256']
 head,tail=data.split(b'\n',1);assert head==b'p cnf 9770 37100'
 assert tail.startswith(body)
 appended=tail[len(body):]
 actual=[]
 for rawline in appended.splitlines():
  fields=[int(v) for v in rawline.split()]
  assert len(fields)==2 and fields[1]==0 and fields[0]>0
  actual.append(fields[0])
 assert actual==[u['literal'] for u in expected]
 assert [(u['slot'],u['position'],u['colour']) for u in expected]==[(u['slot'],u['position'],witness['words'][u['slot']][u['position']]) for u in expected]
 core=(M/row['core_proof_path']).resolve()
 assert core.is_relative_to(M.resolve()) and core.exists()
 assert r.sha(core)==row['core_proof_sha256']
 assert row['core_proof_bytes']==core.stat().st_size
 cmd=[str(r.DRAT),str(M/'out5'/f'{tag}.cnf'),str(core),'-p','-U','-i','-t','120']
 st=time.monotonic();p=subprocess.run(cmd,capture_output=True)
 log=OUT/(tag+'.log');log.write_bytes(p.stdout+p.stderr);text=p.stdout+p.stderr
 okay=p.returncode==0 and b's VERIFIED' in text and b'0 RAT lemmas in core' in text
 assert okay,(tag,p.returncode,text[-2000:])
 ns=text.count(b'WARNING');warnings+=bool(ns);nbytes+=core.stat().st_size
 receipts.append({'tag':tag,'cnf_sha256':row['cnf_sha256'],'core_sha256':row['core_proof_sha256'],'core_bytes':row['core_proof_bytes'],'units':240,'native_exit':p.returncode,'verified':okay,'warning_lines':text.count(b'WARNING'),'native_seconds':time.monotonic()-st})
 if len(receipts)%100==0 or len(receipts)==len(rows):print('verified',len(receipts),'/',len(rows),flush=True)
# Repeat the stated cross-core control with a different cube's native core.
a=rows[0];b=rows[1]
cmd=[str(r.DRAT),str(M/'out5'/f"{a['tag']}.cnf"),str(M/b['core_proof_path']),'-p','-U','-i','-t','120']
p=subprocess.run(cmd,capture_output=True);(OUT/'cross-core-control.log').write_bytes(p.stdout+p.stderr)
assert p.returncode!=0 and b's VERIFIED' not in p.stdout+p.stderr,(p.returncode,p.stdout[-2000:])
final={'status':'PASS','independent_cases_verified':len(receipts),'exact_prefix_and_physical_units_verified':len(receipts),'all_seven_short_words_retained':True,'new_short_slot_free':True,'total_core_bytes':nbytes,'cases_with_warning_lines':warnings,'cross_core_rejected':True,'seconds_total':time.monotonic()-started,'scope':'Exact radius <=5 B replacements with fixed short arm; no full-rung, row, U, ledger or Ramsey verdict','cases':receipts}
(W/'COOR_AUDIT.json').write_text(json.dumps(final,indent=2)+'\n')
print(json.dumps({k:v for k,v in final.items() if k!='cases'},indent=2),flush=True)
