
import sys, time, pickle, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pb58w
from pysat.solvers import Cadical153
def build(kind, k):
    f=pb58w.F(58); f.base()
    A=list(range(1,16)); cells=[A,list(range(16,30)),list(range(30,44)),list(range(44,58))]
    for ci,X in enumerate(cells):
        for x in X: f.cl.append([f.e(0,x,ci)])
    t=pb58w.T15[kind]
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
    for X in cells[1:]:
        for w in X[:4]: f.cl.append([f.e(1,w,0)])
        for w in X[5:]: f.cl.append([-f.e(1,w,0)])
    outside=[0]+[w for X in cells[1:] for w in X]
    for a in A[:k]: f.witness(a,outside)
    return f
if __name__=="__main__":
    kind,k,budget=sys.argv[1],int(sys.argv[2]),float(sys.argv[3])
    f=build(kind,k); print(f"root {kind}15, {k} witnesses: vars {f.top}, clauses {len(f.cl)}",flush=True)
    s=Cadical153(bootstrap_with=f.cl); t=time.time(); r=None; conf=0
    while r is None and time.time()-t<budget:
        s.conf_budget(100000); r=s.solve_limited(); conf+=100000
        if r is None and conf%500000==0: print(f"  undecided after ~{conf} conflicts, {time.time()-t:.0f}s",flush=True)
    print({True:"SAT",False:"UNSAT",None:"UNDECIDED"}[r],f"~{conf} conflicts, {time.time()-t:.0f}s",flush=True)
    if r:
        m=set(x for x in s.get_model() if x>0); col={p:c for p in f.pairs for c in range(4) if f.e(*p,c) in m}
        pickle.dump(col,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f"pbw_model_{kind}_{k}.pkl"),"wb"))
