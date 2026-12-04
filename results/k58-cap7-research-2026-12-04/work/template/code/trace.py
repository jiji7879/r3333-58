"""Trace the failure reason of every placement of every forbidden chart triple."""
import sys, itertools, collections
sys.path.insert(0,'.')
from common import load_types, maps
T=load_types()

def propagate(n,D):
    single=(1,2,4,8); q=[(i,j) for i in range(n) for j in range(i+1,n) if D[i][j] in single]
    while q:
        i,j=q.pop(); c=D[i][j]; Di=D[i]; Dj=D[j]
        for w in range(n):
            if w==i or w==j: continue
            if Di[w]==c:
                d=Dj[w]
                if d&c:
                    d&=~c
                    if d==0: return False
                    Dj[w]=d; D[w][j]=d
                    if d in single: q.append((min(j,w),max(j,w)))
            elif Dj[w]==c:
                d=Di[w]
                if d&c:
                    d&=~c
                    if d==0: return False
                    Di[w]=d; D[w][i]=d
                    if d in single: q.append((min(i,w),max(i,w)))
    return True

def placement(A,B,C,m1,m2,m3,reason):
    idA={}; 
    n=5
    idA={x:n+i for i,x in enumerate(range(13))}; n+=13
    idB={y:None for y in range(13)}
    for x,y in m1.items(): idB[y]=idA[x]
    for y in range(13):
        if idB[y] is None: idB[y]=n; n+=1
    idC={z:None for z in range(13)}
    for x,z in m2.items(): idC[z]=idA[x]
    d3,im3=m3
    for y,z in zip(d3,im3):
        if idC[z] is None: idC[z]=idB[y]
        elif idC[z]!=idB[y]: reason['pairmap_conflict']+=1; return False
    for z in range(13):
        if idC[z] is None: idC[z]=n; n+=1
    ids=(idA,idB,idC)
    for I in ids:
        if len(set(I.values()))!=13: reason['inj']+=1; return False
    sa,sb,sc=(set(I.values()) for I in ids)
    if len(sa&sb)!=5 or len(sa&sc)!=5 or len(sb&sc)!=5: reason['pairint']+=1; return False
    if len(sa&sb&sc)>2: reason['tripleint']+=1; return False
    FULL=15
    D=[[FULL]*n for _ in range(n)]
    def setd(i,j,m):
        d=D[i][j]&m
        if d==0: return False
        D[i][j]=D[j][i]=d; return True
    if not setd(0,1,1): reason['dom_uv']+=1; return False
    for h in (2,3,4):
        if not (setd(0,h,8) and setd(1,h,8)): reason['dom_centre']+=1; return False
    for h,k in ((2,3),(2,4),(3,4)):
        if not setd(h,k,7): reason['dom_marks']+=1; return False
    for p in range(5,n):
        if not (setd(0,p,7) and setd(1,p,7)): reason['dom_centre_site']+=1; return False
    lab_of={}
    for h,(ch,I) in enumerate(zip((A,B,C),ids)):
        lab,E=ch
        S=set(I.values())
        for p in range(5,n):
            if not setd(2+h,p, 8 if p in S else 7): reason['dom_chart_vs_site']+=1; return False
        for x in range(13):
            p=I[x]
            if lab_of.setdefault(p,lab[x])!=lab[x]: reason['label_conflict']+=1; return False
            if not setd(0,p,1<<lab[x][0]): reason['dom_label0']+=1; return False
            if not setd(1,p,1<<lab[x][1]): reason['dom_label1']+=1; return False
            for y in range(x+1,13):
                if not setd(p,I[y],1<<E[x][y]): reason['dom_internal']+=1; return False
    cnt=collections.Counter()
    for p,l in lab_of.items():
        if l[0]!=l[1]:
            cnt[l]+=1
            if cnt[l]>5: reason['capacity']+=1; return False
    if not propagate(n,D): reason['propagate']+=1; return False
    reason['survives']+=1
    return True

def test_triple(a,b,c,verbose=False):
    A,B,C=T[a],T[b],T[c]
    mab=maps(a,b); mac=maps(a,c); mbc=maps(b,c)
    reason=collections.Counter(); placements=0
    nb=len(mbc)
    bdom=[0]*nb; cran=[0]*nb; bmap=[None]*nb
    for k,(d,im) in enumerate(mbc):
        x=0;y=0
        for xx,yy in zip(d,im): x|=1<<xx; y|=1<<yy
        bdom[k]=x; cran[k]=y; bmap[k]=dict(zip(d,im))
    ac_info=[(set(d),dict(zip(d,im)),sum(1<<y for y in im)) for d,im in mac]
    for d1,im1 in mab:
        m1=dict(zip(d1,im1)); imgab=sum(1<<y for y in im1)
        for sd2,m2,imgac in ac_info:
            Tset=[x for x in d1 if x in sd2]
            if len(Tset)>2: continue
            Fb=0;Fc=0
            for x in Tset: Fb|=1<<m1[x]; Fc|=1<<m2[x]
            for k in range(nb):
                if (bdom[k]&imgab)!=Fb or (cran[k]&imgac)!=Fc: continue
                bm=bmap[k]
                if any(bm[m1[x]]!=m2[x] for x in Tset): continue
                placements+=1
                placement(A,B,C,m1,m2,mbc[k],reason)
    return placements, reason

if __name__=='__main__':
    rows=[tuple(map(int,l.split())) for l in open('../kit/data/full_triples.tsv') if l.strip()]
    forb=[r[:3] for r in rows if r[3]==0]
    # symmetry: use only representatives to save time; take all with a<=b<=c but dedupe by (swap 1,2 palette) mapping
    # palette swap sigma: colours 1<->2 on labels and internal edges. Types come in pairs; find the map.
    # For now just run all 982.
    agg=collections.Counter(); det=[]
    for i,(a,b,c) in enumerate(forb):
        p,r=test_triple(a,b,c)
        agg[p]+=1
        det.append(((a,b,c),p,dict(r)))
        if i%100==0: print(i,flush=True)
    print("placements distribution",sorted(agg.items()))
    import json
    json.dump([[list(t),p,r] for t,p,r in det],open('forb_reasons.json','w'))
    # summarize reasons
    rc=collections.Counter()
    for t,p,r in det:
        for k,v in r.items(): rc[k]+=1
    print("reason occurrences (per triple):",rc.most_common())
    print("triples killed purely by capacity:",sum(1 for t,p,r in det if set(r)=={'capacity'}))
    print("triples killed purely by label_conflict:",sum(1 for t,p,r in det if set(r)=={'label_conflict'}))
