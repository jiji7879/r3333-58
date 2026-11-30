#!/usr/bin/env python3
"""Verify the K14 deletion/degree-profile counterexample from the catalogues."""
import collections, json, pathlib, sys
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / '.ultramath/smx2h1nhy/m5/lib'))
import k58
BUNDLE = REPO / 'research/k58-row-00457a253b04/K58-row-handoff/catalogue'
cat15 = k58.load_catalogue(BUNDLE / 'r333_15.mc', 15)
cat14 = k58.load_catalogue(BUNDLE / 'r333_14.mc', 14)

def profile(M, n, keep=None):
    if keep is None:
        keep = list(range(n))
    return tuple(sorted(tuple(sorted(collections.Counter(M[v][u] for u in keep if u != v).items()))
                        for v in keep))

def delete_vertex(M, v, n):
    keep = [x for x in range(n) if x != v]
    return [[M[a][b] for b in keep] for a in keep], keep

profiles_in_catalogue = {profile(M, 14) for M in cat14}
present, missing = [], []
for template, M in enumerate(cat15):
    for vertex in range(15):
        D, keep = delete_vertex(M, vertex, 15)
        D_profile = profile(D, 14)
        (present if D_profile in profiles_in_catalogue else missing).append((template, vertex))
example, keep = delete_vertex(cat15[0], 1, 15)
example_profile = profile(example, 14)
assert example_profile not in profiles_in_catalogue
assert sum(vp == ((0, 3), (1, 5), (2, 5)) for vp in example_profile) == 2
assert len(present) == 10 and len(missing) == 20
print(json.dumps({
    'K15_templates': len(cat15), 'K14_catalogue_entries': len(cat14),
    'deletions_tested': 30, 'profiles_present': len(present), 'profiles_absent': len(missing),
    'example_template': 0, 'example_deleted_vertex': 1,
    'vertices_with_incident_colour_degrees_(3,5,5)': 2,
    'example_profile_occurs_in_catalogue': False,
    'status': 'K14 CATALOGUE INCOMPLETE -- EXPLICIT COUNTEREXAMPLE'}, indent=2))
