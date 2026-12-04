"""Load the 44 chart types and compute 5-site pair maps. Independent of package code."""
import itertools, collections, sys
from functools import lru_cache

def load_types(path='../kit/tools/charts44.txt'):
    L=open(path).read().split('\n')
    n=int(L[0]); out=[]
    for t in range(n):
        v=list(map(int,L[1+t].split()))
        lab=[(x//3,x%3) for x in v[:13]]
        E=[v[13+13*r:13+13*r+13] for r in range(13)]
        for r in range(13): E[r][r]=-1
        out.append((lab,E))
    return out

def pair_maps(A,B):
    la,Ea=A; lb,Eb=B
    res=[]
    dom=[]; img=[]
    def go(start):
        if len(dom)==5:
            res.append((tuple(dom),tuple(img))); return
        for x in range(start,13):
            for y in range(13):
                if y in img or lb[y]!=la[x]: continue
                ok=True
                for t in range(len(dom)):
                    if Eb[img[t]][y]!=Ea[dom[t]][x]: ok=False;break
                if ok:
                    dom.append(x); img.append(y); go(x+1); dom.pop(); img.pop()
    go(0)
    return res

_cache={}
def maps(t1,t2):
    k=(min(t1,t2),max(t1,t2))
    if k not in _cache:
        A=load_types()[t1]; B=load_types()[t2]
        _cache[k]=pair_maps(A,B)
    if t1<=t2: return _cache[k]
    return [(d,im) for (im,d) in _cache[k]]
