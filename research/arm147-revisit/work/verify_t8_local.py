import hashlib,json,os,subprocess,sys,time
M3=".ultramath/smx51xxba/m3"
sys.path.insert(0,M3+"/tools")
import enc
OUT="research/arm147-revisit/work/t8check"
os.makedirs(OUT,exist_ok=True)
W=json.load(open(".ultramath/smx4ztpw5/m3/wit/MODEL_Tminus_14_k7.json"))["words"]
DRAT=".scratch/satcheck/bin/drat-trim"
def sha(p):return hashlib.sha256(open(p,"rb").read()).hexdigest()
def run(tag,pins,expected,proofrel):
 C,N,pool=enc.build("k15_template_Tminus_aut2_m4.col",[14,8],xt=True,extra=False)
 for x in pins:
  for a,f in enumerate(W[x]):C.append([pool.id(("c",x,a,f))])
 cnf=f"{OUT}/{tag}.cnf";C.to_file(cnf);h=sha(cnf);mh=sha(M3+"/cnf/"+tag+".cnf")
 t=time.time();p=subprocess.run([DRAT,cnf,M3+"/out/"+proofrel],capture_output=True,text=True)
 text=p.stdout+p.stderr;open(f"{OUT}/{tag}.trim.log","w").write(text)
 r={"tag":tag,"hash_expected":(expected is None or h==expected),"member_cnf_match":h==mh,"verified":"s VERIFIED" in text,
    "seconds":round(time.time()-t,2),"notes":[l.strip() for l in text.splitlines() if any(z in l for z in ("VERIFIED","clauses in core","RAT lemmas"))]}
 json.dump(r,open(f"{OUT}/{tag}.json","w"),indent=1);print(json.dumps(r),flush=True)
 os.remove(cnf);return r
rs=[run("pin21_T_14_8",range(21),"c05ebcefc5a9f20b97a4e83963509b2ed21c4e7586ab3e9bb63242be29a923e0","proof_pin21.drat")]
for j in range(14):
 rs.append(run(f"swapB{j}_T_14_8",[x for x in range(21) if x!=j],None,f"proof_swapB{j}.drat"))
ok=all(r["verified"] and r["member_cnf_match"] and r["hash_expected"] for r in rs)
print("DONE",len(rs),ok)
assert ok
