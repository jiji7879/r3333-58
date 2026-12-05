"""corrected canonical form"""
import itertools as it
def canon(M,S):
    k=len(S); inv=[tuple(sum(M[x][y]==c for y in S if y!=x) for c in range(3)) for x in S]
    g={}
    for i,iv in enumerate(inv): g.setdefault(iv,[]).append(i)
    keys=sorted(g); blocks=[g[kk] for kk in keys]
    best=[None]
    def rec(perm,pos):
        if pos==len(blocks):
            order=list(perm)
            t=tuple(M[S[order[a]]][S[order[b]]] for a in range(k) for b in range(a+1,k))
            if best[0] is None or t<best[0]: best[0]=t
            return
        for p in it.permutations(blocks[pos]):
            ln=len(perm); perm.extend(p); rec(perm,pos+1); del perm[ln:]
    rec([],0); return (tuple(sorted(inv)),best[0])
def iso(M1,S1,M2,S2):
    n=len(S1)
    inv1=[tuple(sorted(sum(M1[x][y]==c for y in S1 if y!=x) for c in range(3))) for x in S1]
    inv2=[tuple(sorted(sum(M2[x][y]==c for y in S2 if y!=x) for c in range(3))) for x in S2]
    if sorted(inv1)!=sorted(inv2): return False
    def go(i,img):
        if i==n: return True
        for j in range(n):
            if j in img or inv2[j]!=inv1[i]: continue
            if all(M2[S2[j]][S2[img[t]]]==M1[S1[i]][S1[t]] for t in range(i)):
                if go(i+1,img+[j]): return True
        return False
    return go(0,[])
