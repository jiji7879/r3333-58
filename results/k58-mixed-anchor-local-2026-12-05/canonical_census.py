import itertools as it, numpy as np, time
RULE=(0,0,1,1,2,2,2,1,0,2,0,1,0,1,2,0)
TRADE={21,22,28,31,37,38,44,47,88,91,104,107,140,143,188,191}
P=np.array(list(it.permutations(range(7))),dtype=np.int64)
E=np.array(list(it.combinations(range(7),2)),dtype=np.int64)
SHIFT=(1 << (2*np.arange(21))).astype(np.int64)
COLOUR_PERMS=np.array(list(it.permutations(range(3))),dtype=np.int64)
def k15(T):
 M=[[None]*15 for _ in range(15)]
 for i,j in it.combinations(range(15),2):
  c=RULE[i^j]
  if T and 16*i+j in TRADE and c in (1,2):c=3-c
  M[i][j]=M[j][i]=c
 return M
def canon(M,S):
 A=np.array([[0 if i==j else M[S[i]][S[j]] for j in range(7)] for i in range(7)],dtype=np.int64)
 cols=A[P[:,E[:,0]],P[:,E[:,1]]]
 return min(int((sigma[cols]*SHIFT).sum(1).min()) for sigma in COLOUR_PERMS)
def main():
 out={};start=time.monotonic()
 for T in (False,True):
  M=k15(T);vals={}
  for S in it.combinations(range(15),7):vals.setdefault(canon(M,S),S)
  out[T]=vals;print('T15' if T else 'U15',len(vals),flush=True)
 common=set(out[False])&set(out[True])
 print('common',len(common),'U-only',len(out[False])-len(common),'T-only',len(out[True])-len(common),'seconds',time.monotonic()-start,flush=True)
 assert (len(out[False]),len(out[True]),len(common))==(17,61,15)
 print('Literal relabelled/palette-normalised counts agree with m6 canon_lib',flush=True)
if __name__=='__main__':main()
