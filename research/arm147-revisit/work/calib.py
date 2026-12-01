import json, subprocess, time, enc
K="/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/.scratch/satcheck/bin/kissat"
for tag in ("T","U"):
    templ={'T':'k15_template_Tminus_aut2_m4.col','U':'k15_template_Uminus_aut10_m4.col'}[tag]
    for k0 in range(1,7):
        d=json.load(open(f'armset_{tag}_{k0}.json')); B,S=d['B'],d['S']
        out=f'cnf/calib_{tag}_{k0}.cnf'
        C,N,pool=enc.build(templ,[14,k0],xt=True,fix=B,restrict={1:S},out=out)
        t0=time.time()
        p=subprocess.run([K,out],capture_output=True,text=True,timeout=400)
        s=[l for l in p.stdout.splitlines() if l.startswith('s ')]
        print(f"calib {tag} arm k0={k0} |S|={len(S)} cl={len(C.clauses)} -> {s} {time.time()-t0:.0f}s", flush=True)
