#!/usr/bin/env python3
"""Full solver-free PB semantic/identity replay. The only SAT calls are tiny counter controls."""
import hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
WORK=Path(os.environ.get('K58_PB_WORK',HERE/'.replay-work')).resolve(); WORK.mkdir(parents=True,exist_ok=True)
LOG=HERE/'verification/logs'; LOG.mkdir(parents=True,exist_ok=True)
ENV=os.environ.copy()
INPUTS=HERE/'inputs'
ENV['K58_PB_ATTACHMENTS']=str(INPUTS)
ENV['K58_PB_WORK']=str(WORK)
ENV['PYTHONDONTWRITEBYTECODE']='1'
ROOT=Path(ENV.get('K58_REPO_ROOT',HERE.parents[1])).resolve()
ENV['K58_REPO_ROOT']=str(ROOT)
assert (INPUTS/'pb58c.py').is_file() and (INPUTS/'tables/support_masks.json').is_file()
LEAN_PATH=os.pathsep.join([str(ROOT/'lean'),str(ROOT/'lean/replay/.catalogue/lib'),ENV.get('LEAN_PATH','')])
ENV['LEAN_PATH']=LEAN_PATH
if shutil.disk_usage(WORK).free<20*(1<<30):
    raise SystemExit('refusing replay below the 20 GiB project disk reserve')
import pysat
assert pysat.__version__=='1.9.dev22',('encoding requires python-sat 1.9.dev22',pysat.__version__)
for name in ['Classification','PBRoot','LemmaDSingleSender','RefinedRainbow','Mixture']:
    assert (ROOT/'lean/K58'/f'{name}.lean').is_file(),f'missing Lean dependency at {ROOT}'
start=time.monotonic(); records=[]
def step(name,cwd,args):
    t=time.monotonic(); log=LOG/f'{name}.log'
    print(f'== {name} ==',flush=True)
    with log.open('wb') as stream:
        proc=subprocess.run(args,cwd=cwd,env=ENV,stdout=stream,stderr=subprocess.STDOUT,check=False)
    r={'name':name,'returncode':proc.returncode,'seconds':time.monotonic()-t,'log':str(log.relative_to(HERE))}
    records.append(r)
    if proc.returncode:
        print(log.read_text(errors='replace')[-8000:],file=sys.stderr)
        raise SystemExit(f'FAILED {name}: {proc.returncode}; see {log}')
    print(f'   PASS ({r["seconds"]:.3f} s)',flush=True)
def py(member,script,*args): return [sys.executable,str(HERE/member/script),*map(str,args)]
# A Git checkout deliberately has no *.cnf: regenerate only the two named
# ZIP-only inputs before subsequent comparisons. Archive replay needs no step.
if any(not (HERE/rel).exists() for rel in ('m2/U-U0-root0.shared.cnf',
                                            'm7/candidate-shared-U-U0-root1.cnf')):
    step('m7-restore-missing-zip-only-cnfs',HERE/'m7',py('m7','restore_cnfs.py'))
# Baseline and its independent encoder.
step('m1-audit',HERE/'m1',py('m1','audit.py'))
step('m1-independent-cnf',HERE/'m1',py('m1','cnf_identity.py','independent'))
step('m1-attached-cnf',HERE/'m1',py('m1','cnf_identity.py','attached'))
step('m1-cnf-comparison',HERE/'m1',py('m1','cnf_identity.py','compare'))
step('m1-preliminary-runner-distinction',HERE/'m1',py('m1','runner_audit.py'))
step('m1-support-cap-axioms',ROOT,['lean',str(HERE/'m1/Applicability.lean')])
# The exact case quotient and physical transfers generated through the actual attachment build.
step('m3-symmetry-quotient',HERE/'m3',py('m3','symmetry_audit.py'))
step('m3-all-144-actual-unit-transfers',HERE/'m3',py('m3','replay_actual_units.py'))
# Exact balanced mathematics and finite counters (the latter's 14-input SAT calls are tiny controls).
step('m4-balanced-global-and-counters',HERE/'m4',['bash',str(HERE/'m4/verify.sh')])
# Branch-local bank and the independent semantics, in both valuation directions.
step('m5-fixed-bank-controls',HERE/'m5',py('m5','controls.py'))
step('m5-normalization-180-to-12',HERE/'m5',py('m5','normal_form_controls.py'))
step('m5-12bank-component-identity',HERE/'m5',py('m5','candidate12.py'))
step('m5-support-table-reconstruction',HERE/'m5',py('m5','audit_artifacts.py',HERE/'inputs/tables',HERE/'verification/m5-artifact-audit-replay.json'))
step('m2-shared-role-controls',HERE/'m2',py('m2','root_shared_controls.py'))
step('m2-union-controls',HERE/'m2',py('m2','branch_union_controls.py'))
step('m6-shared-180-forward-12-reverse',HERE/'m6',py('m6','shared_acceptance.py','--attachments',INPUTS,'--m2-dir',HERE/'m2','--output',HERE/'verification/m6-shared-acceptance-replay.json'))
step('m6-fixed-bank-acceptance',HERE/'m6',py('m6','bank_acceptance.py','--attachments',INPUTS,'--candidate',HERE/'m5/compact_support.py','--output',HERE/'verification/m6-fixed-bank-replay.json'))
step('m6-fresh-target-byte-identity',HERE/'m6',py('m6','shared_identity.py','--attachments',INPUTS,'--m2-dir',HERE/'m2','--target',HERE/'m7/candidate-shared-U-U0-root1.cnf','--output',HERE/'verification/m6-shared-fresh-identity-replay.json'))
# Separate m7 generator, exact second-level target, and scoped OPEN log receipt.
step('m7-dual-shared-role-byte-reconstruction',HERE/'m7',py('m7','verify_shared_reconstruction.py'))
step('m7-open-pilot-receipt-audit',HERE/'m7',py('m7','verify_pilot_receipt.py'))
step('m8-pair-overlap-axioms',ROOT,['lean',str(HERE/'m8/PairOverlap.lean')])
step('m8-fresh-second-level-rebuild',HERE/'m8',py('m8','verify_branch.py'))
# Cross-artifact final checks, deliberately without inferring a solver result.
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
prov=json.loads((HERE/'PROVENANCE.json').read_text())
for rel,data in prov['large_included_artifacts'].items():
    p=HERE/rel; assert p.stat().st_size==data['bytes'] and sha(p)==data['sha256'],rel
for p in HERE.rglob('*'):
    if not p.is_file() or '.replay-work' in p.parts or '__pycache__' in p.parts: continue
    assert not p.name.lower().endswith(('.drat','.drat.gz','.lrat','.lrat.gz')),f'unexpected raw proof {p}'
    if p.suffix=='.cnf': assert str(p.relative_to(HERE)) in prov['large_included_artifacts'],p
identity=json.loads((HERE/'m1/identity_comparison.json').read_text())
assert identity['canonical_dimacs_sha256']=='0981092e7cc9cd7204b5ac437138b6b247ce326ce7a51070dc80520683812a96'
m3=json.loads((HERE/'m3/actual-unit-transfers.json').read_text())
m6=json.loads((HERE/'verification/m6-shared-acceptance-replay.json').read_text())
m7=json.loads((HERE/'m7/shared-reconstruction-replay.json').read_text())
m8=json.loads((HERE/'m8/second-level-replay.json').read_text())
pilot=json.loads((HERE/'m7/pilot-receipt-replay.json').read_text())
assert (m3['source_to_target_unit_maps'],m3['unit_literals_compared'],m3['distinct_targets'])==(144,42480,24)
assert (m6['forward_original_fixed_branches'],m6['reverse_original_cnf_valuations'])==(180,12)
assert m6['normalized_state_nonroot_required_gluing_clauses_found']==1092
assert all(t['clauses']==1411244 and t['variables']==162303 for t in m7['targets'])
assert (m8['final_vars'],m8['added_vars'],m8['added_clauses'])==(164288,11,35)
assert pilot['status']=='PASS_OPEN_NOT_REFUTATION' and pilot['verified_unsat'] is False
reduction=100*(3981416-1411244)/3981416
assert abs(reduction-64.55421890101411)<1e-12
summary={
 'schema':'k58-pb-first-centre-full-replay/v1','status':'PASS_ALL_REPLAYS_NO_PRODUCTION_SOLVER_CALL',
 'seconds':time.monotonic()-start,'steps':records,'python_sat_version':pysat.__version__,
 'input_attachments_sha256':prov['input_attachments'],'input_tables_sha256':prov['input_tables'],
 'case_quotient':{'source_cases':144,'model_equivalent_cases':24,'actual_unit_literals_compared':42480},
 'shared_role':{'base_vars':158445,'base_clauses':445646,'original_vars':164277,'original_clauses':3981416,
   'new_vars':162303,'new_clauses':1411244,'variables_removed':1974,'clauses_removed':2570172,
   'clause_reduction_percent':reduction,'per_witness_vars':643,'per_witness_clauses':160933,
   'forward_original_branches':180,'reverse_original_valuations':12,'selected_state_gluing_requirements':1092},
 'second_level':{'final_vars':164288,'final_clauses':3981451,'added_vars':11,'added_clauses':35,
   'branch_status':'BUILT_NOT_SOLVED','original_disjoint_branches':27720,'normalized_cover_branches':1848,
   'physical_support_branches':462},
 'pilot':{'status':'OPEN','verified_unsat':False,'solver_calls_in_this_replay':0,
   'partial_raw_drat_retained':False,'wall_seconds':pilot['wall_seconds'],'child_cpu_seconds':pilot['child_cpu_seconds'],
   'deleted_partial_raw_drat_bytes':pilot['deleted_partial_raw_drat_bytes']},
 'scope':'Exact encoding/model-transfer and artifact replay only. No case closure, measured solver speedup, wall closure, or Ramsey-bound change.'
}
(HERE/'verification/replay-summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print(json.dumps(summary,indent=2,sort_keys=True))
