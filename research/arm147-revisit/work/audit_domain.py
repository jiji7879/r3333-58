"""Recompute two exact domains from the definitions, independently of the stored S lists."""
import itertools, json, sys
import pairsearch as P

def independent_valid(w, T):
    if len(w) != 15 or w.count(0) != 5 or any(f not in (0,1,2,3) for f in w): return False
    for f in (1,2,3):
        ind = [a for a in range(15) if w[a] == f]
        if any(T[a][b] == f-1 for a,b in itertools.combinations(ind,2)): return False
    return True

def admissible(w,b):
    return any(all(not (w[a] == f and b[a] == f) for a in range(15)) for f in range(4))

for tag,templ,expected in [("T","k15_template_Tminus_aut2_m4.col",254628),
                           ("U","k15_template_Uminus_aut10_m4.col",254088)]:
    T = P.load(P.ART + templ)
    words = P.build_words(T)
    assert len(words) == expected == len({tuple(w) for w in words})
    assert all(independent_valid(w,T) for w in words)
    d = json.load(open(f".ultramath/smwrmwgf7/m4/armset_{tag}_6.json"))
    B, old = d["B"], d["S"]
    assert all(independent_valid(w,T) for w in B+old)
    S = [w for w in words if all(admissible(w,b) for b in B)]
    print(tag, "valid words",len(words),"domain",len(S),"stored",len(old),
          "multisets equal",{tuple(w) for w in S} == {tuple(w) for w in old})
    assert len(S) == len(old) and {tuple(w) for w in S} == {tuple(w) for w in old}
