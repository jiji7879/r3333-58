import itertools, json
n=16
K=set(itertools.combinations(range(n),2))
D=json.load(open('decomp16.json'))
gi,G2=D[0]
G2={tuple(e) for e in G2}
# read class1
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
graphs=read_g6('tf5_16.g6'); G1=graphs[gi]
G1={tuple(sorted(e)) for e in [(i,j) for i in range(n) for j in range(n) if j in G1[i]]}
G2={tuple(sorted(e)) for e in G2}
G3=K-G1-G2
print("sizes", len(G1), len(G2), len(G3), "cover", len(G1|G2|G3))
for name,G in (("G1",G1),("G2",G2),("G3",G3)):
    deg=[sum(1 for e in G if v in e) for v in range(n)]
    tri=sum(1 for (a,b,c) in itertools.combinations(range(n),3) if (a,b) in G and (a,c) in G and (b,c) in G)
    # common neighbours for non-adjacent pairs
    nb=[set() for _ in range(n)]
    for (a,b) in G: nb[a].add(b); nb[b].add(a)
    mus=set()
    for a in range(n):
        for b in range(a+1,n):
            if b not in nb[a]: mus.add(len(nb[a]&nb[b]))
    # independence number by brute force
    best=0
    for r in range(n,0,-1):
        if r<=best: break
        for S in itertools.combinations(range(n),r):
            if not any((a,b) in G for a,b in itertools.combinations(S,2)):
                best=r; break
    print(name,"deg set",set(deg),"triangles",tri,"mu values",mus,"alpha",best,"edges",len(G))
