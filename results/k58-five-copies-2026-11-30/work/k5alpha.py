"""Census of the internal colourings of Q=K_5: for every triangle-free 3-edge-colouring
of K_5, the independence numbers (alpha_0,alpha_1,alpha_2) of the three colour graphs."""
import itertools, json
V=range(5); E=list(itertools.combinations(V,2)); n=5
def mono_free(col):
    for (a,b,c) in itertools.combinations(V,3):
        if col[(a,b)]==col[(a,c)]==col[(b,c)]: return False
    return True
def alpha(col,c):
    best=0
    for r in range(5,0,-1):
        for S in itertools.combinations(V,r):
            if not any(col[(min(a,b),max(a,b))]==c for a,b in itertools.combinations(S,2)):
                return r
    return 1
stats={}
for vals in itertools.product(range(3),repeat=len(E)):
    col={e:v for e,v in zip(E,vals)}
    if not mono_free(col): continue
    t=tuple(alpha(col,c) for c in range(3))
    stats[t]=stats.get(t,0)+1
print("attainable (alpha_0,alpha_1,alpha_2) tuples and their multiplicity over all 3^10 edge colourings:")
for t in sorted(stats): print("  ",t,stats[t],"sum",sum(t))
print("min sum of alphas:", min(sum(t) for t in stats))
print("min alpha over classes:", min(min(t) for t in stats))
json.dump({str(k):v for k,v in sorted(stats.items())}, open('k5alpha.json','w'))
