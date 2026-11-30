"""Simulated-annealing min-conflicts for the twin pattern (independent method)."""
import numpy as np, sys, itertools, json, random, time

def conflicts(M,n,Q,Z):
    tot=0
    for c in range(4):
        A=(M==c); np.fill_diagonal(A,False); A=A.astype(np.int32)
        tot+=int(((A@A*A).sum())//6)
    return tot

def allowed_mask(n,Q,Z):
    ok=np.ones((n,n,4),dtype=bool)
    for q in Q:
        for z in Z: ok[q,z,:]=False; ok[q,z,1]=True; ok[z,q,:]=False; ok[z,q,1]=True
        for x in range(n):
            if x==q or x in Z: continue
            ok[q,x,1]=False; ok[x,q,1]=False
    return ok

def anneal(n,secs,seed):
    rng=random.Random(seed); Q=list(range(16,21)); Z=list(range(16))
    ok=allowed_mask(n,Q,Z)
    M=np.array([[ (1 if ((i in Q and j in Z) or (j in Q and i in Z)) else rng.randrange(4)) for j in range(n)] for i in range(n)])
    for i in range(n):
        for j in range(i+1,n):
            if (i in Q and j in Z) or (j in Q and i in Z): M[i,j]=M[j,i]=1
            elif (i in Q or j in Q):
                c=rng.choice((0,2,3)); M[i,j]=M[j,i]=c
            else:
                c=rng.randrange(4); M[i,j]=M[j,i]=c
    cur=conflicts(M,n,Q,Z); best=cur; t0=time.time()
    T=1.2
    while time.time()-t0<secs and best>0:
        i,j=rng.randrange(n),rng.randrange(n)
        if i==j: continue
        c_old=M[i,j]; c_new=rng.choice([c for c in range(4) if ok[i,j,c] and c!=c_old] or [c_old])
        if c_new==c_old: continue
        M[i,j]=M[j,i]=c_new
        v=conflicts(M,n,Q,Z)
        if v<=cur or rng.random()<np.exp((cur-v)/max(T,1e-6)):
            cur=v
            if v<best: best=v
        else:
            M[i,j]=M[j,i]=c_old
        T*=0.99995
        if T<0.02: T=0.6
    return M,best

def verify(M,n,r=5,s=16):
    Q=list(range(s,s+r)); Z=list(range(s))
    for tri in itertools.combinations(range(n),3):
        cs=[int(M[a,b]) for a,b in itertools.combinations(tri,2)]
        if cs[0]==cs[1]==cs[2]: return f"MONO {tri}"
    for q in Q:
        for z in Z:
            if M[q,z]!=1: return "pin fail"
        for x in range(n):
            if x==q or x in Z: continue
            if M[q,x]==1: return "twin fail"
    return "OK"
n=int(sys.argv[1]); secs=float(sys.argv[2]); out=sys.argv[3] if len(sys.argv)>3 else None
for seed in range(4):
    M,best=anneal(n,secs/4,seed+10)
    if best==0:
        print(f"n={n} seed={seed} SOLVED verify={verify(M,n)}",flush=True)
        if out: json.dump({"n":n,"r":5,"s":16,"colouring":[[[i,j],int(M[i,j])] for i in range(n) for j in range(i+1,n)]},open(out,'w'))
        break
    print(f"n={n} seed={seed} best={best}",flush=True)
