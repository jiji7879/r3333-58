#!/usr/bin/env python3
"""Abstract sharpness witness for the finite 25-incidence lemma.

This is not a K58 colouring and says nothing about physical realizability.
"""
import json
from pathlib import Path

O = [{0}] + [{2*j-1, 2*j} for j in range(1, 13)]
assert len(O) == 13
assert sum(map(len, O)) == 25
assert set().union(*O) == set(range(25))
for i in range(13):
    for j in range(i+1, 13):
        expected = 3 if i == 0 else 4
        assert len(O[i] | O[j]) == expected >= 3
receipt = {
    'status': 'PASS', 'sets': [sorted(s) for s in O],
    'pair_union_sizes': '3 for pairs containing index 0; 4 otherwise',
    'sum_of_cardinalities': 25, 'ambient_universe': list(range(28)),
    'scope': 'abstract sharpness of the finite-set bound only; not a K58 colouring',
}
Path(__file__).with_name('sharpness.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt, indent=2))
