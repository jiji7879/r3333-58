
import itertools, time
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical153
# template rule from the user's gluing.py (Tatarevic's U and T; order 15 = first 15 vertices)
DIFFERENCE_COLORS = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = {21, 22, 28, 31, 37, 38, 44, 47, 88, 91, 104, 107, 140, 143, 188, 191}
def template(size, kind):
    def color(u, v):
        rule = DIFFERENCE_COLORS[u ^ v]
        if kind == "T" and 16 * min(u, v) + max(u, v) in TRADE: return (0, 2, 1)[rule]
        return rule
    return [[color(u, v) for v in range(size)] for u in range(size)]
T15={k:template(15,k) for k in "UT"}
PERMS=list(itertools.permutations(range(3)))

class F:
    def __init__(self,n):
        self.n=n; self.pairs=list(itertools.combinations(range(n),2)); self.idx={p:i for i,p in enumerate(self.pairs)}
        self.top=len(self.pairs)*4; self.cl=[]
    def e(self,a,b,c): return self.idx[(a,b) if a<b else (b,a)]*4+c+1
    def new(self): self.top+=1; return self.top
    def base(self):
        for a,b in self.pairs:
            self.cl.append([self.e(a,b,c) for c in range(4)])
            self.cl+=[[-self.e(a,b,c1),-self.e(a,b,c2)] for c1,c2 in itertools.combinations(range(4),2)]
        for a,b,c in itertools.combinations(range(self.n),3):
            for k in range(4): self.cl.append([-self.e(a,b,k),-self.e(a,c,k),-self.e(b,c,k)])
    def card(self,lits,lo=None,hi=None):
        if hi is not None and hi<len(lits):
            x=CardEnc.atmost(lits,bound=hi,top_id=self.top,encoding=EncType.seqcounter); self.top=max(self.top,x.nv); self.cl.extend(x.clauses)
        if lo is not None and lo>0:
            x=CardEnc.atleast(lits,bound=lo,top_id=self.top,encoding=EncType.seqcounter); self.top=max(self.top,x.nv); self.cl.extend(x.clauses)
    def witness(self,a,cands,red=0,others=(1,2,3)):
        """N_red(a) (15 vertices among cands) is a copy of U15 or T15 under some colour permutation."""
        sel={(k,pi):self.new() for k in "UT" for pi in range(6)}
        self.cl.append(list(sel.values())); self.cl+=[[-x,-y] for x,y in itertools.combinations(sel.values(),2)]
        tc={(i,j,c):self.new() for i,j in itertools.combinations(range(15),2) for c in range(3)}
        for (k,pi),s in sel.items():
            for i,j in itertools.combinations(range(15),2): self.cl.append([-s,tc[i,j,PERMS[pi][T15[k][i][j]]]])
        for i,j in itertools.combinations(range(15),2):
            self.cl+=[[-tc[i,j,c1],-tc[i,j,c2]] for c1,c2 in itertools.combinations(range(3),2)]
        y={(v,i):self.new() for v in cands for i in range(15)}
        for v in cands:
            r=self.e(a,v,red)
            for i in range(15): self.cl.append([-y[v,i],r])
            self.cl.append([-r]+[y[v,i] for i in range(15)])
            self.cl+=[[-y[v,i],-y[v,j]] for i,j in itertools.combinations(range(15),2)]
        for i in range(15):
            self.cl.append([y[v,i] for v in cands])
            self.cl+=[[-y[v,i],-y[w,i]] for v,w in itertools.combinations(cands,2)]
        for i,j in itertools.combinations(range(15),2):
            for v in cands:
                for w in cands:
                    if v==w: continue
                    for c in range(3): self.cl.append([-y[v,i],-y[w,j],-tc[i,j,c],self.e(v,w,others[c])])
        return sel
