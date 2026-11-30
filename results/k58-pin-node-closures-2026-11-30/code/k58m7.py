"""m7 utilities for K58 row 00457a253b04: encoding, case list, node coverage.

Written independently from the documented conventions (UPDATE_2 section 3.1 for the
second-sender cases; the edge/colour variable map is re-derived from row.cnf's own
positive unit clauses and checked against the bundle's documented map).

Edge index: itertools.combinations(range(58),2) lexicographic order.
Variable "edge (i,j) has colour c": 4*idx(i,j) + 1 + c, c in 0..3.
Vertex 0 = root, 1..15 class 0, 16..29 class 1 (16 marked), 30..43 class 2, 44..57 class 3.
Sender guards of vertices 17..20: 11598 + 478*(v-17).
"""
import hashlib
import json
from itertools import combinations

N = 58
EDGES = list(combinations(range(N), 2))
EIDX = {e: i for i, e in enumerate(EDGES)}
P = 4 * len(EDGES)  # 6612 edge variables

CLASS0 = list(range(1, 16))
CLASS1 = list(range(16, 30))
CLASS2 = list(range(30, 44))
CLASS3 = list(range(44, 58))
OUTSIDE = CLASS0 + CLASS2 + CLASS3  # 43 vertices outside class 1
SPEC_C = list(range(30, 35))
TAIL_C = list(range(35, 44))
SPEC_D = list(range(44, 49))
TAIL_D = list(range(49, 58))
MARKED = 16
SENDER = 17
GUARD_VS = [17, 18, 19, 20]


def guard(v):
    return 11598 + 478 * (v - 17)


GUARDS = [guard(v) for v in GUARD_VS]


def idx(i, j):
    if i > j:
        i, j = j, i
    return i * (2 * N - i - 1) // 2 + (j - i - 1)


def var(i, j, c):
    return 4 * idx(i, j) + 1 + c


def edge_of(a):
    return (*EDGES[(a - 1) // 4], (a - 1) % 4)


def parse_cnf(path):
    nv = None
    clauses = []
    with open(path) as f:
        for line in f:
            if not line or line[0] in 'c\n':
                continue
            if line[0] == 'p':
                nv = int(line.split()[2])
                continue
            t = [int(x) for x in line.split()]
            assert t[-1] == 0
            clauses.append(tuple(t[:-1]))
    return nv, clauses


def write_cnf(path, nv, clauses, comment=None):
    with open(path, 'w') as f:
        if comment:
            f.write('c ' + comment + '\n')
        f.write('p cnf %d %d\n' % (nv, len(clauses)))
        for cl in clauses:
            f.write(' '.join(map(str, cl)) + ' 0\n')


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


def colour1_pins(row_clauses):
    """dict (i,j) -> colour of every edge pinned by a positive unit in row.cnf"""
    pos = {}
    for c in row_clauses:
        if len(c) == 1 and 0 < c[0] <= P:
            i, j, cc = edge_of(c[0])
            pos[(i, j)] = cc
    return pos


def free_sets(pos, k):
    """colour-1-free k-subsets of class 0 (no edge pinned to colour 1)."""
    return [s for s in combinations(CLASS0, k)
            if not any(pos.get(e) == 1 for e in combinations(s, 2))]


def canon_support(spec, tail, k):
    """canonical support: j specials + the first k-j tail vertices, j = 0..min(k,5)"""
    out = []
    for j in range(min(k, 5) + 1):
        for s in combinations(spec, j):
            out.append(tuple(sorted(tuple(s) + tuple(tail[:k - j]))))
    return out


SHAPES = [('555', 5, 5, 5), ('455', 4, 5, 5), ('545', 5, 4, 5), ('554', 5, 5, 4)]


def case_list(row_clauses):
    pos = colour1_pins(row_clauses)
    out = []
    for shape, ka, kc, kd in SHAPES:
        for a in free_sets(pos, ka):
            for c in canon_support(SPEC_C, TAIL_C, kc):
                for d in canon_support(SPEC_D, TAIL_D, kd):
                    out.append((shape, tuple(a), tuple(c), tuple(d)))
    return out


def case_key(case):
    shape, a, c, d = case
    return '%s|%s|%s|%s' % (shape, ','.join(map(str, a)), ','.join(map(str, c)),
                            ','.join(map(str, d)))


def case_pins(case):
    """the 47 unit pins of a case: 4 guards + 43 colour-1 indicators at vertex 17"""
    shape, a, c, d = case
    u = list(GUARDS)
    for cls, s in ((CLASS0, set(a)), (CLASS2, set(c)), (CLASS3, set(d))):
        for y in cls:
            v = var(SENDER, y, 1)
            u.append(v if y in s else -v)
    return tuple(u)


def node_units(indicators):
    """node = 4 sender guards + positive colour-1 indicators at vertex 17"""
    return tuple(GUARDS) + tuple(var(SENDER, y, 1) for y in sorted(indicators))


def covers(node_pins, case_pins_set):
    return all(l in case_pins_set for l in node_pins)


def load_cases(path):
    return [json.loads(l) for l in open(path)]
