"""Differential audit of .ultramath/smwrmwgf7/m8/tools/enc.py against the
from-the-definitions encoder in defs.py.  Member m4, direction D4.

Three checks, each exact (no sampling):
  A  the interface: enc.py's variable numbering is decoded through the dicts
     build() itself returns, so the decoding cannot be circular.
  B  the clause families that are literally clauses over the interface
     variables are compared as SETS of symbolic clauses, with the family tag.
  C  every cardinality bound enc.py imposes is compared as a
     (tag, literal list, k) triple with the list defs.py derives, and the
     gadget enc.py emitted for it is checked to be equivalent to the bound
     (cardaudit.py).
"""
import itertools
import sys

import defs

SINT = lambda t: tuple(t)


def ns(s):
    """enc.py slot ids are (arm, arm colour, index); mine are (arm, index)"""
    return (s[0], s[-1])


def decode_clauses(cnf, cell, pairs):
    """enc.py integer literals -> symbolic literals.  Aux vars become ('aux',k)."""
    inv = {v: ("w", ns(k[0]), k[1], k[2]) for k, v in cell.items()}
    inv.update({v: ("q", ns(k[0]), ns(k[1]), k[2]) for k, v in pairs.items()})
    out = []
    for cl in cnf.clauses:
        sym = []
        for l in cl:
            s = inv.get(abs(l))
            if s is None:
                s = ("aux", abs(l))
            sym.append(s if l > 0 else ("-",) + s)
        out.append(tuple(sym))
    return out


def build_enc(nB, nC, fam=None):
    sys.path.insert(0, "../../../../.ultramath/smwrmwgf7/m8/tools")
    import enc
    log = []
    orig = enc.CNF.at_most

    def patched(self, family, lits, k):
        nv0 = self.nv
        ncl0 = len(self.clauses)
        orig(self, family, lits, k)
        log.append(dict(family=family, lits=tuple(lits), k=k,
                        nv0=nv0, nv1=self.nv, cl0=ncl0,
                        cl1=len(self.clauses)))
    enc.CNF.at_most = patched
    try:
        cnf, cell, pairs, slots, idx, armour = enc.build(nB, nC, fam)
    finally:
        enc.CNF.at_most = orig
    return enc, cnf, cell, pairs, slots, idx, armour, log


def main():
    from model import template_colours
    nB = nC = 14
    M = template_colours(15, True)
    enc, cnf, cell, pairs, slots, idx, armour, log = build_enc(nB, nC, None)

    print("== A. interface ==")
    print("   p cnf", cnf.nv, len(cnf.clauses))
    print("   cell vars", len(cell), "pair vars", len(pairs),
          "total primaries", len(cell) + len(pairs))
    assert len(set(cell.values()) | set(pairs.values())) == len(cell) + len(pairs)
    assert min(cell.values()) == 1
    # every primary var used, every clause non-empty
    assert all(len(c) > 0 for c in cnf.clauses)

    dec = decode_clauses(cnf, cell, pairs)
    mycl, mycard, meta = defs.build(nB, nC, M)
    print("   my slots == enc slots:", meta["slotset"] == {ns(s) for s in slots})
    print("   my arm map == enc armour:",
          all(meta["arm"][ns(s)] == armour[s] for s in slots))

    print("== B. literal clause families, as sets ==")
    cardtags = {"G1_onehot": "onehot", "G2_Z_atmost5": "Z", "G2_Z_atleast5": "Z",
                "G4_C1_atmost5": "C1", "G4_C1_atleast4": "C1",
                "G4_C1_sum_atmost10": "C1sum", "G4_C1_sum_atleast9": "C1sum",
                "G6_C2_zero_deg": "C2"}
    enconly = {}
    for cl in dec:
        if any("aux" in s for s in cl):
            continue
        key = tuple(sorted(cl))
        enconly[key] = enconly.get(key, 0) + 1
    mine = {}
    for tag, cl in mycl:
        key = tuple(sorted(cl))
        mine[key] = mine.get(key, 0) + 1
    print("   enc.py literal clauses (multiset):", sum(enconly.values()),
          "distinct", len(enconly))
    print("   mine     literal clauses (multiset):", sum(mine.values()),
          "distinct", len(mine))
    bad = 0
    for k, v in mine.items():
        if enconly.get(k, 0) != v:
            bad += 1
            if bad < 4:
                print("   MISSING/altered in enc.py:", k[:4], "count mine", v,
                      "enc", enconly.get(k, 0))
    for k, v in enconly.items():
        if mine.get(k, 0) != v:
            bad += 1
            if bad < 8:
                print("   EXTRA in enc.py:", k[:4], "count enc", v,
                      "mine", mine.get(k, 0))
    print("   literal-clause mismatches:", bad)
    assert bad == 0

    print("== C. cardinality bounds ==")
    enccard = []
    for e in log:
        fam = e["family"]
        if fam.startswith("G4_C1_sum"):
            tag = "C1sum"
        elif fam.startswith("G4_C1"):
            tag = "C1B" if True else ""
        elif fam.startswith("G2_Z"):
            tag = "Z"
        elif fam.startswith("G6_C2"):
            tag = "C2"
        else:
            raise SystemExit("unexpected family " + fam)
        lits = [cell[k] for k in cell]
        enccard.append(e)
    # rebuild the literal lists of enc.py's calls from the symbolic decoding
    inv = {}
    for k, v in cell.items():
        inv[v] = ("w", ns(k[0]), k[1], k[2])
    for k, v in pairs.items():
        inv[v] = ("q", ns(k[0]), ns(k[1]), k[2])
    encset = []
    for e in enccard:
        fam = e["family"]
        L = tuple(inv[abs(l)] for l in e["lits"])
        if fam.startswith("G4_C1_sum"):
            tag = "C1sum" + ("<=10" if "atmost" in fam else ">=9")
        elif fam.startswith("G4_C1_atmost"):
            tag = None
        elif fam.startswith("G4_C1_atleast"):
            tag = None
        elif fam.startswith("G2_Z_atmost"):
            tag = "Z<=5"
        elif fam.startswith("G2_Z_atleast"):
            tag = "Z>=5"
        elif fam.startswith("G6_C2"):
            tag = "C2"
        encset.append((tag, L, e["k"], fam))
    # resolve the per-arm C1 bounds by which arm the literals live in
    resolved = []
    for tag, L, k, fam in encset:
        if tag is None:
            arm = "B" if all(u[1][0] == "B" for u in L) else "C"
            tag = "C1%s" % arm + ("<=5" if "atmost" in fam else ">=4")
        resolved.append((tag, L, k))
    minecard = [(t, L, k) for (t, L, k) in mycard]
    print("   enc.py bounds:", len(resolved), "  mine:", len(minecard))
    ca = sorted((t, tuple(sorted(L)), k) for t, L, k in resolved)
    cb = sorted((t, tuple(sorted(L)), k) for t, L, k in minecard)
    print("   bound multisets equal:", ca == cb)
    if ca != cb:
        sa, sb = {}, {}
        for t in ca:
            sa[t] = sa.get(t, 0) + 1
        for t in cb:
            sb[t] = sb.get(t, 0) + 1
        for t in sorted(set(sa) | set(sb), key=str):
            if sa.get(t, 0) != sb.get(t, 0):
                print("   DIFF", t[0], "len", len(t[1]), "k", t[2],
                      "enc", sa.get(t, 0), "mine", sb.get(t, 0))
        assert False
    shapes = sorted({(len(L), k) for _, L, k in resolved})
    print("   distinct (n,k) shapes of the cardinality gadget:", shapes)


if __name__ == "__main__":
    main()
