#!/usr/bin/env python3
"""Distinguish the preliminary pb58w_run builder from the 144-case builder."""
import hashlib
import importlib
import json
import os
from pathlib import Path
import sys
import time
sys.dont_write_bytecode = True
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audit as ind

w, _ = ind.load_attached()
run = importlib.import_module('pb58w_run')
original = w.F
w.F = ind.RecordingF
recorded = run.build('U', 6)
root_units = ind.expected_units('U', 'U', 0, 0)[:162]
extra = []
red = []
for X in ind.CELLS[1:]:
    for v in X[:4]:
        extra.append([ind.e(1, v, 0)])
        red.append(v)
    for v in X[5:]:
        extra.append([-ind.e(1, v, 0)])
assert recorded.cl == root_units + extra
assert recorded.cards == ind.expected_cards()
assert recorded.witnesses == [(a, tuple(ind.OUTSIDE)) for a in ind.A[:6]]
assert len(recorded.cl) == 201
assert len(red) == 12

# Actual production path, still without any solver construction.
w.F = original
start = time.monotonic()
f = run.build('U', 6)
h = hashlib.sha256(f'p cnf {f.top} {len(f.cl)}\n'.encode())
for clause in f.cl:
    h.update((' '.join(map(str, clause)) + ' 0\n').encode())
receipt = {
    'schema': 'pb58w-run-distinction/v1',
    'kind': 'U', 'k': 6,
    'root_units': 162,
    'centre_1_partial_red_link_units': 39,
    'positive_red_units': 12, 'negative_outer_units': 27,
    'unpinned_one_position_per_outer_cell': [16, 30, 44],
    'case_internal_link_units': 0,
    'witness_centres': ind.A[:6],
    'variables': f.top, 'clauses': len(f.cl),
    'canonical_dimacs_sha256': h.hexdigest(),
    'comparison_with_pb58c_nwit6': 'Different formula: centres 1..6 instead of 2..7, only 39 partial support pins instead of 133 complete case pins, and no 91 internal centre-link units; 94 fewer clauses.',
    'build_and_hash_wall_seconds': time.monotonic() - start,
    'solver_calls': 0,
}
assert f.top == 164277 and len(f.cl) == 3981322
(HERE / 'runner_audit.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt, indent=2))
