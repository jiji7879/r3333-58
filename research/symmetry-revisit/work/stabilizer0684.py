import itertools,json,hashlib
N=58
def lit(u,v,c):
 if u>v:u,v=v,u
 i=u*(2*N-u-1)//2+(v-u-1)
 return 4*i+1+c
edge={lit(a,b,c):(a,b,c) for a,b in itertools.combinations(range(N),2) for c in range(4)}
U=set(json.load(open('research/symmetry-revisit/work/row0684/signed_units.json')))
def perm_for(u,v):
 def tr(x):return v if x==u else u if x==v else x
 return tr
def map_clause(c,tr):
 out=[]
 for x in c:
  a,b,col=edge[abs(x)];a,b=tr(a),tr(b)
  out.append((1 if x>0 else -1)*lit(min(a,b),max(a,b),col))
 return tuple(sorted(out))
twins=[]
for u,v in itertools.combinations(range(N),2):
 tr=perm_for(u,v)
 if {map_clause([x],tr)[0] for x in U}==U:twins.append((u,v))
# Actual whole-formula verification for the first disjoint matching.
matching=[];used=set()
for u,v in twins:
 if u not in used and v not in used:
  matching.append((u,v));used|={u,v}
clauses=[]
for line in open('research/symmetry-revisit/work/row0684/physical.cnf'):
 if line[0] in 'cp':continue
 clauses.append(tuple(sorted(map(int,line.split()[:-1]))))
S=set(clauses)
invariance=[]
for u,v in matching:
 tr=perm_for(u,v);ok=all(tuple(sorted(map_clause(c,tr))) in S for c in clauses)
 invariance.append([u,v,ok])
print('signed-unit-preserving transpositions',len(twins),'disjoint matching',len(matching))
print('matching',matching)
print('whole physical formula invariant under every chosen transposition',invariance)
assert invariance and all(x[2] for x in invariance)
# The cell inventory independently identifies any larger complete symmetric parts.
parent=list(range(N))
def find(x):
 while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
 return x
for u,v in twins:parent[find(u)]=find(v)
cells={}
for x in range(N):cells.setdefault(find(x),[]).append(x)
print('cells',[tuple(c) for c in cells.values() if len(c)>1])
