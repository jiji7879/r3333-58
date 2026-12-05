"""Iso-class comparison of induced 7-colourings: is there ANY local restriction on a mixed pair?"""
import itertools as it, collections, json
from templates import k15, trades
from canon_lib import canon
U, T = k15('U'), k15('T')
tT = {frozenset(f) for f in {t[0] for t in trades(T)}}
tf_T = {S: not any(F <= frozenset(S) for F in tT) for S in it.combinations(range(15), 7)}
out = {}
for k in (3,4,5,6,7):
    cu, ct = {}, {}
    for S in it.combinations(range(15), k):
        cu.setdefault(canon(U, S), []).append(S)
        ct.setdefault(canon(T, S), []).append(S)
    inter = set(cu) & set(ct)
    print(f'k={k}: U classes {len(cu)}, T classes {len(ct)}, intersection {len(inter)}, U-only {len(set(cu)-set(ct))}, T-only {len(set(ct)-set(cu))}')
    out[k] = dict(nU=len(cu), nT=len(ct), nI=len(inter), Uonly=len(set(cu)-set(ct)), Tonly=len(set(ct)-set(cu)))
    if k == 7:
        print('  U classes contained in T classes?', set(cu) <= set(ct))
        # trade-free representatives on the T side, per class
        nobad = [c for c in inter if any(tf_T[S] for S in ct[c])]
        print('  intersection classes having a trade-free 7-subset of T15:', len(nobad), 'of', len(inter))
        # and per class, count of T-subsets and trade-free ones
        hist = collections.Counter(sum(tf_T[S] for S in ct[c]) for c in inter)
        print('  histogram (#trade-free T representatives per class):', dict(sorted(hist.items())))
        json.dump({str(kk): vv for kk, vv in out.items()}, open('results/iso_classes.json','w'), indent=1)
