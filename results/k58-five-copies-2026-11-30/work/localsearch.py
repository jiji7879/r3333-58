"""Min-conflicts search for a good 4-colouring of K_n with 5 colour-1 twins
sharing Z={0..s-1}.  Independent of the SAT route.  Prints best conflict count."""
import numpy as np, sys, itertools, json, random, time

def mono_count(M, colours=(0,1,2,3)):
    tot=0
    for c in colours:
        A=(M==c).astype(np.int32)
        np.fill_diagonal(A,0)
        B=A@A
        tot+=int(((B*A).sum())//6)
    return tot

def run(n,r=5,s=16,secs=60,seed=0,hint=None):
    rng=random.Random(seed)
    M=np.zeros((n,n),dtype=np.int8)
    for i in range(n):
        for j in range(i+1,n):
            M[i,j]=M[j,i]=rng.randrange(4)
    Q=list(range(s,s+r)); Z=list(range(s))
    free=np.ones((n,n),dtype=bool); np.fill_diagonal(free,False)
    def pin(i,j,c):
        M[i,j]=M[j,i]=c; free[i,j]=free[j,i]=False
    for q in Q:
        for z in Z: pin(q,z,1)
        for x in range(n):
            if x==q or x in Z: continue
            # x: colour must be !=1 ; keep free but exclude 1
            free[q,x]=free[x,q]=True
    if hint:
        D=json.load(open(hint)); m=D["n"]
        for e,c in D["colouring"]:
            i,j=e
            if i<n and j<n and (i in Q or j in Q) and (i in Z or j in Z): continue
            if free[i,j]: M[i,j]=M[j,i]=c
    # forbid colour 1 on q-x edges outside Z
    def allowed(i,j):
        if (i in Q and j not in Z and j!=i) or (j in Q and i not in Z and i!=j): return (0,2,3)
        return (0,1,2,3)
    # repair pins that hint may have broken
    for q in Q:
        for z in Z: M[q,z]=M[z,q]=1
        for x in range(n):
            if x==q or x in Z: continue
            if M[q,x]==1: M[q,x]=M[x,q]=rng.choice((0,2,3))
    best=mono_count(M); t0=time.time(); it=0
    while time.time()-t0<secs and best>0:
        it+=1
        # find conflicting edges
        conf=[]
        for i in range(n):
            for j in range(i+1,n):
                if not free[i,j]: continue
                c=M[i,j]
                # count mono triangles through edge (i,j) of colour c
                same_i=np.where(M[i]==c)[0]; same_j=np.where(M[j]==c)[0]
                k=len(np.intersect1d(same_i,same_j))
                if k: conf.append((k,i,j))
        if not conf: break
        conf.sort(reverse=True)
        k,i,j=conf[rng.randrange(min(len(conf),5))]
        bestc=None; bestv=10**9
        for c in allowed(i,j):
            if c==M[i,j]: continue
            old=M[i,j]; M[i,j]=M[j,i]=c
            v=mono_count(M)
            if v<bestv: bestv=v; bestc=c
            M[i,j]=M[j,i]=old
        if bestc is None: continue
        M[i,j]=M[j,i]=bestc
        cur=mono_count(M)
        if cur<best: best=cur
        if it%400==0 and cur>best: pass
    return M,best,it,time.time()-t0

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

if __name__=="__main__":
    n=int(sys.argv[1]); secs=float(sys.argv[2]); hint=sys.argv[3] if len(sys.argv)>3 else None
    out=sys.argv[4] if len(sys.argv)>4 else None
    random.seed(1); np.random.seed(1)
    for seed in range(3):
        M,best,it,el=run(n,5,16,secs/3,seed,hint)
        if best==0:
            err=verify(M,n); print(f"n={n} seed={seed} SOLVED iters={it} time={el:.1f}s verify={err}",flush=True)
            if out and err=="OK":
                json.dump({"n":n,"r":5,"s":16,"colouring":[[[i,j],int(M[i,j])] for i in range(n) for j in range(i+1,n)]},open(out,'w'))
            break
        print(f"n={n} seed={seed} best_mono_triangles={best} iters={it} time={el:.1f}s",flush=True)
