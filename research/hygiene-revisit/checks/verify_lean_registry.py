#!/usr/bin/env python3
"""Coordinator audit of member m3's clean build identity and Check.lean export.
The pointer to the generated replay tree is intentionally not checked by this script.
"""
import collections, gzip, hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'research/hygiene-revisit/checks/sources/m3'
sys.path.insert(0, str(SOURCE))
from parse_axioms import parse
order = (ROOT / 'lean/order.txt').read_text().split()
assert len(order) == len(set(order)) == 110
built = re.findall(r'^MOD\s+(\S+)\s+rc=(\d+)\s', (SOURCE / 'forced_build.log.times').read_text(), re.M)
assert built == [(name, '0') for name in order]
log = gzip.open(SOURCE / 'forced_build.log.gz', 'rt', encoding='utf8', errors='strict').read()
rows = parse(log)
registered = {name: set(axioms) for name, axioms in rows}
for module in order:
    live = (ROOT / 'lean/K58' / (module + '.lean')).read_bytes()
    copyroot = ROOT / '.ultramath/smx59ueb4/m3/k58lean/K58' / (module + '.lean')
    if not copyroot.exists():
        copyroot = SOURCE / 'K58' / (module + '.lean')
    assert live == copyroot.read_bytes(), 'source mismatch: ' + module
check = (ROOT / 'lean/K58/Check.lean').read_text()
targets = re.findall(r'^#print axioms\s+(\S+)$', check, re.M)
assert not set(targets) - registered.keys()
assert len(rows) == 811 and len(registered) == 562 and len(targets) == len(set(targets)) == 511
allowed = {'propext', 'Classical.choice', 'choice', 'Quot.sound'}
assert all(set(a) <= allowed for _, a in rows)
assert not [l for l in log.splitlines() if 'sorryAx' in l or "declaration uses 'sorry'" in l]
expected = ['K58.TwoArm.two_arm_restriction', 'K58.TwoArm.exact_degree',
            'K58.uniform_branch_zero_critical', 'K58.armFar_le_five', 'K58.interface',
            'K58.arm0_reaches_of_arm_senders_zero', 'K58.blocked_set_le_five',
            'K58.some_six_excess']
for name in expected:
    assert name in targets and name in registered, name
for name in ['K58.branch_of_balanced_no_small_arm_sender', 'K58.uniform_child']:
    assert name not in registered
out = {
 'build': '110/110 clean K58 modules, Check.lean included, all rc 0; replay tree excluded',
 'source_identity': 'all 110 sources are byte-identical to the member clean copy',
 'live_axiom_prints': len(rows), 'unique_printed_names': len(registered),
 'Check_exports': len(targets), 'unresolved_Check_declarations': len(set(targets) - registered.keys()),
 'axiom_symbols': list(sorted({a for _, ax in rows for a in ax})),
 'sorry_lines': 0, 'semantic_replacements': {n: sorted(registered[n]) for n in expected},
 'historical_cited_names_absent': ['K58.branch_of_balanced_no_small_arm_sender', 'K58.uniform_child'],
 'check_olean': subprocess.run(['lean', '--version'], capture_output=True, text=True, check=True).stdout.strip(),
 'informational_shorthand': 'choice above is a contextual spelling of Classical.choice, not an extra axiom',
 'not_checked': 'build.sh --replay / ReplayGen.Complete, generated replay tree, independent upstream catalogue rebuild',
 'all_compile_warnings': sum('warning:' in l for l in log.splitlines()),
 'ordinary_scrutiny': 'the scanner counts declarations and axioms, but is not by itself proof that every historic citation is now semantically correct',
}
assert all({'sorryAx', 'Lean.ofReduceBool', 'Lean.trustCompiler'}.isdisjoint(ax) for _, ax in rows)
report = ROOT / 'research/hygiene-revisit/checks/lean-registry-coordinator.json'
report.write_text(json.dumps(out, indent=1) + '\n')
print(json.dumps(out, indent=1))
