"""Coordinator recomputation of localized arm overlap; no member code imported."""
import math,json
from itertools import product,combinations
from fractions import Fraction
C=math.comb
def balanced(n,T):
 q,r=divmod(T,n)
 return r*C(q+1,2)+(n-r)*C(q,2)
def dp(n,T,cap):
 """Exact minimum sum C(k,2) over n independent nonnegative integers k <= cap and sum T."""
 inf=10**9;a=[inf]*(T+1);a[0]=0
 for _ in range(n):
  b=[inf]*(T+1)
  for s,v in enumerate(a):
   for k in range(min(cap,T-s)+1):b[s+k]=min(b[s+k],v+C(k,2))
  a=b
 return a[T]
# All k-vectors, not a probabilistic or boolean guard.
inf=10**9
small=0
for n in range(1,7):
 seen={}
 for ks in product(range(5),repeat=n):
  T=sum(ks);v=sum(C(k,2) for k in ks)
  seen[T]=min(seen.get(T,inf),v);small+=1
 for T,exact in seen.items():assert balanced(n,T)==exact,(n,T,exact,balanced(n,T))
# Exhaustively compare both sides of the double-counting identity on small systems.
systems=0
for n in range(1,5):
 subs=[frozenset(w for w in range(n) if mask>>w&1) for mask in range(1<<n)]
 for m in range(1,4):
  for sets in product(subs,repeat=m):
   lhs=sum(C(sum(w in s for s in sets),2) for w in range(n))
   rhs=sum(len(sets[i]&sets[j]) for i,j in combinations(range(m),2))
   assert lhs==rhs,(n,sets,lhs,rhs)
   systems+=1
rows=[]
for n,m,expected in [(42,4,3),(42,7,4),(42,16,5),(45,5,3),(45,8,4)]:
 T=14*m;exact=dp(n,T,m)
 assert exact==balanced(n,T)
 # If every pair shares <= t-1 vertices outside the arm, Q <= (t-1)C(m,2).
 # The largest certified t has (t-1)C(m,2) < Qmin <= tC(m,2).
 t=next(t for t in range(1,1000) if exact<=t*C(m,2))
 assert (t-1)*C(m,2)<exact<=t*C(m,2)
 assert t==expected,(n,m,t,exact)
 q,r=divmod(T,n);ks=[q+1]*r+[q]*(n-r)
 assert sum(ks)==T and sum(C(k,2) for k in ks)==exact
 # Also check the Cauchy lower bound and that the balanced integer value strengthens it.
 cs=Fraction(T*T,n)-Fraction(T)
 assert Fraction(2*exact)>=cs
 rows.append(dict(n=n,m=m,T=T,Q_minimum=exact,two_Q_Cauchy_lower=str(cs),
                  all_pairs_at_most=t-1,allowed_Q_at_bound=(t-1)*C(m,2),outside_common_at_least=t,total_including_root_at_least=t+1))
rec={'small_count_vectors_enumerated':small,'small_set_systems_enumerated':systems,
     'rows':rows,'sharpness':{'n42,m=3,Qmin':dp(42,42,3),'n45,m=4,Qmin':dp(45,56,4)},
     'scope':'Exact finite arithmetic for five stated sender thresholds; no coloring counterexample or direct RUP shadow constructed.'}
open('.scratch/hard1300-mining-review/smx4dwl25/second-moment.json','w').write(json.dumps(rec,indent=2)+'\n')
print(json.dumps(rec,indent=2))
