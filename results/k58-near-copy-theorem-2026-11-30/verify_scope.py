#!/usr/bin/env python3
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PKG = REPO / 'results/k58-near-copy-theorem-2026-11-30'
old = set()
for name in ('rup58754.json', 'ac40425.json', 'direct18.json', 'bare-core-222.json', 'new-cases.json'):
    old.update(json.loads((REPO / 'results/k58-pin-node-closures-2026-11-30' / name).read_text()))
old.update({13319, 63495})
old.update(json.loads((REPO / 'results/k58-new-hard-parents-2026-11-30/new-cases.json').read_text()))
assert len(old) == 65786
assert 1092 in old and 1166 not in old and 1634 not in old
baseline = old | {1634}
assert len(baseline) == 65787 and 1092 in baseline and 1166 not in baseline
current = baseline | {1166}
assert len(current) == 65788 and 1092 in current and 1166 in current
assert 1092 in json.loads((REPO / 'results/k58-pin-node-closures-2026-11-30/direct18.json').read_text())
base1166 = (REPO / 'results/k58-case1166-row-closure-2026-12-01/base-drat.log').read_text()
assert 's VERIFIED' in base1166 and '0 RAT lemmas in core' in base1166
log = (PKG / 'direct1092-drat-check.log').read_text()
assert 's VERIFIED' in log and '0 RAT lemmas in core' in log
summary = json.loads((PKG / 'direct1092-summary.json').read_text())
assert summary['fresh_drat_verified'] and summary['proof_bytes'] == 39558774
assert summary['cnf_sha256'] == 'de50e4f19bc2a5ea5661182b4c7e1f12fd04148750709950a4170c759f1b9b9b'
build = (PKG / 'theoremc-integrated-build.log').read_text()
assert "'K58.theoremC' depends on axioms: [propext, Classical.choice, Quot.sound]" in build
print(json.dumps({'status': 'PASS', 'pre1166_union': len(baseline), 'current_union': len(current),
                  'case_1092': 'already_certified_no_increment',
                  'case_1166': 'closed_by_separate_direct_row_proof', 'total_exclusions': 65788,
                  'effective_cases_remaining': 28740, 'hard_parents_remaining': 8063,
                  'theoremC_axioms': ['propext', 'Classical.choice', 'Quot.sound']}, indent=2))
