#!/usr/bin/env python3
"""Two typesetting/numerical controls for the at-most-one exterior site bound."""
from itertools import combinations

# On either side of a red K4,4, remove its four opposite vertices from
# R(s_i). Under cap 7, residual pair intersections have at most q-4=3 entries.
def union_lower_bound(cap):
    t = 4
    private = [15-4 for _ in range(4)]
    residual_max = cap-4
    return t + sum(private) - residual_max*len(list(combinations(range(4),2)))

assert union_lower_bound(7)==30
assert union_lower_bound(7)+union_lower_bound(7)>58
assert 4+4*(15-4)-6*(7-4)==30
# This is an algebra check only, not a construction of the forbidden graph.
print('cap-7 union lower bound = 30 on each side; 60 > 58')
print('With a fourth common neighbour, the 4x4 cross-incidence matrix is all red.')
print('No finite layout or template data are needed for the lemma.')
