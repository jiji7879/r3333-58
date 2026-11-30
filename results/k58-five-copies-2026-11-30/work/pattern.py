"""Search for good 4-colourings of K_n containing r colour-1 'twins' with common
colour-1 neighbourhood Z of size s (colours 0..3).
Pins: colour(q,z)=1 for q in Q, z in Z; colour(q,x)!=1 for x outside Z.
Usage: python3 pattern.py n r s [outfile]"""
import sys, itertools, json
from pysat.solvers import Cadical153

def build(n, r, s):
    Q=list(range(s, s+r)); Z=list(range(s)); W=list(range(s+r, n))
    var={}; cnt=0
    for e in itertools.combinations(range(n),2):
        for c in range(4):
            cnt+=1; var[(e,c)]=cnt
    cls=[]
    for e in itertools.combinations(range(n),2):
        cls.append([var[(e,c)] for c in range(4)])
        for c in range(4):
            for d in range(c+1,4):
                cls.append([-var[(e,c)],-var[(e,d)]])
    for tri in itertools.combinations(range(n),3):
        es=list(itertools.combinations(tri,2))
        for c in range(4):
            cls.append([-var[(e,c)] for e in es])
    for q in Q:
        for z in Z:
            cls.append([var[((min(q,z),max(q,z)),1)]])
        for x in range(n):
            if x==q or x in Z: continue
            cls.append([-var[((min(q,x),max(q,x)),1)]])
    return cls, var, (Q,Z,W), cnt

def verify(n, col, r, s):
    Q=list(range(s,s+r)); Z=list(range(s))
    if len(col)!=n*(n-1)//2: return "missing edges"
    for tri in itertools.combinations(range(n),3):
        cs=[col[(min(a,b),max(a,b))] for a,b in itertools.combinations(tri,2)]
        if cs[0]==cs[1]==cs[2]: return f"mono triangle {tri} colour {cs[0]}"
    for q in Q:
        for z in Z:
            if col[(min(q,z),max(q,z))]!=1: return f"pin {q}Z failed"
        for x in range(n):
            if x==q or x in Z: continue
            if col[(min(q,x),max(q,x))]==1: return f"twin constraint {q},{x} failed"
    return None

if __name__=="__main__":
    n=int(sys.argv[1]); r=int(sys.argv[2]); s=int(sys.argv[3])
    out=sys.argv[4] if len(sys.argv)>4 else None
    cls,var,(Q,Z,W),nv=build(n,r,s)
    with Cadical153(bootstrap_with=cls) as sol:
        res=sol.solve()
        print(f"n={n} r={r} s={s} vars={nv} clauses={len(cls)} result={'SAT' if res else 'UNSAT'}", flush=True)
        if res:
            m=set(x for x in sol.get_model() if x>0)
            col={e:c for (e,c),v in var.items() if v in m}
            err=verify(n,col,r,s)
            print("verify:", err or "OK", flush=True)
            if out and not err:
                json.dump({"n":n,"r":r,"s":s,"colouring":[[list(e),c] for e,c in sorted(col.items())]}, open(out,'w'))
