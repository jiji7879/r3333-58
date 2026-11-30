"""Independent re-implementation of the K58 row 00457a253b04 second-sender case
split, from the written description only (UPDATE_3 sections 3 and 4.1, and
HANDOFF sections 2.1-2.3).

Vertices: 0 root; class 0 = 1..15; class 1 = 16..29; class 2 = 30..43;
class 3 = 44..57.  Edge (i,j), i<j, has variable 4*index + 1 + colour.

A first-level case fixes, for every vertex y outside class 1, whether edge (17,y)
has colour 1.  Its colour-1 neighbourhood N1(17) = {0} u A u C u D is a clique of
order 15 (shapes 455/545/554) or 16 (shape 555) whose edges are coloured 0,2,3
with no monochromatic triangle.

Nothing here is imported from another member's module; the case order must match
the owner's sender_cases.py, and that is checked by reproducing the certified
sha256 of the case-1100 parent formula.
"""
import hashlib
from itertools import combinations
from pathlib import Path

N = 58
EDGES = list(combinations(range(N), 2))
EI = {e: i for i, e in enumerate(EDGES)}
P = 4 * len(EDGES)

CLS0 = tuple(range(1, 16))
CLS1 = tuple(range(16, 30))
CLS2 = tuple(range(30, 44))
CLS3 = tuple(range(44, 58))
SC = tuple(range(30, 35))     # specials in class 2
SD = tuple(range(44, 49))     # specials in class 3
TC = tuple(range(35, 44))     # interchangeable (twin) class-2 vertices
TD = tuple(range(49, 58))
GUARDS = (11598, 12076, 12554, 13032)   # 4 record indicators of vertices 17..20
MARKED = frozenset((1, 3, 6, 7, 12))

SHAPES = (('555', (5, 5, 5)), ('455', (4, 5, 5)), ('545', (5, 4, 5)), ('554', (5, 5, 4)))


def var(a, b, c):
    return 4 * EI[(min(a, b), max(a, b))] + 1 + c


def edge_of(lit):
    a = abs(lit)
    if not 0 < a <= P:
        return None
    return EDGES[(a - 1) // 4], (a - 1) % 4


def load_cnf(path):
    """Return (header, body_string, positive_unit_pins, negative_pins)."""
    text = Path(path).read_text().split('\n')
    lines = [l for l in text if l.strip()]
    header = lines[0].split()
    assert header[0] == 'p' and header[1] == 'cnf'
    body = '\n'.join(lines[1:]) + '\n'
    pos, neg = {}, set()
    for l in lines[1:]:
        t = l.split()
        if len(t) == 2 and t[1] == '0':
            lit = int(t[0])
            e = edge_of(lit)
            if e is None:
                continue
            edge, colour = e
            if lit > 0:
                assert pos.get(edge, colour) == colour, ('conflicting pins', edge)
                pos[edge] = colour
            else:
                neg.add((edge, colour))
    return header, body, pos, neg


def free_subsets(pos, k):
    return [s for s in combinations(CLS0, k)
            if all(pos[tuple(sorted(e))] != 1 for e in combinations(s, 2))]


def canonical_sets(spec, twins, k):
    return [tuple(s) + tuple(twins[:k - j])
            for j in range(min(k, 5) + 1)
            for s in combinations(spec, j)]


def all_cases(pos):
    for shape, (ka, kc, kd) in SHAPES:
        for a in free_subsets(pos, ka):
            for c in canonical_sets(SC, TC, kc):
                for d in canonical_sets(SD, TD, kd):
                    yield shape, a, c, d


def case_units(case):
    _, a, c, d = case
    out = list(GUARDS)
    for cls, support in ((CLS0, a), (CLS2, c), (CLS3, d)):
        out += [var(17, y, 1) if y in support else -var(17, y, 1) for y in cls]
    return out


def neighbourhood(case):
    _, a, c, d = case
    return (0,) + tuple(a) + tuple(c) + tuple(d)


def twin_groups(case):
    _, a, c, d = case
    return (tuple(v for v in c if v in TC), tuple(v for v in d if v in TD))


def case_formula(header, body, units):
    """The CNF text of `capped.cnf plus these unit clauses`, as make_case.py writes it."""
    return (f'p cnf {header[2]} {int(header[3]) + len(units)}\n' + body +
            ''.join(f'{x} 0\n' for x in units))


def sha256(text):
    return hashlib.sha256(text.encode()).hexdigest()
