"""ERRATA-mandated over-constraint test: pin a verified witness's own words into the
encoder's instance at its own rung.  If the instance is SAT the encoder does not
exclude a model of the definition; a UNSAT here would mean the encoder contradicts
the definition."""
import json, subprocess, time, enc
K="/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/.scratch/satcheck/bin/kissat"
T={'T':'k15_template_Tminus_aut2_m4.col','U':'k15_template_Uminus_aut10_m4.col'}
bad=0
for tag,templ in T.items():
    for k in range(1,7):
        W=json.load(open(f'wit/{tag}minus_14,{k}.json'))['words']
        C,N,pool=enc.build(templ,[14,k],xt=True,fix=W,extra=True,out='cnf/pinwit.cnf')
        p=subprocess.run([K,'cnf/pinwit.cnf'],capture_output=True,text=True,timeout=300)
        ok = p.returncode==10
        bad += 0 if ok else 1
        print(f"{tag} k={k}: pin the witness's own {N} words into the FULL instance (with E5,E6,K,E2,E3,E4) -> {'SAT' if ok else 'UNSAT!!'} {len(C.clauses)} clauses")
print("over-constrained count:", bad)
