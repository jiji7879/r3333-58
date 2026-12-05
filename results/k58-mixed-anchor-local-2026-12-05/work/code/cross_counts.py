"""All exhaustive counts, with the validated canonical form."""
import itertools as it, json, os, sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,'.')
from kanon import canon, iso
RULE=(0,0,1,1,2,2,2,1,0,2,0,1,0,1,2,0)
TRADE={21,22,28,31,37,38,44,47,88,91,104,107,140,143,188,191}
def k15(kind,n=15):
    M=[[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i+1,n):
            c=RULE[i^j]
            if kind=='T' and (16*i+j) in TRADE and c in (1,2): c=3-c
            M[i][j]=M[j][i]=c
    return M
U=k15('U');T=k15('T')
def allisos(M1,S1,M2,S2):
    n=len(S1); out=[]
    inv1=[tuple(sorted(sum(M1[x][y]==c for y in S1 if y!=x) for c in range(3))) for x in S1]
    inv2=[tuple(sorted(sum(M2[x][y]==c for y in S2 if y!=x) for c in range(3))) for x in S2]
    if sorted(inv1)!=sorted(inv2): return []
    def go(i,img):
        if i==n: out.append(tuple(img)); return
        for j in range(n):
            if j in img or inv2[j]!=inv1[i]: continue
            if all(M2[S2[j]][S2[img[t]]]==M1[S1[i]][S1[t]] for t in range(i)): go(i+1,img+[j])
    go(0,[]); return out
for k in range(4,10):
    PU={}; PT={}
    for S in it.combinations(range(15),k): PU.setdefault(canon(U,S),[]).append(S)
    for S in it.combinations(range(15),k): PT.setdefault(canon(T,S),[]).append(S)
    I=set(PU)&set(PT)
    print('k=%d |Pat(U)|=%d |Pat(T)|=%d |int|=%d  U-subsets common %d/%d  T-subsets common %d/%d'
          %(k,len(PU),len(PT),len(I),sum(len(PU[c]) for c in I),sum(len(v) for v in PU.values()),
            sum(len(PT[c]) for c in I),sum(len(v) for v in PT.values())),flush=True)
PU={}; PT={}
for S in it.combinations(range(15),7): PU.setdefault(canon(U,S),[]).append(S)
for S in it.combinations(range(15),7): PT.setdefault(canon(T,S),[]).append(S)
I=set(PU)&set(PT)
pairs=[(S1,S2) for c in I for S1 in PU[c] for S2 in PT[c]]
print('(S1,S2) matching pairs:',len(pairs),flush=True)
recs=[]; niso=0
for S1,S2 in pairs:
    for sigma in allisos(U,S1,T,S2):
        niso+=1
        S2a=[S2[j] for j in sigma]
        A=[a for a in range(15) if a not in S1]; B=[b for b in range(15) if b not in S2a]
        X={a:tuple(U[a][s] for s in S1) for a in A}
        Y={b:tuple(T[b][s] for s in S2a) for b in B}
        fa={a:0 for a in A}; fb={b:0 for b in B}; Lam={}
        for a in A:
            for b in B:
                L=frozenset(c for c in range(3) for t in range(7) if X[a][t]==c and Y[b][t]==c)
                Lam[(a,b)]=L
                if len(L)==3: fa[a]+=1; fb[b]+=1
        recs.append(dict(S1=S1,S2=S2a,sigma=list(sigma),nfull=sum(fa.values()),
                         mfa=max(fa.values()),mfb=max(fb.values()),
                         Lam=[[a,b,sorted(Lam[(a,b)])] for a in A for b in B]))
print('labelled seeds (S1,S2,sigma):',niso,flush=True)
print('#full distribution:',dict(sorted(Counter(r['nfull'] for r in recs).items())),flush=True)
print('max-a-full distribution:',dict(sorted(Counter(r['mfa'] for r in recs).items())),flush=True)
print('max-b-full distribution:',dict(sorted(Counter(r['mfb'] for r in recs).items())),flush=True)
assert len(pairs) == 137295
assert len(recs) == niso == 157950
assert min(r['nfull'] for r in recs) == 5
assert max(r['nfull'] for r in recs) == 16
assert max(max(r['mfa'], r['mfb']) for r in recs) == 3
# Summary-only by default; explicitly request a JSON export if wanted.
if os.environ.get('WRITE_SEEDS'):
 output = Path(os.environ['WRITE_SEEDS'])
 output.parent.mkdir(parents=True, exist_ok=True)
 with output.open('w') as f:
  json.dump(recs, f)
 print('saved', output, flush=True)
else:
 print('summary-only replay; no large JSON export written', flush=True)
