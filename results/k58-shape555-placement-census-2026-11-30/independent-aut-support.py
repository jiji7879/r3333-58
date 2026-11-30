import json
import sys
from pathlib import Path
CODE = Path(__file__).resolve().parent / 'code'
sys.path.insert(0, str(CODE))
import lib


def automorphisms(phi):
    n = 16
    # Most constrained vertex first only affects speed; exact adjacency checks decide acceptance.
    order = list(range(n))
    img = {}
    used = set()
    out = []
    def rec(t):
        if t == n:
            out.append(tuple(img[i] for i in range(n)))
            return
        u = order[t]
        for x in range(n):
            if x in used:
                continue
            good = True
            for v, y in img.items():
                if phi[(min(u,v),max(u,v))] != phi[(min(x,y),max(x,y))]:
                    good = False
                    break
            if good:
                img[u] = x
                used.add(x)
                rec(t+1)
                used.remove(x)
                del img[u]
    rec(0)
    return out

results = []
for entry, (_, phi) in enumerate(lib.decode_mc(lib.CAT/'r333_16.mc', 16)):
    auts = automorphisms(phi)
    witnesses = []
    support_hist = {}
    for tau in auts:
        support = sum(tau[i] != i for i in range(16))
        support_hist[support] = support_hist.get(support, 0) + 1
        if tau == tuple(range(16)):
            continue
        for root in range(16):
            if tau[root] != root:
                continue
            for c in range(3):
                fixed_star = {root} | {v for v in range(16) if v != root and phi[(min(root,v),max(root,v))] == c}
                if len(fixed_star) == 6 and all(tau[v] == v for v in fixed_star) and all(tau[v] != v for v in range(16) if v not in fixed_star):
                    witnesses.append({'tau': tau, 'root': root, 'root_colour': c})
    rec = {'entry': entry, 'automorphisms': len(auts), 'support_histogram': support_hist,
           'case1024_stabilizer_witnesses': witnesses}
    results.append(rec)
    print(json.dumps(rec), flush=True)
print(json.dumps({'free': all(not r['case1024_stabilizer_witnesses'] for r in results), 'entries': results}, indent=2))
