"""Which family of the exact CNF rejects a definition-level candidate object?

Given a candidate word list, build the exact plain U (14,7) CNF with those words
pinned and solve prefixes of the clause list (family by family) to locate the
first family whose addition makes the pinned instance UNSAT.

usage: diag_family.py <words.json>   (json with key 'words', 21 words)
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enc
from pysat.solvers import Cadical195

TEMPL = 'k15_template_Uminus_aut10_m4.col'


def main():
    W = json.load(open(sys.argv[1]))['words']
    print(f"{len(W)} words")
    C, N, pool = enc.build(TEMPL, [14, 7], xt=True, extra=False, fix=W, out=None)
    fam = C.families
    bounds, acc = [], 0
    for name, k in fam:
        acc += k
        bounds.append((acc, name))
    cls = list(C.clauses)
    prev = 0
    for b, name in bounds:
        if b == prev:
            continue
        seg = cls[:b]
        with Cadical195(bootstrap_with=seg) as s:
            ok = s.solve()
        print(f"  prefix to {b:6d} (+{b-prev:6d}) {'SAT  ' if ok else 'UNSAT'}  {name}")
        if not ok:
            print("  -> first violated family:", name)
            return
        prev = b
    print("  all families satisfiable in the prefix order")


main()
