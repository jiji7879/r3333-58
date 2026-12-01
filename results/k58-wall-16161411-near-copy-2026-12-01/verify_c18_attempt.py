#!/usr/bin/env python3
"""Check the exact C18 input and the inconclusive-run records, not a proof."""
import gzip
import hashlib
import itertools
import json
from pathlib import Path

PKG = Path(__file__).resolve().parent
REPO = PKG.parents[1]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def body(path):
    return [line.strip() for line in path.read_text().splitlines()
            if line.strip() and not line.lstrip().startswith('c ')][1:]

M = {0, 1, 3, 7, 12, 33, 34, 35, 36, 37, 47, 48, 49, 50, 51}
edges = {e: i for i, e in enumerate(itertools.combinations(range(58), 2))}
with gzip.open(PKG / 'parent-plus-Clause18.cnf.gz', 'rt') as stream:
    lines = [line.strip() for line in stream if line.strip()]
assert lines[0] == 'p cnf 19533 184336'
assert len(lines) == 184337
expected_clause = ' '.join(str(-(4 * edges[tuple(sorted((18, z)))] + 2))
                          for z in sorted(M) if z != 0) + ' 0'
assert lines[-1] == expected_clause
# Independently check that the appended line expresses not-all-of M at x=18.
assert len(lines[-1].split()) == 15
assert {int(x) for x in lines[-1].split()[:-1]} == {
    -(4 * edges[tuple(sorted((18, z)))] + 2) for z in M if z != 0}
# The retained dual-containment certificate starts with the exact same parent.
parent_prefix = body(PKG / 'certificates' / 'parent_contain18_25.cnf')[:184335]
assert lines[1:-1] == parent_prefix
# The archived target retains the exact accepted external formula bytes.
with gzip.open(PKG / 'parent-plus-Clause18.cnf.gz', 'rb') as stream:
    assert hashlib.sha256(stream.read()).hexdigest() == (
        'e6943dd2e35b562348c3c67dc96a8dcea2819534a21876471a06f9e3bd471305')
assert 'c UNKNOWN' in (PKG / 'parent-c18-second.cadical.log').read_text().splitlines()
for verdict in ('SATISFIABLE', 'UNSATISFIABLE', 's VERIFIED'):
    assert verdict not in (PKG / 'parent-c18-second.cadical.log').read_text()
assert (PKG / 'parent-c18-second.exit').read_text().strip() == '0'
summary = json.loads((PKG / 'summary.json').read_text())
assert summary['single_C18_1200']['outcome'] == 'OPEN_NO_VERDICT'
assert summary['single_C18_1200']['incomplete_trace_retained'] is False
assert summary['single_C18_1200']['drat_verified'] is False
assert summary['row_result'] == 'OPEN' and summary['new_row_exclusions'] == 0
assert summary['global_cover_certified'] == 101594
assert summary['global_cover_open'] == 11585
print('PASS: exact parent + C18 archive, 14-literal M clause, parent prefix, 1200 s records')
print('OUTCOME: c UNKNOWN, no SAT/UNSAT verdict, no DRAT verification, row OPEN, exclusions 0')
