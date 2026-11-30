import collections
import itertools
import json
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent / 'code'
sys.path.insert(0, str(CODE))
import lib
import placements as P


def key(pl, edges):
    return tuple(pl[e] for e in edges)


def transform(k, edges, mapping):
    d = {}
    for (u, v), c in zip(edges, k):
        a, b = mapping.get(u, u), mapping.get(v, v)
        d[(min(a, b), max(a, b))] = c
    return tuple(d[e] for e in edges)


def check(case):
    pos = lib.load_pos()
    all_cases = list(lib.cases(pos))
    shape, a, c, d = all_cases[case]
    v17, pls, stats = P.placements(shape, a, c, d, pos)
    assert not stats.get('aborted'), stats
    edges = [(min(u, v), max(u, v)) for u, v in itertools.combinations(v17, 2)]
    keys = [key(pl, edges) for pl in pls]
    keyset = set(keys)
    assert len(keys) == len(keyset)
    tc = [v for v in c if v in lib.TC]
    td = [v for v in d if v in lib.D3 and v in lib.TD]
    swaps = []
    for group in (tc, td):
        for x, y in zip(group, group[1:]):
            swaps.append({x: y, y: x})
    unseen = set(keys)
    sizes = []
    while unseen:
        root = min(unseen)
        unseen.remove(root)
        orbit = {root}
        queue = collections.deque([root])
        while queue:
            cur = queue.popleft()
            for m in swaps:
                nxt = transform(cur, edges, m)
                if nxt not in keyset:
                    raise AssertionError(f'case {case}: group not closed')
                if nxt not in orbit:
                    orbit.add(nxt)
                    queue.append(nxt)
                    unseen.remove(nxt)
        sizes.append(len(orbit))
    from math import factorial
    expected = factorial(len(tc)) * factorial(len(td))
    out = {'case': case, 'placements': len(keys), 'twins': [len(tc), len(td)],
           'expected_full_orbit': expected, 'orbits': len(sizes),
           'orbit_sizes': dict(collections.Counter(sizes)), 'free': all(s == expected for s in sizes),
           'dfs_nodes': stats.get('nodes')}
    print(json.dumps(out, sort_keys=True), flush=True)
    return out


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        check(int(arg))
