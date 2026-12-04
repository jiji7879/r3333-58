"""Certified tables for the template layer. Run from code/: python3 verify.py > out/tables.txt"""
import sys, itertools, collections
sys.path.insert(0,'.')
from common import load_types
T=load_types()

def trades(lab,E):
    n=15
    def col(i,j):
        if i>j: i,j=j,i
        if i==0 and j==1: return 0
        if i==0: return lab[j-2][0]
        if i==1: return lab[j-2][1]
        return E[i-2][j-2]
    s=set()
    for cyc in itertools.combinations(range(n),4):
        a,b,c,d=cyc
        for x,y,z,w in ((a,b,c,d),(a,b,d,c),(a,c,b,d)):
            e=(col(x,y),col(y,z),col(z,w),col(w,x))
            if len(set(e))==1 and col(x,z)!=col(y,w):
                s.add((frozenset((x,y,z,w)),e[0]))
    return s

print("=== chart types: label profile, trade count, trades through uv ===")
prof=collections.OrderedDict()
for t,(lab,E) in enumerate(T):
    pr=tuple(sorted(collections.Counter(lab).items()))
    tr=trades(lab,E)
    tuv=sum(1 for (vs,beta) in tr if 0 in vs and 1 in vs)
    prof.setdefault(pr,[]).append(t)
    print(f"type {t:2d} {'U' if t<8 else 'T'}  trades={len(tr):2d}  through_uv={tuv}  profile={dict(sorted(collections.Counter(lab).items()))}")

print()
print("=== Lemma 3: the 8 label profiles, each realised by U and by T charts ===")
for i,(pr,ts) in enumerate(prof.items()):
    U=[t for t in ts if t<8]; TT=[t for t in ts if t>=8]
    print(f"profile {i}: U types {U}  T types {TT}  multiset {dict(sorted(pr))}")
print("number of distinct profiles:", len(prof))
print("profiles containing a (0,0) label:", sum(1 for pr in prof if (0,0) in dict(pr)))

print()
print("=== label multiplicity ranges over all 44 types ===")
for lab_pair in [(0,0),(0,1),(0,2),(1,0),(1,1),(1,2),(2,0),(2,1),(2,2)]:
    vals=set()
    for t,(lab,E) in enumerate(T):
        vals.add(collections.Counter(lab).get(lab_pair,0))
    print(lab_pair, sorted(vals))

print()
print("=== Theorem B: trade count by provenance ===")
Uc=collections.Counter(); Tc=collections.Counter()
for t,(lab,E) in enumerate(T):
    c=len(trades(lab,E))
    (Uc if t<8 else Tc)[c]+=1
print("U provenance trade counts:",dict(Uc))
print("T provenance trade counts:",dict(Tc))

print()
print("=== kind pattern table of the 15180 unordered triples (data/full_triples.tsv) ===")
rows=[tuple(map(int,l.split())) for l in open('../kit/data/full_triples.tsv') if l.strip()]
pat=collections.Counter(); forb=collections.Counter()
for a,b,c,f in rows:
    k=tuple(sorted(('U' if x<8 else 'T') for x in (a,b,c)))
    pat[k]+=1
    if f==0: forb[k]+=1
for k in sorted(pat): print(k,"total",pat[k],"forbidden",forb[k])
print("total forbidden:",sum(forb.values()))
