"""pattern2.py n r s [hint.json] [--pinZ] [--block model.json] [--maxsec S]
Same twin pattern as pattern.py, with optional pinning of Z's inner (Clebsch)
colouring (legitimate only for s=16, by uniqueness) and phase hints.
Prints RESULT=SAT/UNSAT/UNKNOWN and elapsed time."""
import sys, itertools, json, time
from pysat.solvers import Cadical153

def clebsch_triple():
    """edge -> colour (0,2,3) for the unique (3,3,3)-free colouring of K_16."""
    D=json.load(open('decomp16.json')); gi,G2=D[0]
    def read_g6(path):
        out=[]
        for line in open(path):
            line=line.strip()
            if not line: continue
            data=[ord(c)-63 for c in line]; n=data[0]; bits=[]
            for b in data[1:]:
                for k in range(5,-1,-1): bits.append((b>>k)&1)
            adj=[set() for _ in range(n)]; idx=0
            for j in range(1,n):
                for i in range(j):
                    if bits[idx]: adj[i].add(j); adj[j].add(i)
                    idx+=1
            out.append(adj)
        return out
    G1=read_g6('tf5_16.g6')[gi]
    E1={tuple(sorted((i,j))) for i in range(16) for j in G1[i]}
    E2={tuple(sorted(e)) for e in G2}
    t={}
    for e in E1: t[e]=0
    for e in E2: t[e]=2
    for e in itertools.combinations(range(16),2):
        if e not in E1 and e not in E2: t[e]=3
    return t

def build(n, r, s, pinZ=False, hint=None, block=None):
    Q=list(range(s,s+r)); Z=list(range(s)); W=list(range(s+r,n))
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
        for z in Z: cls.append([var[((min(q,z),max(q,z)),1)]])
        for x in range(n):
            if x==q or x in Z: continue
            cls.append([-var[((min(q,x),max(q,x)),1)]])
    if pinZ:
        T=clebsch_triple()
        for e,c in T.items():
            cls.append([var[(e,c)]])
    phases=[]
    if hint:
        H=json.load(open(hint))
        for (e,c) in H["colouring"]:
            e=tuple(e)
            if e[1]<n: phases.append(var[(e,c)])
    if block:
        B=json.load(open(block))
        clauses=[]
        for (e,c) in B["colouring"]:
            e=tuple(e)
            if e[1]<n: clauses.append([-var[(e,c)]])
        cls.append(clauses)
    return cls,var,(Q,Z,W),cnt,phases

def verify(n,col,r,s):
    Q=list(range(s,s+r)); Z=list(range(s))
    if len(col)!=n*(n-1)//2: return "missing edges"
    for tri in itertools.combinations(range(n),3):
        cs=[col[(min(a,b),max(a,b))] for a,b in itertools.combinations(tri,2)]
        if cs[0]==cs[1]==cs[2]: return f"mono triangle {tri} colour {cs[0]}"
    for q in Q:
        for z in Z:
            if col[(min(q,z),max(q,z))]!=1: return "pin qZ failed"
        for x in range(n):
            if x==q or x in Z: continue
            if col[(min(q,x),max(q,x))]==1: return "twin constraint failed"
    return None

if __name__=="__main__":
    a=sys.argv[1:]
    n=int(a[0]); r=int(a[1]); s=int(a[2]); rest=a[3:]
    hint=rest[0] if rest and not rest[0].startswith('--') else None
    pinZ='--pinZ' in rest
    block=None; out=None; maxsec=None
    for i,x in enumerate(rest):
        if x=='--block': block=rest[i+1]
        if x=='--out': out=rest[i+1]
        if x=='--maxsec': maxsec=float(rest[i+1])
    cls,var,(Q,Z,W),nv,phases=build(n,r,s,pinZ,hint,block)
    t0=time.time()
    sol=Cadical153(bootstrap_with=cls)
    for p in phases: pass
    if phases: sol.set_phases(phases)
    if maxsec:
        sol.solve_limited(expect_interrupt=False) if False else None
        import threading
        res=None
        def run():
            nonlocal_res[0]=sol.solve()
        nonlocal_res=[None]
        th=threading.Thread(target=run,daemon=True); th.start(); th.join(maxsec)
        res=nonlocal_res[0] if not th.is_alive() else None
        if th.is_alive(): print(f"n={n} r={r} s={s} vars={nv} RESULT=UNKNOWN(elapsed>{maxsec}s)",flush=True); sys.exit(0)
    else:
        res=sol.solve()
    el=time.time()-t0
    print(f"n={n} r={r} s={s} vars={nv} clauses={len(cls)} pinZ={pinZ} RESULT={'SAT' if res else 'UNSAT'} time={el:.1f}s",flush=True)
    if res:
        m=set(x for x in sol.get_model() if x>0)
        col={e:c for (e,c),v in var.items() if v in m}
        err=verify(n,col,r,s); print("verify:",err or "OK",flush=True)
        if out and not err:
            json.dump({"n":n,"r":r,"s":s,"pinZ":pinZ,"colouring":[[list(e),c] for e,c in sorted(col.items())]},open(out,'w'))
