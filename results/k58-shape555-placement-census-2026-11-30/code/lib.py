"""Shared helpers for the m4 shape-555 study.  No third-party imports."""
import json
from itertools import combinations
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]          # .../repo
CAPPED = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/capped.cnf"
ROWC = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
CAT = REPO / "research/k58-row-00457a253b04/K58-row-handoff/catalogue"

EDGES = list(combinations(range(58), 2))
EI = {e: i for i, e in enumerate(EDGES)}
NEDGE = len(EDGES)                                   # 1653

def var(a, b, c):
    return 4 * EI[(min(a, b), max(a, b))] + 1 + c

A0 = list(range(1, 16))          # root's colour-0 class
B1 = list(range(16, 30))         # root's colour-1 class (senders)
C2 = list(range(30, 44))         # root's colour-2 class
D3 = list(range(44, 58))         # root's colour-3 class
SC, SD = list(range(30, 35)), list(range(44, 49))    # specials
TC, TD = list(range(35, 44)), list(range(49, 58))    # twins
MARKED = {1, 3, 6, 7, 12}        # marked vertex 16's class-0 colour-1 neighbours
GUARD = {17: 11598, 18: 12076, 19: 12554, 20: 13032}


def load_pos(path=CAPPED):
    """Positive unit clauses of a formula: {(u,v): colour} for the 4*i+1+c edge variables."""
    pos = {}
    with open(path) as f:
        head = f.readline().split()
        nv, nc = int(head[2]), int(head[3])
        n = 0
        for line in f:
            t = line.split()
            if not t:
                continue
            n += 1
            if len(t) == 2 and 0 < int(t[0]) <= 4 * NEDGE:
                k = int(t[0]) - 1
                e = EDGES[k // 4]
                if e in pos and pos[e] != k % 4:
                    raise SystemExit(f"conflicting units on {e}")
                pos[e] = k % 4
    if n != nc:
        raise SystemExit(f"clause count mismatch {n} != {nc}")
    return pos


def neg_units(path=CAPPED):
    """Negative unit clauses on edge variables: {(u,v): colour} meaning that colour is forbidden."""
    out = {}
    with open(path) as f:
        f.readline()
        for line in f:
            t = line.split()
            if len(t) == 2 and int(t[0]) < 0 and -int(t[0]) <= 4 * NEDGE:
                k = -int(t[0]) - 1
                out.setdefault(EDGES[k // 4], set()).add(k % 4)
    return out


def cases(pos):
    """The UPDATE_3 second-sender split, reproduced verbatim in ordering (sender_cases.cases)."""
    def free(k):
        return [s for s in combinations(A0, k) if not any(pos[(a, b)] == 1 for a, b in combinations(s, 2))]

    def canon(spec, tw, k):
        return [tuple(s) + tuple(tw[:k - j]) for j in range(min(k, 5) + 1) for s in combinations(spec, j)]

    for shape, (ka, kc, kd) in (("555", (5, 5, 5)), ("455", (4, 5, 5)), ("545", (5, 4, 5)), ("554", (5, 5, 4))):
        for a in free(ka):
            for c in canon(SC, TC, kc):
                for d in canon(SD, TD, kd):
                    yield shape, a, c, d


def case_units(case):
    _, a, c, d = case
    out = list(GUARD.values())
    for cls, s in ((A0, a), (C2, c), (D3, d)):
        out += [var(17, y, 1) if y in s else -var(17, y, 1) for y in cls]
    return out


def decode_mc(path, n=None):
    """Decode a nauty .mc (multi-code) catalogue file.

    Format (see K58-row-handoff/scripts/cat.py): 2-character header, then 3 edges per character,
    2 bits each taken from the top, value minus 1 gives the colour in {0,1,2}.  Edge order is j-major:
    (0,1),(0,2),(1,2),(0,3),(1,3),(2,3),...  (NOT itertools.combinations order).
    """
    lines = [l.strip() for l in Path(path).read_text().split("\n") if l.strip()]
    out = []
    for line in lines:
        if n is None:
            raise SystemExit("decode_mc needs the vertex count explicitly")
        pairs = [(i, j) for j in range(n) for i in range(j)]   # j-major, as nauty writes it
        col = {}
        for k, e in enumerate(pairs):
            v = ord(line[2 + k // 3]) - 63
            c = ((v >> (4 - 2 * (k % 3))) & 3) - 1
            if c not in (0, 1, 2):
                raise SystemExit(f"bad colour {c} at edge {k} of {path}")
            col[e] = c
        out.append((n, col))
    return out


def check_good(n, col):
    """Every vertex has exactly 5 neighbours in each of the colours present; no monochromatic triangle."""
    for v in range(n):
        deg = [0, 0, 0]
        for c in range(3):
            deg[c] = sum(1 for u in range(n) if u != v and col[(min(u, v), max(u, v))] == c)
        if deg != [5, 5, 5]:
            return f"vertex {v} degree {deg}"
    for u, v, w in combinations(range(n), 3):
        a, b, c = col[(u, v)], col[(u, w)], col[(v, w)]
        if a == b == c:
            return f"mono triangle {u},{v},{w} colour {a}"
    return None
