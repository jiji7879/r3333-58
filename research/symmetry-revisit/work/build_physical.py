import itertools,json,os,subprocess,sys,hashlib
ROW='0684ba380d0659cb756d081bfd111a1a7be6882ede00458548288370f5048f01'
OUT='research/symmetry-revisit/work/row0684'
os.makedirs(OUT,exist_ok=True)
subprocess.run([sys.executable,'tools/pb/balance.py',ROW,OUT+'/row.cnf','--dense'],check=True,stdout=open(OUT+'/build.log','w'),stderr=subprocess.STDOUT)
units=[];cls=[]
for line in open(OUT+'/row.cnf'):
 if line.startswith('p') or line.startswith('c') or not line.strip():continue
 c=list(map(int,line.split()[:-1]))
 if all(abs(x)<=6612 for x in c):
  cls.append(c)
  if len(c)==1:units.append(c[0])
with open(OUT+'/physical.cnf','w') as g:
 g.write('p cnf 6612 %d\n'%len(cls));g.writelines(' '.join(map(str,c))+' 0\n' for c in cls)
print('row',ROW,'physical clauses',len(cls),'signed units',len(units),'positive',sum(x>0 for x in units),'negative',sum(x<0 for x in units))
print('physical sha256',hashlib.sha256(open(OUT+'/physical.cnf','rb').read()).hexdigest())
json.dump(units,open(OUT+'/signed_units.json','w'))
os.remove(OUT+'/row.cnf')
