import concurrent.futures,csv,hashlib,json,os,subprocess,time
BASE='.ultramath/smx57vvk2/m3/work'
OUT='research/c-evidence-revisit/work/gap4pilot'
os.makedirs(OUT,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()
rows=list(csv.DictReader(open(BASE+'/receipts.tsv'),delimiter='\t'))
# The extra dense-cost measurement repeats one ID but is not a second pilot row.
rows=[r for r in rows if r['verdict']=='UNSAT_VERIFIED']
assert len(rows)==10 and len({r['row'] for r in rows})==10
def one(r):
 rid=r['row'];out={"row":rid};dense=f'{OUT}/{rid}.dense.cnf';units=f'{OUT}/{rid}.units.cnf';proof=f'{OUT}/{rid}.drat'
 with open(dense+'.log','w') as log:subprocess.run(['python3','tools/pb/balance.py',rid,dense,'--dense'],check=True,stdout=log,stderr=subprocess.STDOUT)
 source=list(open(dense));header=source[0].split();clauses=[]
 for line in source[1:]:
  c=list(map(int,line.split()[:-1]))
  if all(abs(x)<=6612 for x in c):clauses.append(c)
 with open(units,'w') as g:
  g.write(f'p cnf {header[2]} {len(clauses)}\n');g.writelines(' '.join(map(str,c))+' 0\n' for c in clauses)
 member=BASE+'/cnf/'+rid+'.units.cnf'
 out.update(vars=int(header[2]),clauses=len(clauses),sha=sha(units),member_sha_match=sha(units)==sha(member),
            recorded_sha_match=sha(units)==r['units_sha'],file_identical=open(units,'rb').read()==open(member,'rb').read())
 t=time.time();p=subprocess.run(['.scratch/satcheck/bin/kissat','-q','--time=120',units,proof],capture_output=True,text=True)
 out['solve_wall']=round(time.time()-t,2);out['rc']=p.returncode
 if p.returncode==20:
  q=subprocess.run(['.scratch/satcheck/bin/drat-trim',units,proof],capture_output=True,text=True)
  txt=q.stdout+q.stderr;open(f'{OUT}/{rid}.trim.log','w').write(txt)
  out.update(drat_verified='s VERIFIED' in txt,proof_bytes=os.path.getsize(proof),
             proof_sha_match=sha(proof)==r['drat_sha'],proof_bytes_match=os.path.getsize(proof)==int(r['proof_bytes']),
             notes=[l.strip() for l in txt.splitlines() if any(z in l for z in ('VERIFIED','clauses in core','RAT lemmas'))])
 os.remove(proof)
 for path in (dense,units):os.remove(path)
 json.dump(out,open(f'{OUT}/{rid}.json','w'),indent=1);print(json.dumps(out),flush=True);return out
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rs=list(ex.map(one,rows))
ok=all(r['rc']==20 and r['member_sha_match'] and r['recorded_sha_match'] and r['file_identical'] and
       r.get('drat_verified') and r.get('proof_sha_match') and r.get('proof_bytes_match') for r in rs)
print('DONE',len(rs),ok)
json.dump({'n':len(rs),'all_verified':ok},open(OUT+'/summary.json','w'))
assert ok
