import json, sys, itertools, glob
def load(f):
    D=json.load(open(f)); n=D["n"]
    col={}
    for e,c in D["colouring"]: col[(min(e),max(e))]=c
    return n,col,D
def verify(n,col):
    for tri in itertools.combinations(range(n),3):
        cs=[col[(a,b)] for a,b in itertools.combinations(tri,2)]
        if cs[0]==cs[1]==cs[2]: return f"MONO {tri}"
    return "OK"
def census(n,col):
    out={}
    for c in range(4):
        groups={}
        for v in range(n):
            N=frozenset(u for u in range(n) if u!=v and col[(min(u,v),max(u,v))]==c)
            groups.setdefault(N,[]).append(v)
        best=max(groups.values(), key=len)
        sizes=sorted({len(N) for N in groups})
        out[c]={"max_twin_group":len(best),"twin_group_neighbourhood_size":(len(next(N for N,g in groups.items() if len(g)==len(best)))),"nbrhd_sizes":(sizes[0],sizes[-1]),
                "deg_eq16":sum(1 for v in range(n) if sum(1 for u in range(n) if u!=v and col[(min(u,v),max(u,v))]==c)==16)}
    return out
for f in sys.argv[1:]:
    n,col,D=load(f)
    print(f, "n=",n, "verify:", verify(n,col))
    cen=census(n,col)
    for c in range(4): print("   colour",c,cen[c])
