import itertools, sys
from pysat.solvers import Cadical153

def read_g6(path):
    out=[]
    for line in open(path):
        line=line.strip()
        if not line: continue
        data=[ord(c)-63 for c in line]
        n=data[0]
        bits=[]
        for b in data[1:]:
            for k in range(5,-1,-1): bits.append((b>>k)&1)
        adj=[set() for _ in range(n)]
        idx=0
        for j in range(1,n):
            for i in range(j):
                if bits[idx]:
                    adj[i].add(j); adj[j].add(i)
                idx+=1
        out.append(adj)
    return out

def edges(adj):
    n=len(adj); return [(i,j) for j in range(n) for i in range(j) if j in adj[i]]

def triangles(adj):
    n=len(adj); out=[]
    for a in range(n):
        for b in adj[a]:
            if b<=a: continue
            for c in adj[a]&adj[b]:
                if c>b: out.append((a,b,c))
    return out

graphs=read_g6('tf5_16.g6')
n=16
K=set(itertools.combinations(range(n),2))
sols=[]; nontriv=[]
for gi,G in enumerate(graphs):
    E=edges(G); Es=set(E)
    H=K-Es
    if len(H)!=80: continue
    Hl=sorted(H); var={e:i+1 for i,e in enumerate(Hl)}
    adjH=[set() for _ in range(n)]
    for (i,j) in Hl: adjH[i].add(j); adjH[j].add(i)
    tri=triangles(adjH)
    cl=[]
    # triangle-free for part2 (x=1 means in part G2)
    for (a,b,c) in tri:
        cl.append([-var[(a,b)],-var[(a,c)],-var[(b,c)]])
        cl.append([var[(a,b)],var[(a,c)],var[(b,c)]])
    # degree 5 in each part: use cardinality via pairwise sequential encoding -> use pysat
    from pysat.card import CardEnc, EncType
    lits_by_v=[[] for _ in range(n)]
    for (i,j) in Hl: lits_by_v[i].append(var[(i,j)]); lits_by_v[j].append(var[(i,j)])
    top=max(var.values())
    extra=[]
    for v in range(n):
        enc=CardEnc.equals(lits=lits_by_v[v], bound=5, top_id=top, encoding=EncType.seqcounter)
        extra.append(enc); top=max(top, enc.nv)
    cls=list(cl)
    for enc in extra: cls.extend(enc.clauses)
    with Cadical153(bootstrap_with=cls) as s:
        r=s.solve()
        if r:
            m=s.get_model(); ps=set(x for x in m if x>0)
            G2=[e for e in Hl if var[e] in ps]
            nontriv.append((gi,G2))
            # record
            sols.append((gi,G2))
print("graphs tested", len(graphs), "decompositions found (per G1)", len(sols))
import json
json.dump([[gi,[list(e) for e in G2]] for gi,G2 in sols], open('decomp16.json','w'))
