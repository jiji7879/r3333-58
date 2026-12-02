
import sys, time, os, itertools, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pb58w
from pb58w import T15, PERMS
from pysat.solvers import Cadical153
def autos(t):
    n=len(t); res=[]
    def ext(pl,un):
        if len(pl)==n: res.append(tuple(pl)); return
        i=len(pl)
        for v in sorted(un):
            if all(t[i][j]==t[v][w] for j,w in enumerate(pl)): ext(pl+[v],un-{v})
    ext([],set(range(n))); return res
AUT={k:autos(T15[k]) for k in "UT"}
def orbit_reps(k): return [i for i in range(15) if i==min(g[i] for g in AUT[k])]
def cases(): return [(k,pi,i0) for k in "UT" for pi in range(6) for i0 in orbit_reps(k)]
def build(rootkind, case, nwit):
    """root link = rootkind; centre vertex 1 has red link of type k, palette pi, root at position i0, laid out canonically."""
    k,pi,i0=case; f=pb58w.F(58); f.base()
    A=list(range(1,16)); cells=[A,list(range(16,30)),list(range(30,44)),list(range(44,58))]
    for ci,X in enumerate(cells):
        for x in X: f.cl.append([f.e(0,x,ci)])
    t=T15[rootkind]
    for i,j in itertools.combinations(range(15),2): f.cl.append([f.e(1+i,1+j,t[i][j]+1)])
    for x in range(58):
        for c in range(4): f.card([f.e(x,u,c) for u in range(58) if u!=x], hi=15 if c==0 else 14)
    for p in A:
        for X in cells[1:]: f.card([f.e(p,w,0) for w in X], lo=4, hi=5)
    for X in cells[1:]:
        for p in X:
            f.card([f.e(p,w,0) for w in X if w!=p], lo=3, hi=5)
            for Y in cells[1:]:
                if Y is not X: f.card([f.e(p,w,0) for w in Y], hi=5)
    # the case: lay centre 1's link out on the first vertices of each cell
    m=T15[k]; nxt={1:0,2:0,3:0}; place={i0:0}
    for j in range(15):
        if j==i0: continue
        c=PERMS[pi][m[i0][j]]+1; place[j]=cells[c][nxt[c]]; nxt[c]+=1
    assert sorted(nxt.values())==[4,5,5]
    link=set(place.values())
    for X in cells[1:]:
        for w in X: f.cl.append([f.e(1,w,0)] if w in link else [-f.e(1,w,0)])
    for i,j in itertools.combinations(range(15),2):
        if i0 in (i,j): continue
        f.cl.append([f.e(place[i],place[j],PERMS[pi][m[i][j]]+1)])
    outside=[0]+[w for X in cells[1:] for w in X]
    for a in A[1:1+nwit]: f.witness(a,outside)
    return f
if __name__=="__main__":
    rootkind,nwit,budget=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); todo=json.loads(sys.argv[4]); out=sys.argv[5]
    for case in todo:
        case=tuple(case); f=build(rootkind,case,nwit); s=Cadical153(bootstrap_with=f.cl); t=time.time(); r=None; conf=0
        while r is None and time.time()-t<budget:
            s.conf_budget(50000); r=s.solve_limited(); conf+=50000
        res={True:"SAT",False:"UNSAT",None:"UNDECIDED"}[r]
        line=json.dumps({"root":rootkind,"centre":case,"witnesses":nwit,"clauses":len(f.cl),"result":res,"conflicts_le":conf,"seconds":round(time.time()-t,1)})
        print(line,flush=True); open(out,"a").write(line+"\n"); s.delete()
