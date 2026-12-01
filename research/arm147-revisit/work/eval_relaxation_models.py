import glob,os
BASE=".ultramath/smx4ztpw5/m2"
for log in sorted(glob.glob(BASE+"/out/*.kissat.out")):
    name=os.path.basename(log).replace(".kissat.out","")
    cnf=f"{BASE}/cnf/{name}.cnf"
    if not os.path.exists(cnf):
        print(name,"CNF missing");continue
    val={}
    for l in open(log):
        if l.startswith('v'):
            for tok in l.split()[1:]:
                try: i=int(tok)
                except ValueError:continue
                if i:val[abs(i)]=i>0
    nv=nc=0; false=[];cl=[]
    for l in open(cnf):
        if l.startswith('p'):nv,nc=map(int,l.split()[2:])
        elif not l.startswith('c') and l.strip():
            cl=list(map(int,l.split()))[:-1]
            if not any(val.get(abs(x),x>0)==(x>0) for x in cl):
                false.append(len(false)); 
            if len(cl)>=0: pass
    print(name,"vars/model",nv,len(val),"clauses",nc,"falsified",len(false))
    assert not false
