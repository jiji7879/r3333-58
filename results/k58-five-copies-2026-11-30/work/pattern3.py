"""pattern3.py: pattern2 + redundant degree bound deg_c(v) <= 16 for all v,c
(valid: the colour-c neighbourhood of v is (3,3,3)-free, so has <=16 vertices)."""
import sys, itertools, json, time
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
exec(open('pattern2.py').read().split('if __name__')[0])

def build3(n,r,s,pinZ=True,hint=None,maxsec=None):
    cls,var,(Q,Z,W),nv,phases=build(n,r,s,pinZ,hint,None)
    top=nv
    lits_by=[[] for _ in range(n*4)]
    for (e,c),v in var.items():
        lits_by[e[0]*4+c].append(v); lits_by[e[1]*4+c].append(v)
    for idx,L in enumerate(lits_by):
        enc=CardEnc.atmost(lits=L, bound=16, top_id=top, encoding=EncType.seqcounter)
        cls.extend(enc.clauses); top=max(top,enc.nv)
    return cls,var,(Q,Z,W),top,phases

if __name__=="__main__":
    a=sys.argv[1:]; n=int(a[0]); r=int(a[1]); s=int(a[2]); rest=a[3:]
    hint=rest[0] if rest and not rest[0].startswith('--') else None
    out=None; maxsec=None
    for i,x in enumerate(rest):
        if x=='--out': out=rest[i+1]
        if x=='--maxsec': maxsec=float(rest[i+1])
    cls,var,(Q,Z,W),nv,phases=build3(n,r,s,True,hint)
    t0=time.time()
    sol=Cadical153(bootstrap_with=cls)
    if phases: sol.set_phases(phases)
    import threading
    box=[None]
    th=threading.Thread(target=lambda: box.__setitem__(0,sol.solve()),daemon=True); th.start()
    th.join(maxsec if maxsec else None)
    if box[0] is None:
        print(f"n={n} r={r} s={s} vars={nv} clauses={len(cls)} RESULT=UNKNOWN(>{maxsec}s)",flush=True); sys.exit(0)
    res=box[0]; el=time.time()-t0
    print(f"n={n} r={r} s={s} vars={nv} clauses={len(cls)} RESULT={'SAT' if res else 'UNSAT'} time={el:.1f}s",flush=True)
    if res:
        m=set(x for x in sol.get_model() if x>0)
        col={e:c for (e,c),v in var.items() if v in m}
        err=verify(n,col,r,s); print("verify:",err or "OK",flush=True)
        if out and not err:
            json.dump({"n":n,"r":r,"s":s,"pinZ":True,"colouring":[[list(e),c] for e,c in sorted(col.items())]},open(out,'w'))
