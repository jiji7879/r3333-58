import collections,glob,os
BASE='.ultramath/smx54v3b8/m4/work/'
def readmultiset(path):
 out=[]
 for l in open(path):
  if l[0] in 'cp':continue
  out.append(tuple(sorted(map(int,l.split()[:-1]))))
 return collections.Counter(out)
for path in sorted(glob.glob(BASE+'*.shuf.cnf'))+sorted(glob.glob(BASE+'*.litshuf.cnf')):
 original=path.replace('.shuf.cnf','.units.cnf').replace('.litshuf.cnf','.units.cnf')
 assert readmultiset(path)==readmultiset(original)
 print('same clause multiset',os.path.basename(path))
for path in sorted(glob.glob(BASE+'*.dup20.cnf')):
 original=path.replace('.dup20.cnf','.units.cnf')
 assert set(readmultiset(path))==set(readmultiset(original))
 print('same deduplicated formula',os.path.basename(path))
