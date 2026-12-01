"""Build the exact unpinned U (14,7)+XT instance (plain: base families + E5/E6, no
optional families, no sort, no pins) and, as a separate soundly-restricted
sub-instance, the same object with the 14 B-arm slots pinned to a chosen witness's
B-words (the C' arm free, k=7).

usage: build_u7.py <mode: plain|pin> [pinjson]
"""
import sys, json, hashlib, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enc

TEMPL = "k15_template_Uminus_aut10_m4.col"


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    mode = sys.argv[1]
    if mode == 'plain':
        out = 'cnf/plain_U_14_7.cnf'
        C, N, pool = enc.build(TEMPL, [14, 7], xt=True, extra=False, out=out)
    elif mode == 'pin':
        pin = json.load(open(sys.argv[2]))
        w = pin['words'][:14]
        out = sys.argv[3]
        C, N, pool = enc.build(TEMPL, [14, 7], xt=True, extra=False, fix=w, out=out)
    else:
        raise SystemExit('mode')
    print(f"{out}: N={N} vars={C.nv} clauses={len(C.clauses)}")
    for name, k in C.families:
        if k:
            print(f"    {k:7d}  {name}")
    print("sha256", sha(out))


main()
