"""Enumerate ALL decompositions of complement(G1) into two triangle-free 5-regular
graphs (blocking clauses), then quotient the resulting (3,3,3)-free colourings of
K_16 by S_16 x S_3 with an exact isomorphism test.  Corrects the earlier one-solve-per
-graph script, which could not see a second template class."""
import itertools, json
import networkx as nx
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType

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

def triangles(adj):
    n=len(adj); out=[]
    for a in range(n):
        for b in adj[a]:
            if b<=a: continue
            for c in adj[a]&adj[b]:
                if c>b: out.append((a,b,c))
    return out

n=16; graphs=read_g6('tf5_16.g6'); K=set(itertools.combinations(range(n),2))
solvable=[]; allsols={}
for gi,G in enumerate(graphs):
    E=set(tuple(sorted(e)) for e in [(i,j) for i in range(n) for j in G[i]])
    H=sorted(K-E)
    Hl=sorted(H); var={e:i+1 for i,e in enumerate(Hl)}
    adjH=[set() for _ in range(n)]
    for (i,j) in Hl: adjH[i].add(j); adjH[j].add(i)
    cls=[]
    for (a,b,c) in triangles(adjH):
        cls.append([-var[(a,b)],-var[(a,c)],-var[(b,c)]])
        cls.append([var[(a,b)],var[(a,c)],var[(b,c)]])
    lits_by=[[] for _ in range(n)]
    for (i,j) in Hl: lits_by[i].append(var[(i,j)]); lits_by[j].append(var[(i,j)])
    top=len(Hl); encs=[]
    for v in range(n):
        enc=CardEnc.equals(lits=lits_by[v],bound=5,top_id=top,encoding=EncType.seqcounter)
        encs.append(enc); top=max(top,enc.nv)
    for enc in encs: cls.extend(enc.clauses)
    found=[]
    with Cadical153(bootstrap_with=cls) as s:
        while s.solve():
            m=set(x for x in s.get_model() if x>0)
            G2=[e for e in Hl if var[e] in m]
            found.append(G2)
            s.add_clause([-var[e] for e in G2])
    if found:
        solvable.append((gi,len(found)))
        allsols[gi]=found
print("graphs admitting >=1 split:", solvable)
print("total splits found:", sum(len(v) for v in allsols.values()))

def colouring_graph(gi,G2,perm):
    G1={tuple(sorted(e)) for e in [(i,j) for i in range(n) for j in graphs[gi][i]]}
    G2s={tuple(sorted(e)) for e in G2}
    G3=K-G1-G2s
    col={}
    for e in G1: col[e]=0
    for e in G2s: col[e]=1
    for e in G3: col[e]=2
    Gr=nx.Graph(); Gr.add_nodes_from(range(n))
    for e,c in col.items(): Gr.add_edge(e[0],e[1],c=perm[c])
    return Gr

reps=[]
for gi,sols in allsols.items():
    for G2 in sols:
        for perm in itertools.permutations((0,1,2)):
            reps.append((gi,G2,perm))
groups=[]
for gi,G2,perm in reps:
    Gr=colouring_graph(gi,G2,perm)
    placed=False
    for grp in groups:
        H=grp[1]
        gm=nx.algorithms.isomorphism.GraphMatcher(Gr,H,edge_match=lambda a,b:a['c']==b['c'])
        if gm.is_isomorphic():
            grp[0].append((gi,G2,perm)); placed=True; break
    if not placed: groups.append([[(gi,G2,perm)],Gr])
print("S_16 x S_3 classes:", len(groups))
for grp in groups:
    print("   class size (of", len(reps), "colour-relabelled solutions):", len(grp[0]), " representative graph index", grp[0][0][0])
json.dump({"splits_per_graph":{str(k):len(v) for k,v in allsols.items()},"classes":len(groups),
           "total_splits":sum(len(v) for v in allsols.values())}, open('classes16.json','w'))
