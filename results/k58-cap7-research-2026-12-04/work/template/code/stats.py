"""Recompute the two placement statistics of Theorem A from code/forb_reasons.json.
 P  = counting-layer-consistent placements (pairwise 5-intersections, triple <=2, labels agree, injective)
 P+ = subset also satisfying the class bound (every distinct-spoke label class <= 5 positions)
For each forbidden triple, trace.py records #capacity failures and #propagate deaths, and
  |P| = #capacity + #propagate,   |P+| = #propagate.
"""
import json
det=json.load(open('forb_reasons.json'))
assert all(sum(r.values())==p for t,p,r in det), "unaccounted failure stage"
tested=[p for t,p,r in det]; prop=[r.get('propagate',0) for t,p,r in det]; cap=[r.get('capacity',0) for t,p,r in det]
def st(name,x):
    print(f"{name}: n={len(x)} min={min(x)} max={max(x)} mean={sum(x)/len(x):.4f} total={sum(x)}")
st("|P|  (counting-layer-consistent placements)",tested)
st("|P+| (also class bound)",prop)
st("#class-bound failures",cap)
print("argmax |P| :",det[tested.index(max(tested))][0],"argmax |P+|:",det[prop.index(max(prop))][0])
print("triples with >=1 class-bound failure:",sum(1 for c in cap if c>0),"/",len(det))
