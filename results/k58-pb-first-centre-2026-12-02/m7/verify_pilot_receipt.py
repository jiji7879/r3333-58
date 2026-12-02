#!/usr/bin/env python3
"""Independently enforce that the recorded fresh pilot is OPEN, not evidence of UNSAT."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent; RUN=HERE/'pilot-shared-U-U0-root1'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
receipt=json.loads((RUN/'receipt.json').read_text()); summary=json.loads((HERE/'pilot-summary.json').read_text())
assert receipt['schema']=='k58-pb58-guarded-drat-pilot/v1' and receipt['mode']=='PRODUCTION'
sol=receipt['solver']; cnf=HERE/'candidate-shared-U-U0-root1.cnf'
EXPECTED='fcb7331377ca32ae05c6c74818c3f75c12f9577655003476ac84d4eb443df373'
assert sha(cnf)==EXPECTED==receipt['candidate']['sha256']==receipt['candidate_sha256_after_solver']
assert (cnf.stat().st_size,receipt['candidate']['bytes'])==(30354899,30354899)
assert sol['status']=='OPEN' and sol['returncode']==0 and sol['status_marker_consistent'] and sol['abort_reason'] is None
assert receipt['verified_unsat'] is False and summary['verified_unsat'] is False
assert 'strict_replay' not in receipt and not receipt.get('strict_replay_present',False)
assert summary['strict_replay_present'] is False and summary['raw_proof_retained'] is False
assert not (RUN/'raw.drat').exists()
assert receipt['deleted_partial_or_unverified_proof_bytes']==1597839810
assert sol['resource_samples'] and len(sol['resource_samples'])==1200
assert sol['max_observed_process_rss_bytes']==max((s['process_rss_bytes'] or 0 for s in sol['resource_samples']))
assert sol['max_observed_proof_bytes']==max(s['proof_bytes'] for s in sol['resource_samples'])
assert sol['min_observed_mem_available_bytes']==min(s['mem_available_bytes'] for s in sol['resource_samples'])
assert sol['min_observed_filesystem_free_bytes']==min(s['filesystem_free_bytes'] for s in sol['resource_samples'])
limits=receipt['limits']; assert limits['solver_seconds']==600 and limits['max_proof_bytes']==4294967296
assert limits['min_free_disk_bytes']==2147483648 and limits['min_available_memory_bytes']==2147483648
assert sol['min_observed_filesystem_free_bytes']>=limits['min_free_disk_bytes']
assert sol['min_observed_mem_available_bytes']>=limits['min_available_memory_bytes']
text=(RUN/'cadical.log').read_text(); assert 'c UNKNOWN' in text.splitlines()
for k,expect in {'conflicts':6100881,'decisions':30135040,'propagations':4026829645,'restarts':206764}.items():
    assert sol['statistics'][k]==expect
    assert any(line.startswith('c '+k+':') and int(line.split()[2])==expect for line in text.splitlines())
extract=json.loads((HERE.parent/'m6/pilot_outcome.json').read_text())
assert extract['source_receipt_sha256']==sha(RUN/'receipt.json')
assert extract['source_log_sha256']==sha(RUN/'cadical.log')
assert extract['terminal_status']=='OPEN' and extract['partial_proof_absent_after_run_confirmed_by_m6'] is True
assert extract['comparative_solver_speedup_measured'] is False
out={'schema':'pb58-open-pilot-receipt-replay/v1','status':'PASS_OPEN_NOT_REFUTATION',
     'candidate_sha256':EXPECTED,'candidate_bytes':cnf.stat().st_size,
     'wall_seconds':sol['wall_seconds'],'child_cpu_seconds':sol['child_cpu_seconds'],
     'statistics':sol['statistics'],'resource_samples':len(sol['resource_samples']),
     'max_observed_process_rss_bytes':sol['max_observed_process_rss_bytes'],
     'deleted_partial_raw_drat_bytes':receipt['deleted_partial_or_unverified_proof_bytes'],
     'raw_proof_retained':(RUN/'raw.drat').exists(),'verified_unsat':False,
     'replay_performed_by_this_script':False,'solver_calls':0,
     'scope':'receipt/hash/log consistency only; no SAT/UNSAT or solver-speed conclusion'}
(HERE/'pilot-receipt-replay.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out,indent=2,sort_keys=True))
