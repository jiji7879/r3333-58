"""Minimal receipt-layer test against the current pinned cover_evidence.py."""
import gzip, hashlib, json, shutil
from pathlib import Path
import sys
sys.path.insert(0, '.scratch/k58')
import cover_evidence as ce

root = Path('research/hygiene-revisit/work/receipt-fixture')
if root.exists(): shutil.rmtree(root)
rid = next(d['id'] for d in ce.records(Path('.scratch/k58/case-ledger.jsonl.gz')))
folder = ce.case_dir(root, rid)
folder.mkdir(parents=True)
original = next(d for d in ce.records(Path('.scratch/k58/case-ledger.jsonl.gz')) if d['id']==rid)
proof = folder/'empty.drat'
proof.write_bytes(b'')
(folder/'certificate.drat.gz').write_bytes(gzip.compress(b'', mtime=0))
(folder/'check.log').write_text('s VERIFIED\n')
(folder/'cadical.log').write_text('s UNSATISFIABLE\n')
input_id = ce.formula_id(ce.formula_chunks(original, {'tables':True,'total_critical':True,'full_root':False}))
evidence = dict(schema=ce.SCHEMA, id=rid, branch=original['branch'],
                recipe={'tables':True,'total_critical':True,'full_root':False},
                input=input_id,
                certificate=ce.artifact(root, folder/'certificate.drat.gz'),
                drat=ce.artifact(root, proof),
                checker_sha256=hashlib.sha256(b'no binary called').hexdigest(),
                checker_log=ce.artifact(root, folder/'check.log'), primary=[], provenance='imported-drat', metrics={})
(folder/'verified.json').write_text(json.dumps(evidence))
cad = dict(case_id=rid, input=input_id,
           solver={'name':'CaDiCaL','path':'/nonexistent/bin/cadical','version':'2.1.2',
                   'sha256':'0'*64}, command=['/nonexistent/bin/cadical','formula.cnf'],
           log=ce.artifact(root, folder/'cadical.log'), exit_code=20)
(folder/'cadical.json').write_text(json.dumps(cad))
def local_artifact(path):
    return dict(path=path.name, bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
for entry in (evidence['certificate'], evidence['drat'], evidence['checker_log'], cad['log']):
    path = folder / entry.pop('path').split('/')[-1]
    entry.update(local_artifact(path))
(folder/'verified.json').write_text(json.dumps(evidence))
(folder/'cadical.json').write_text(json.dumps(cad))
summary=ce.inspect_case(root, original)
print(json.dumps(summary, indent=1))
assert summary['status']=='CERTIFIED' and summary['cadical_unsat'] is True
actual = (Path('/nonexistent/bin/cadical')).exists()
print('EXPOSURE_CONFIRMED: status=CADICAL_UNSAT while secondary executable exists =',actual)
print('proof_raw_bytes = 0; no DRAT verifier or secondary solver was invoked')
try:
    ce.inspect_case(root, original, checker='/nonexistent/bin/drat-trim')
except Exception as exc:
    print('EXPLICIT_CHECKER_BEHAVIOR:', type(exc).__name__, str(exc).splitlines()[0])
