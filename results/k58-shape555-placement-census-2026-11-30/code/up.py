"""Unit-propagation closure of the row pins + a case's placement ("agreement lemma" fixpoint).

Rules (all sound, all consequences of the triangle clauses / "every edge has a colour"):
  R1  if two edges of a triple are fixed to c, the third is not c;
  R2  if an edge has lost three colours, the fourth is forced.
Counting the literals R1/R2 add measures exactly how much the "copy"/agreement argument gives a
CDCL solver: every application is one resolution step against a triangle clause plus two units, so
the fixpoint is a subset of plain unit propagation on row.cnf.
"""
import sys
import lib
import count as C
import placements as P


def closure(pos_units, verbose=False):
    n = 58
    poss = {}
    for (u, v), c in pos_units.items():
        poss[(u, v)] = {c}
    forced = dict(pos_units)
    triples = [(a, b, c) for a in range(n) for b in range(a + 1, n) for c in range(b + 1, n)]
    changed = True
    rounds = 0
    while changed:
        changed = False
        rounds += 1
        for (a, b, c) in triples:
            for x, y, z in (((a, b), (a, c), (b, c)), ((a, b), (b, c), (a, c)), ((a, c), (b, c), (a, b))):
                if len(poss.get(x, set())) == 1 or True:
                    pass
            es = [((a, b)), ((a, c)), ((b, c))]
            for i in range(3):
                e1, e2, e3 = es[i], es[(i + 1) % 3], es[(i + 2) % 3]
                p1, p2 = poss.get(e1, {0, 1, 2, 3}), poss.get(e2, {0, 1, 2, 3})
                if len(p1) != 1 or p1 != p2:
                    continue
                common = p1
                p3 = poss.get(e3, {0, 1, 2, 3})
                newp = p3 - common
                if newp != p3:
                    if not newp:
                        return None, rounds, "contradiction"
                    poss[e3] = newp
                    changed = True
        for e, p in list(poss.items()):
            if len(p) == 1:
                forced.setdefault(e, next(iter(p)))
    return forced, rounds, "ok"


def main():
    ks = [int(x) for x in sys.argv[1:]] or [2047, 1500, 1100]
    pos = lib.load_pos()
    allc = list(lib.cases(pos))
    for k in ks:
        shape, a, c, d = allc[k]
        v17, pls, stats = P.placements(shape, a, c, d, pos)
        if not pls:
            print(k, "no placement"); continue
        units = dict(pos)
        placed = {(min(u, v), max(u, v)): cc for (u, v), cc in pls[0].items()}
        new = {e: cc for e, cc in placed.items() if e not in pos}
        units.update(placed)
        f, r, st = closure(units)
        if f is None:
            print(f"case {k}: row pins + placement are UNSAT by propagation after {r} rounds")
        else:
            print(f"case {k}: row pins {len(pos)}; placement fixes {len(placed)} inside edges of which "
                  f"{len(new)} were unpinned -> pins+placement {len(units)}; agreement fixpoint {len(f)} "
                  f"(+{len(f)-len(units)}), rounds {r}")


if __name__ == "__main__":
    main()
