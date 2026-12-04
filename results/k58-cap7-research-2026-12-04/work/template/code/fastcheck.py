"""Two fast checks.
 (1) NO-GO: every triple flagged 0 in data/full_triples.tsv admits a placement that satisfies the whole
     'counting layer' (label-preserving 5-site maps, pairwise site intersections exactly 5, triple
     intersection <=2, every distinct-label class of P has <=5 positions).  Exit at first witness.
 (2) COUNTERMODEL: an explicit placement for an all-T triple flagged 1 (refuting 'pure-T impossible')."""
import sys, itertools, collections
sys.path.insert(0,'.')
from common import load_types, maps
T=load_types()

def counting_layer(A,B,C,m1,m2,m3,return_graph=False):
    """Build the physical placement of the three charts. Return (ok, info)."""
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
        elif idC[z]!=idB[y]: return False,('pairmap',)
    for z in range(13):
        if idC[z] is None: idC[z]=n; n+=1
    ids=(idA,idB,idC)
    for I in ids:
        if len(set(I.values()))!=13: return False,('inj',)
    sa,sb,sc=(set(I.values()) for I in ids)
    if len(sa&sb)!=5 or len(sa&sc)!=5 or len(sb&sc)!=5: return False,('pairint',)
    if len(sa&sb&sc)>2: return False,('tripleint',)
    lab_of={}; cnt=collections.Counter()
    for h,(ch,I) in enumerate(zip((A,B,C),ids)):
        lab,E=ch
        for x in range(13):
            p=I[x]
            if lab_of.setdefault(p,lab[x])!=lab[x]: return False,('label',)
    for p,l in lab_of.items():
        if l[0]!=l[1]:
            cnt[l]+=1
            if cnt[l]>5: return False,('capacity',)
    return True,(n,lab_of,ids)

def search(a,b,c,stop_on_survive=False,want='counting'):
    A,B,C=T[a],T[b],T[c]
    mab=maps(a,b); mac=maps(a,c); mbc=maps(b,c)
    nb=len(mbc)
    ac_info=[(set(d),dict(zip(d,im)),sum(1<<y for y in im)) for d,im in mac]
    for d1,im1 in mab:
        m1=dict(zip(d1,im1)); imgab=sum(1<<y for y in im1)
        for sd2,m2,imgac in ac_info:
            Tset=[x for x in d1 if x in sd2]
            if len(Tset)>2: continue
            Fb=0;Fc=0
            for x in Tset: Fb|=1<<m1[x]; Fc|=1<<m2[x]
            for k,(d3,im3) in enumerate(mbc):
                bm=dict(zip(d3,im3))
                if (sum(1<<y for y in d3)&imgab)!=Fb or (sum(1<<z for z in im3)&imgac)!=Fc: continue
                if any(bm[m1[x]]!=m2[x] for x in Tset): continue
                good,info=counting_layer(A,B,C,m1,m2,mbc[k])
                if good:
                    return (m1,m2,mbc[k],info)
    return None

if __name__=='__main__':
    rows=[tuple(map(int,l.split())) for l in open('../kit/data/full_triples.tsv') if l.strip()]
    forb=[r[:3] for r in rows if r[3]==0]
    bad=0
    for t in forb:
        w=search(*t)
        if w is None: bad+=1; print("NO WITNESS",t)
    print("forbidden triples:",len(forb),"without counting-layer witness:",bad)
    # allowed all-T example
    for t in [(8,8,8),(12,12,12),(8,12,13)]:
        f=[r for r in rows if tuple(sorted(r[:3]))==tuple(sorted(t))]
        print(t,"flag",f[0][3] if f else None)
