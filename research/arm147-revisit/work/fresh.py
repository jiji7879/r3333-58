"""Generate fresh (14,6)+XT models with different seeds, then test each model's
14-arm words for a (14,7) completion over the exact compatible domain."""
import json, subprocess, time, sys, enc, pairsearch as P
K="/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/.scratch/satcheck/bin/kissat"
tag=sys.argv[1]; seeds=[int(x) for x in sys.argv[2].split(',')]; cap=int(sys.argv[3])
templ={'T':'k15_template_Tminus_aut2_m4.col','U':'k15_template_Uminus_aut10_m4.col'}[tag]
Tm=P.load(P.ART+templ); WORDS=P.build_words(Tm)
INST={'T':'cnf/A_T_14_6.cnf','U':'cnf/A_U_14_6.cnf'}[tag]
def compat(w,b): return any(all(not (w[a]==f and b[a]==f) for a in range(15)) for f in range(4))
for sd in seeds:
    t0=time.time()
    p=subprocess.run([K,'--seed=%d'%sd,INST],capture_output=True,text=True,timeout=300)
    so=p.stdout
    val={}
    for line in so.splitlines():
        if not line.startswith('v'): continue
        for tok in line.split()[1:]:
            try: l=int(tok)
            except ValueError: continue
            if l: val[abs(l)]=l>0
    if p.returncode!=10:
        print(f"{tag} seed={sd}: no model ({p.returncode})"); continue
    C,N,pool=enc.build(templ,[14,6],xt=True,out=None)
    word=[[next(f for f in range(4) if val[pool.id(('c',x,a,f))]) for a in range(15)] for x in range(N)]
    # sanity: coverage profile
    prof=sorted(sum(1 for x in range(14) if word[x][a]==0) for a in range(15))
    S=[w for w in WORDS if all(compat(w,b) for b in word[:14])]
    print(f"{tag} seed={sd}: model in {time.time()-t0:.0f}s profile{prof==[4]*5+[5]*10} |S|={len(S)}", flush=True)
    json.dump({'B':word[:14],'S':[[int(v) for v in w] for w in S]}, open(f'armset_fresh_{tag}_{sd}.json','w'))
    t1=time.time()
    out=f'cnf/fresh_{tag}_{sd}_14_7.cnf'
    C2,N2,pool2=enc.build(templ,[14,7],xt=True,fix=word[:14],restrict={1:S},out=out)
    try:
        q=subprocess.run([K,out],capture_output=True,text=True,timeout=cap)
        s=[l for l in q.stdout.splitlines() if l.startswith('s ')]
    except subprocess.TimeoutExpired:
        s=['s UNKNOWN (cap)']
    print(f"   (14,7) with these arm words -> {s} {time.time()-t1:.0f}s", flush=True)
