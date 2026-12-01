#!/usr/bin/env python3
"""Exact failed-literal probing on the case-1500 objects.

`closure_naive` is the authoritative propagator (dumb fixpoint over all
clauses, used once to reach the top-level closure and to validate the fast
engine).  `probe` starts from that closure and propagates one assumption with
occurrence lists, recomputing the status of each touched clause from scratch --
so no counter can go stale.

A positive probe result  "base + lit propagates to conflict"
means  base |= not lit  by unit propagation alone, i.e. `not lit` is a RUP
consequence of base and may be added as a unit lemma.

Usage:
  python3 probe.py validate                 # differential test vs naive
  python3 probe.py q                        # probe the 2*39 D-candidate literals
  python3 probe.py colour                   # probe all colour literals
"""
import hashlib
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
import importlib.util as _il

_spec = _il.spec_from_file_location("ua", HERE / "up_analyze.py")
ua = _il.module_from_spec(_spec)
_spec.loader.exec_module(ua)

IDENT = ua.IDENT
CAND = ua.CAND
LEFT, RIGHT = ua.LEFT, ua.RIGHT
EDGES = ua.EDGES
EI = {e: i for i, e in enumerate(EDGES)}


def colour_lit(u, v):
    return 4 * EI[tuple(sorted((u, v)))] + 2  # colour 1


def closure_naive(nv, clauses, assumptions=()):
    val = {}
    for l in assumptions:
        v, w = abs(l), (1 if l > 0 else -1)
        if val.get(v, 0) == -w:
            return True, val
        val[v] = w
    changed = True
    while changed:
        changed = False
        for c in clauses:
            un, sat = [], False
            for l in c:
                x = val.get(abs(l), 0)
                if x == 0:
                    un.append(l)
                elif (x == 1) == (l > 0):
                    sat = True
                    break
            if sat:
                continue
            if not un:
                return True, val
            if len(un) == 1:
                l = un[0]
                v, w = abs(l), (1 if l > 0 else -1)
                if val.get(v, 0) == 0:
                    val[v] = w
                    changed = True
                elif val[v] != w:
                    return True, val
    return False, val


class Theory:
    def __init__(self, nv, clauses):
        self.nv = nv
        self.clauses = clauses
        self.occ = {}          # variable -> list of clause indices
        for i, c in enumerate(clauses):
            for l in c:
                self.occ.setdefault(abs(l), []).append(i)
        conf, self.base_val = closure_naive(nv, clauses)
        assert not conf, "formula already UP-inconsistent"
        self.base_val = dict(self.base_val)

    def propagate(self, assumptions):
        """Return True iff assumptions + unit propagation reach a conflict."""
        val = dict(self.base_val)
        queue = []
        for l in assumptions:
            v, w = abs(l), (1 if l > 0 else -1)
            if val.get(v, 0) == -w:
                return True
            if val.get(v, 0) == 0:
                val[v] = w
                queue.append(l)
        head = 0
        while head < len(queue):
            l = queue[head]
            head += 1
            v = abs(l)
            for i in self.occ.get(v, ()):
                c = self.clauses[i]
                un, sat = 0, False
                unlit = 0
                for lit in c:
                    x = val.get(abs(lit), 0)
                    if x == 0:
                        un += 1
                        unlit = lit
                        if un > 1:
                            break
                    elif (x == 1) == (lit > 0):
                        sat = True
                        break
                if sat or un > 1:
                    continue
                if un == 0:
                    return True
                vv, ww = abs(unlit), (1 if unlit > 0 else -1)
                if val.get(vv, 0) == 0:
                    val[vv] = ww
                    queue.append(unlit)
                elif val[vv] != ww:
                    return True
        return False


def load(name):
    fn = {"base": "case1500-base.cnf",
          "residual": "case1500-neg-D2-union-ge3.cnf",
          "positive": "case1500-pos-D2-union-ge3.cnf"}[name]
    path = HERE / fn
    assert ua.sha(path) == IDENT[name]
    return ua.parse(path)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "validate"
    if mode == "validate":
        for name in ("base", "residual"):
            nv, clauses = load(name)
            th = Theory(nv, clauses)
            print(name, "top-level closure:", len(th.base_val))
            rnd = random.Random(20261201)
            bad = 0
            t = time.time()
            trials = [1, 2, 100, 6612, 6267, 363, 5516]
            trials += [rnd.randrange(1, nv + 1) for _ in range(25)]
            for v in trials:
                for sgn in (1, -1):
                    a = th.propagate([sgn * v])
                    b, _ = closure_naive(nv, clauses, [sgn * v])
                    if a != b:
                        bad += 1
                        print("  MISMATCH", name, sgn * v, "fast", a, "naive", b)
            print("  differential probes:", 2 * len(trials),
                  "mismatches:", bad, "%.1fs" % (time.time() - t))
            assert bad == 0
        print("VALIDATED")
        return

    name = "base" if mode == "q" else "base"
    nv, clauses = load(name)
    th = Theory(nv, clauses)
    print(name, "top-level closure:", len(th.base_val))
    t = time.time()
    if mode == "q":
        rec = {}
        for v in CAND:
            a = th.propagate([colour_lit(LEFT, v)])
            b = th.propagate([colour_lit(RIGHT, v)])
            rec[v] = {"left_impossible": a, "right_impossible": b,
                      "q_forced_false": a and b}
        out = HERE / "probe-q.json"
        out.write_text(json.dumps(rec, indent=2) + "\n")
        k = sum(1 for r in rec.values() if r["q_forced_false"])
        print("q forced false by depth-1 probing:", k, "of", len(CAND))
        print([v for v in CAND if rec[v]["q_forced_false"]])
        print("%.1fs" % (time.time() - t))
        return
    if mode == "colour":
        implied = {}
        for i in range(1, 6613):
            for sgn in (1, -1):
                if th.propagate([sgn * i]):
                    implied[i] = -sgn
                    break
        out = HERE / "probe-colour.json"
        out.write_text(json.dumps({str(k): v for k, v in implied.items()},
                                  indent=2) + "\n")
        print("colour variables with a probed implied value:", len(implied))
        print("%.1fs" % (time.time() - t))
        return
    raise SystemExit("unknown mode")


if __name__ == "__main__":
    main()
