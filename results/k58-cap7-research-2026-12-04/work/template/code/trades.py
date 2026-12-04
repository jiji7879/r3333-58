"""Trade invariant: monochromatic 4-cycles with differently coloured diagonals, per chart type."""
import sys, itertools, collections
sys.path.insert(0,'.')
from common import load_types
T=load_types()
def trades(lab,E):
    """4-cycles among the 15 chart vertices (2 centres u=0,v=1 + 13 sites p=2..14).
       vertices 0,1 carry uv-colour 0; lab[p]= (col(u,p),col(v,p)); E = colours among sites."""
    n=15
    def col(i,j):
        if i>j: i,j=j,i
        if i==0 and j==1: return 0
        if i==0: return lab[j-2][0]
        if i==1: return lab[j-2][1]
        return E[i-2][j-2]
    out=[]
    for cyc in itertools.combinations(range(n),4):
        a,b,c,d=cyc
        for order in ((a,b,c,d),(a,b,d,c),(a,c,b,d)):
            x,y,z,w=order
            e=[col(x,y),col(y,z),col(z,w),col(w,x)]
            if len(set(e))==1:
                d1,d2=col(x,z),col(y,w)
                if d1!=d2:
                    out.append((x,y,z,w,e[0],d1,d2))
    return out
res=[]
for t,(lab,E) in enumerate(T):
    tr=trades(lab,E)
    # dedupe (each 4-cycle with 4 same-colour edges has 2 diagonals; the cycle has 4 rotations/2 directions)
    s=set()
    for (x,y,z,w,c,d1,d2) in tr:
        s.add((frozenset((x,y,z,w)),c,frozenset(((x,z),(y,w)))))
    res.append(len(s))
    print(t,"U" if t<8 else "T","#iso trades",len(s),"#through uv",sum(1 for k in s if 0 in k[0] and 1 in k[0]))
