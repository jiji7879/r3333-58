#!/usr/bin/env python3
"""Real secondary-solver execution: no trusting a receipt's claimed run."""
from pathlib import Path
import hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'tools/selfcontained/wallcc/frozen'))
import cover_evidence as ce
out=[]
def add(name,ok,**detail):
 out.append(dict(control=name,passed=ok,detail=detail));print('PASS' if ok else 'FAIL',name,detail,flush=True)
check=ROOT/'.scratch/satcheck/bin/drat-trim'
ca=ROOT/'.scratch/revision-closeout/ca-controls';ca.mkdir(exist_ok=True)
unsat=ca/'unsat.cnf'; unsat.write_text('p cnf 2 3\n1 0\n-1 2 0\n-2 0\n')
sat=ca/'sat.cnf'; sat.write_text('p cnf 1 1\n1 0\n')
for cmd,pnf,name,must_unsat in [('/opt/lean/bin/cadical',unsat,'unsat_unit_case',True),
                                ('/nonexistent/bin/cadical',unsat,'nonexistent_binary',False)]:
 try:
  log=ce.verify_cadical_unsat(cmd,pnf,20)
 except (ValueError,FileNotFoundError) as e:
  add(name,not must_unsat,error=str(e).splitlines()[0])
 else:
  add(name,must_unsat and 's UNSATISFIABLE' in log.splitlines(),stdout=log[-220:])
try:
 ce.verify_cadical_unsat('/opt/lean/bin/cadical',sat,20)
except ValueError as e:
 add('SAT_not_accepted','did not return UNSAT' in str(e),error=str(e))
else:
 add('SAT_not_accepted',False)
try:
 ce.verify_cadical_unsat('/opt/lean/bin/cadical',unsat,0.000001)
except ValueError as e:
 add('timeout_not_UN,VERDICT','no UNSAT verdict' in str(e),error=str(e))
else:
 add('timeout_not_UN,VERDICT',False)
good=next((ROOT/'.scratch/revision-closeout/valid-native-receipt').glob('[0-9a-f][0-9a-f]/*/formula.cnf'))
try:
 text=ce.verify_cadical_unsat('/opt/lean/bin/cadical',good,20)
except ValueError as e:
 add('real_retained_case_replay',False,error=str(e));raise
else:
 (ROOT/'research/revision-closeout/checks/cadical-execution-full.log').write_text(text)
 add('real_retained_case_replay','s UNSATISFIABLE' in text.splitlines(),input_sha256=hashlib.sha256(good.read_bytes()).hexdigest())
assert all(x['passed'] for x in out),out
path=ROOT/'research/revision-closeout/checks/cadical-execution-regressions.json'
path.write_text(json.dumps(out,indent=1)+'\n')
print('ALL',len(out),'real execution controls passed; only bounded named CNF/test files were used')
