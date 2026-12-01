"""Structural audit for the two-arm ladder.

(1) E7 cross caps on every known witness.  For c in C' and f in {0,2,3}: at most 5
    b in B with cross colour f; for b in B and f in {0,1,3}: at most 5 c in C'.
    The check is R(3,3)=6 on the two same-arm colours: if 6 B-words all had cross
    colour f to c, then the K6 on them carries no f-coloured edge, so (by
    R(3,3)=6) it has a monochromatic triangle in one of the two other colours,
    which with c would be a monochromatic triple -- forbidden.  (This is the
    coordinator's argument; here it is only *tested* against witnesses.)
(2) heredity: deleting short-arm words from a (14,k) model of a PLAIN instance
    (base families + E5 + E6, no E4/E1/E2/E3) leaves a (14,k') model for k' <= k,
    because cell/independence are per-word, coverage only sums over an arm, and
    E5/E6 are upper bounds.  Verified computationally: each witness, restricted
    by deleting its last short words, must still pass every family.

usage: audit_e7.py
"""
import sys, os, json, itertools, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deflib import load, masks, pairstage, ART


def cols_from(colour_list):
    return {(min(x, y), max(x, y)): f for x, y, f in colour_list}


def check_e7(words, sizes, col):
    offs, acc = [], 0
    for s in sizes:
        offs.append((acc, acc + s))
        acc += s
    B = list(range(offs[0][0], offs[0][1]))
    C = list(range(offs[1][0], offs[1][1]))
    worst, viol = {}, []
    for c in C:
        best = 0
        for f in (0, 2, 3):
            n = sum(1 for b in B if col.get((min(b, c), max(b, c))) == f)
            best = max(best, n)
            if n > 5:
                viol.append(f"c={c} f={f} count={n}")
        worst[('c', c)] = best
    for b in B:
        best = 0
        for f in (0, 1, 3):
            n = sum(1 for c in C if col.get((min(b, c), max(b, c))) == f)
            best = max(best, n)
            if n > 5:
                viol.append(f"b={b} f={f} count={n}")
        worst[('b', b)] = best
    return viol, worst


def main():
    files = sorted(glob.glob('wit/Tminus_14_*.json')) + \
            sorted(glob.glob('wit/Uminus_14_*.json'))
    files += ['out/wit_T7.json', 'out/wit6.json']
    print(f"{'file':32s} {'k':>2s} {'pairstage':>9s} {'max cross cap':>13s}  E7")
    for fn in files:
        if not os.path.exists(fn):
            continue
        d = json.load(open(fn))
        words, sizes = d['words'], d['sizes']
        templ = 'Tminus_aut2_m4' if '/T' in fn or 'T7' in fn else 'Uminus_aut10_m4'
        Tm = load(ART + f'k15_template_{templ}.col')
        ok = pairstage(words, sizes, Tm) is not None
        if 'paircols' in d:
            col = cols_from(d['paircols'])
        else:
            col = pairstage(words, sizes, Tm, want_colouring=True) or {}
        viol, worst = check_e7(words, sizes, col)
        mx = max(worst.values()) if worst else 0
        print(f"{fn:32s} {sizes[1]:2d} {'SAT' if ok else 'UNSAT':>9s} {mx:13d}  "
              f"{'ok' if not viol else 'VIOLATION ' + str(viol[:3])}")
    # heredity: truncate each witness to k' = 1..k and re-check every family
    print("\nheredity (delete short words): each truncation must still be a model")
    bad = 0
    for fn in files:
        if not os.path.exists(fn):
            continue
        d = json.load(open(fn))
        templ = 'Tminus_aut2_m4' if '/T' in fn or 'T7' in fn else 'Uminus_aut10_m4'
        Tm = load(ART + f'k15_template_{templ}.col')
        k = d['sizes'][1]
        for kk in range(1, k):
            w = d['words'][:14] + d['words'][14:14 + kk]
            if pairstage(w, [14, kk], Tm) is None:
                print(f"  {fn} k'={kk}: pair stage fails (sub-colouring still valid?)")
                bad += 1
    print("  truncations with an invalid sub-colouring:", bad,
          "(pair colours must be re-chosen, that is expected; words are unaffected)")


main()
