import json,itertools,sys
for f in sys.argv[1:]:
    D=json.load(open(f)); n=D["n"]; r=D["r"]; s=D["s"]
    col={}
    for e,c in D["colouring"]: col[(min(e),max(e))]=c
    Q=list(range(s,s+r)); Z=list(range(s)); W=[v for v in range(n) if v not in Q and v not in Z]
    print(f"{f}: n={n} r={r} s={s} |W|={len(W)}")
    for q in Q:
        dc=[sum(1 for u in range(n) if u!=q and col[(min(u,q),max(u,q))]==c) for c in range(4)]
        dw=[sum(1 for u in W if col[(min(u,q),max(u,q))]==c) for c in range(1,4)]+[sum(1 for u in W if col[(min(u,q),max(u,q))]==0)]
        print(f"   q={q}: degrees(0,1,2,3)={dc}  (to W: c0={dw[3]},c1={dw[0]},c2={dw[1]},c3={dw[2]})")
    # colour-1 edges W--Z
    e1=sum(1 for w in W for z in Z if col[(min(w,z),max(w,z))]==1)
    zero=[w for w in W if all(col[(min(w,z),max(w,z))]!=1 for z in Z)]
    print(f"   colour-1 edges W-Z = {e1}; W-vertices with no colour-1 neighbour in Z: {len(zero)}")
    # how many vertices have N1 = Z
    T=[v for v in range(n) if set(u for u in range(n) if u!=v and col[(min(u,v),max(u,v))]==1)==set(Z)]
    print(f"   vertices with N1 == Z: {len(T)} -> {T}")
