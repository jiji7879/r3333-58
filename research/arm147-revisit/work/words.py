import itertools, sys, json
ART="/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo/artifacts/"
def load(p):
    t=open(p).read().split(); n,k=int(t[0]),int(t[1]); v=list(map(int,t[2:2+n*n]))
    return [v[i*n:(i+1)*n] for i in range(n)]
def alpha(Tm,f,n=15):
    # max independent set in colour-f class
    best=0
    # brute force via bitset branching
    nb=[[j for j in range(n) if Tm[i][j]==f] for i in range(n)]
    def rec(cand,cur):
        nonlocal best
        if cur>best: best=cur
        if cur+bin(cand).count('1')<=best: return
        c=cand
        while c:
            i=(c&-c).bit_length()-1
            c&=~(1<<i)
            rec(cand & ~(1<<i) & ~sum(1<<j for j in [] ),cur+1) if False else None
            # proper: restrict cand to non-neighbours of i
            newcand=0
            cc=cand
            while cc:
                j=(cc&-cc).bit_length()-1
                cc&=~(1<<j)
                if j>i and Tm[i][j]!=f: newcand|=1<<j
            rec(newcand,cur+1)
    rec((1<<n)-1,0)
    return best
for name in ("k15_template_Tminus_aut2_m4.col","k15_template_Uminus_aut10_m4.col"):
    Tm=load(ART+name)
    print(name)
    for f in range(3):
        e=sum(1 for i,j in itertools.combinations(range(15),2) if Tm[i][j]==f)
        print("   colour",f,"edges",e,"alpha",alpha(Tm,f))
