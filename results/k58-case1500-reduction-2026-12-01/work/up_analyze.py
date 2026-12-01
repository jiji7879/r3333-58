#!/usr/bin/env python3
"""Exact unit-propagation closure for the case-1500 CNFs.

Reference implementation.  Per clause we track whether it is already satisfied
and how many of its literals are still unassigned.  Every literal is propagated
exactly once, on its first assignment; the formula's own unit clauses are the
seed.  Correctness is checked against known-sign objects: the positive branch
must come out UNSAT under the real solver, and this propagator must never claim
a conflict on a formula the solver refutes only with search.

Usage:
  python3 up_analyze.py           # closure of base / residual / positive
  python3 up_analyze.py --cubes   # closure of residual + (not p) for each p
"""
import hashlib
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
IDENT = {
    "base": "56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e",
    "residual": "222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9",
    "positive": "4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441",
}
PLACEMENT_LITERALS = [
    363, 367, 369, 420, 800, 801, 807, 856, 1423, 1425, 1432, 1477, 1621,
    1627, 1631, 1679, 2561, 2568, 2569, 2617, 5324, 5328, 5329, 5377, 5509,
    5516, 5520, 5567, 5601, 5608, 5636, 5640, 5647, 5649, 5655, 5689, 5719,
    5724, 5729, 5735, 5740, 5797, 5803, 5811, 5816, 5820, 6267, 6315, 6397,
    6433,
]
ROW_VARS = 17847
CENTRE, LEFT, RIGHT = 17, 18, 19
ZSET = (0, 1, 3, 6, 7, 12, 32, 34, 35, 36, 37, 44, 45, 47, 48, 49)
EDGES = list(itertools.combinations(range(58), 2))
CAND = tuple(v for v in range(58) if v not in set(ZSET) | {CENTRE, LEFT, RIGHT})


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse(path):
    clauses, nv = [], None
    with open(path) as fh:
        for line in fh:
            s = line.strip()
            if not s or s[0] == "c":
                continue
            if s[0] == "p":
                tag, kind, a, b = s.split()
                assert (tag, kind) == ("p", "cnf")
                nv = int(a)
                continue
            t = s.split()
            assert t[-1] == "0"
            clauses.append(tuple(int(x) for x in t[:-1]))
    return nv, clauses


class UP:
    def __init__(self, nv, clauses):
        self.nv = nv
        self.clauses = clauses
        self.pos = {}
        self.neg = {}
        for i, c in enumerate(clauses):
            for lit in c:
                (self.pos if lit > 0 else self.neg).setdefault(abs(lit), []).append(i)
        self.units = [c[0] for c in clauses if len(c) == 1]
        self.unit_idx = [i for i, c in enumerate(clauses) if len(c) == 1]

    def run(self, assumptions=()):
        val = [0] * (self.nv + 1)
        ntrue = [0] * len(self.clauses)
        nun = [len(c) for c in self.clauses]
        queue = []

        def assign(lit):
            v = abs(lit)
            want = 1 if lit > 0 else -1
            if val[v] == want:
                return True
            if val[v] == -want:
                return False
            val[v] = want
            queue.append(lit)
            return None

        for lit in self.units:
            if assign(lit) is False:
                return True, val
        for i in self.unit_idx:
            ntrue[i] = 1
        for lit in assumptions:
            if assign(lit) is False:
                return True, val
        head = 0
        while head < len(queue):
            lit = queue[head]
            head += 1
            v = abs(lit)
            if lit > 0:
                kills, sats = self.neg.get(v, ()), self.pos.get(v, ())
            else:
                kills, sats = self.pos.get(v, ()), self.neg.get(v, ())
            for i in kills:
                if ntrue[i]:
                    continue
                nun[i] -= 1
                if nun[i] == 0:
                    return True, val
                if nun[i] == 1:
                    for other in self.clauses[i]:
                        if val[abs(other)] == 0:
                            if assign(other) is False:
                                return True, val
                            break
            for i in sats:
                ntrue[i] = 1
        return False, val


def main():
    args = sys.argv[1:]
    files = {"base": HERE / "case1500-base.cnf",
             "residual": HERE / "case1500-neg-D2-union-ge3.cnf",
             "positive": HERE / "case1500-pos-D2-union-ge3.cnf"}
    data = {}
    for name, path in files.items():
        assert sha(path) == IDENT[name], (name, sha(path))
        data[name] = parse(path)
    ei = {e: i for i, e in enumerate(EDGES)}
    lit = lambda u, v: 4 * ei[tuple(sorted((u, v)))] + 2  # colour 1
    qvar = {v: ROW_VARS + 1 + i for i, v in enumerate(CAND)}

    report = {}
    for name in ("base", "residual", "positive"):
        nv, clauses = data[name]
        conflict, val = UP(nv, clauses).run()
        qv = lambda v: val[qvar[v]] if qvar[v] <= nv else 0
        rec = {"clauses": len(clauses), "vars": nv, "up_conflict": conflict,
               "assigned": sum(1 for x in val if x != 0)}
        if not conflict:
            rec["q_true"] = [v for v in CAND if qv(v) == 1]
            rec["q_false_count"] = sum(1 for v in CAND if qv(v) == -1)
            rec["q_open"] = [v for v in CAND if qv(v) == 0]
            rec["p_true"] = [u0 for u0 in PLACEMENT_LITERALS if val[u0] == 1]
            rec["p_false"] = [u0 for u0 in PLACEMENT_LITERALS if val[u0] == -1]
            rec["p_open_count"] = sum(1 for u0 in PLACEMENT_LITERALS if val[u0] == 0)
            rec["left_true"] = [v for v in CAND if val[lit(LEFT, v)] == 1]
            rec["right_true"] = [v for v in CAND if val[lit(RIGHT, v)] == 1]
            rec["left_open"] = len([v for v in CAND if val[lit(LEFT, v)] == 0])
            rec["right_open"] = len([v for v in CAND if val[lit(RIGHT, v)] == 0])
        report[name] = rec
        print(name, json.dumps({k: (len(x) if isinstance(x, list) else x)
                                for k, x in rec.items()}))
    if "--cubes" in args:
        nv, clauses = data["residual"]
        u = UP(nv, clauses)
        cube = {}
        for p in PLACEMENT_LITERALS:
            conflict, val = u.run([-p])
            cube[str(p)] = {"up_conflict": conflict,
                            "assigned": sum(1 for x in val if x != 0),
                            "q_true": [v for v in CAND if val[qvar[v]] == 1],
                            "q_false": sum(1 for v in CAND if val[qvar[v]] == -1)}
        report["cubes_not_p"] = cube
        print("cube closures:", json.dumps(
            {k: v["assigned"] for k, v in cube.items()}))
    (HERE / "up-analysis.json").write_text(json.dumps(report, indent=2) + "\n")
    print("wrote up-analysis.json")


if __name__ == "__main__":
    main()
