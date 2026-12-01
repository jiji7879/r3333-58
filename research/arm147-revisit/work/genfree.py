"""Free n of the fourteen arm words: pin 14-n of them, put every free slot (the n arm
slots and the 7 short-arm slots) on the exact domain S = words pair-rule compatible
with the 14-n pinned arm words.  One instance covers every arm word set agreeing with
the pinned ones.  SAT would mean (14,7)+XT is SAT."""
import json, subprocess, sys, time, enc, pairsearch as P
K="/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/.scratch/satcheck/bin/kissat"
tag, k0, nfree, cap = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
SORT = len(sys.argv) > 5 and sys.argv[5] == 'sort'
templ={'T':'k15_template_Tminus_aut2_m4.col','U':'k15_template_Uminus_aut10_m4.col'}[tag]
B=json.load(open(f'armset_{tag}_{k0}.json'))['B']
npin=14-nfree
perm=list(range(14))[:npin]+list(range(14))[npin:]   # free slots are nfree..13, but we want them LAST
perm=list(range(14))[:npin]+list(range(npin,14))     # free arm slots end up at 14-nfree..13
keep=[B[i] for i in perm[:npin]]
Tm=P.load(P.ART+templ); WORDS=P.build_words(Tm)
def compat(w,b): return any(all(not (w[a]==f and b[a]==f) for a in range(15)) for f in range(4))
S=[w for w in WORDS if all(compat(w,b) for b in keep)]
print(f"{tag} k0={k0} nfree={nfree} pinned={npin}: |S|={len(S)}", flush=True)
rs={x:S for x in range(npin,21)}
out=f"cnf/free{nfree}{'_s' if SORT else ''}_{tag}_{k0}.cnf"
sb=[(npin,14),(14,21)] if SORT else None
C,N,pool=enc.build(templ,[14,7],xt=True,fix=keep,restrict_slots=rs,out=out,sort_blocks=sb)
print(f"  vars={C.nv} clauses={len(C.clauses)}", flush=True)
t0=time.time()
try:
    p=subprocess.run([K,out],capture_output=True,text=True,timeout=cap)
    s=[l for l in p.stdout.splitlines() if l.startswith('s ')]
    open(f"log/free{nfree}{'_s' if SORT else ''}_{tag}_{k0}.log",'w').write(p.stdout)
except subprocess.TimeoutExpired as e:
    so=(e.stdout or '');  so=so.decode() if isinstance(so,bytes) else so
    open(f"log/free{nfree}{'_s' if SORT else ''}_{tag}_{k0}.log",'w').write(so); s=[f's UNKNOWN (cap {cap}s)']
print(f"  -> {s} {time.time()-t0:.0f}s", flush=True)
