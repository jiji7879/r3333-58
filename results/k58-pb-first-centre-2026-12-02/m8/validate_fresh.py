#!/usr/bin/env python3
"""Repeat the fresh second-level build and independently inspect its DIMACS file.

This is a semantic generator/identity check, never a SAT solver invocation.
"""
import hashlib
import json
import subprocess
from pathlib import Path

import pair_split as split

OUT = Path('fresh_branch.rebuilt_with_cnf.json')
CNF = Path('fresh.rebuilt.cnf')
ORIGINAL = Path('fresh_branch.json')
BASE_SHA = '351688a01783eb698db25597f5220e344a684f995f3cf977fb28657408822229'
FINAL_SHA = '3b3cb19af76a42a3cb608a43f5d5f352dfe797fea71486fe43259a4fb1ea93a1'

subprocess.run([
    'python3', 'pair_split.py', '--build', '--nwit', '6',
    '--parent', 'U,0,1', '--child', 'U,0,1', '--overlap', '4,4,3',
    '--cnf', str(CNF), '--out', str(OUT), '--max-outer', '11',
], check=True, stdout=subprocess.DEVNULL)

old = json.loads(ORIGINAL.read_text())
new = json.loads(OUT.read_text())
old_without_output = {k: v for k, v in old.items() if k != 'output'}
new_without_output = {k: v for k, v in new.items() if k != 'output'}
assert old_without_output == new_without_output
assert old['base_cnf_sha256'] == BASE_SHA
assert old['final_cnf_sha256'] == FINAL_SHA
assert old['prefixcheck_sha256_before_added_clauses'] == BASE_SHA
assert old['base_vars'] == 164277
assert old['final_vars'] == 164288
assert old['final_vars'] - old['base_vars'] == 11
assert old['base_clauses'] == 3981416
assert old['final_clauses'] == 3981451
assert old['added_clauses'] == old['final_clauses'] - old['base_clauses'] == 35
assert old['selector_unit'] == 158446
assert old['host0_position_unit'] == 158774
assert old['solver_called'] is False and old['status'] == 'BUILT_NOT_SOLVED'

h = hashlib.sha256()
with CNF.open('rb') as raw:
    header = raw.readline()
    h.update(header)
    assert header == b'p cnf 164288 3981451\n', header
    clauses = 0
    first_added = None
    second_added = None
    for line in raw:
        h.update(line)
        fields = line.split()
        assert fields and fields[-1] == b'0', (clauses, line[:100])
        values = [int(x) for x in fields]
        assert values.count(0) == 1 and values[-1] == 0
        assert all(1 <= abs(x) <= 164288 for x in values[:-1])
        if clauses == old['base_clauses']:
            first_added = values
        if clauses == old['base_clauses'] + 1:
            second_added = values
        clauses += 1
assert clauses == 3981451, clauses
assert first_added == [158446, 0], first_added
assert second_added == [158774, 0], second_added
assert h.hexdigest() == FINAL_SHA, h.hexdigest()

assert len(split.overlap_vectors((4, 5, 5), (4, 5, 5))) == 170
assert len(split.overlap_vectors((4, 5, 5), (5, 4, 5))) == 146
assert (4, 4, 4) not in split.overlap_vectors((5, 5, 4), (5, 5, 4))
assert (4, 4, 4) in split.overlap_vectors((5, 5, 4), (5, 5, 4), False, 14)
normal = split.normalization_receipt()
assert normal['old_parameter_keys'] == 180 and normal['normal_form_keys'] == 12
stats = split.stats()
assert stats['full_branches_per_parent_min_max'] == [27720, 27720]
assert stats['normalized_branches_per_parent_min_max'] == [1848, 1848]
assert stats['physical_branches_per_parent_min_max'] == [462, 462]
assert stats['normalized_branches_over_144_parents'] == 266112

print('PASS both receipts agree except explicit output-path metadata')
print('PASS base/final prefix and whole-file SHA256:', BASE_SHA, FINAL_SHA)
print('PASS DIMACS header: p cnf 164288 3981451; all 3981451 clauses parsed')
print('PASS deltas: 11 new vars and 35 new clauses')
print('PASS first two added unit lines:', first_added, second_added)
print('PASS raw CNF bytes:', CNF.stat().st_size)
print('PASS q banks 170/146, q12 rejected by default and retained only raw')
print('PASS 180->12 transfers and totals 27720/1848/462, normalized total 266112')
print('NO SOLVER CALLED; BUILT_NOT_SOLVED')
