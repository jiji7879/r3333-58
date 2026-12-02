#!/usr/bin/env python3
"""Solver-free semantic and artifact controls for root_shared.py."""
import collections, itertools, json, time
import compact, pb58w
import root_shared as rs
from compact import PAIRS15, PERMS, T15, ordered_pair


def lit_value(model,lit): return model[abs(lit)] if lit>0 else not model[abs(lit)]

def violations(f,model,limit=1):
    ans=[]
    for no,cl in enumerate(f.cl):
        if not any(lit_value(model,l) for l in cl):
            ans.append((no,cl))
            if len(ans)>=limit: break
    return ans

def set_colour(model,f,u,v,c):
    for d in range(4): model[f.e(u,v,d)]=False
    model[f.e(u,v,c)]=True

def placement(k,pi,r,by_colour):
    """Canonical old chart placement with host 0 at arbitrary old role r."""
    role={r:0}; nxt={1:0,2:0,3:0}
    for i in range(15):
        if i==r: continue
        q=PERMS[pi][T15[k][r][i]]+1
        role[i]=by_colour[q][nxt[q]]; nxt[q]+=1
    assert sorted(nxt.values())==[4,5,5] and len(set(role.values()))==15
    return role

def physical(f,a,role,k,pi,by_colour):
    r=next(i for i,v in role.items() if v==0)
    host_to_role={v:i for i,v in role.items()}
    model=[False]*(f.top+1)
    for u,v in f.pairs: set_colour(model,f,u,v,1)
    for c,X in by_colour.items():
        for x in X: set_colour(model,f,0,x,c)
    active=set(role.values())
    for x in set().union(*by_colour.values()): set_colour(model,f,a,x,0 if x in active else 1)
    set_colour(model,f,a,0,0)
    for u,v in itertools.combinations(active,2):
        i,j=host_to_role[u],host_to_role[v]
        set_colour(model,f,u,v,PERMS[pi][T15[k][i][j]]+1)
    return model,r

def add_old_aux(model,f,a,outside,role,k,pi):
    dummy=pb58w.F(58); sel,tc,y=compact.allocate_witness(dummy,a,outside)
    model[sel[k,pi]]=True
    for i,j in PAIRS15: model[tc[i,j,PERMS[pi][T15[k][i][j]]]]=True
    for i,v in role.items(): model[y[v,i]]=True

def add_new_aux(model,role,k,pi,r,keys):
    sel,kind_u,y=keys
    R,newpos=rs.normalizer(k,pi,r)
    model[sel[k,R]]=True
    if k=='U': model[kind_u]=True
    moved={newpos[i]:v for i,v in role.items()}
    assert moved[R]==0
    for i,v in moved.items():
        if v!=0: model[y[v,i]]=True
    return R,moved

def find_original_embedding(host_colour,root_colour,vertices,node_limit=300000):
    """Independent backtracking semantics, with all 180 old parameter choices."""
    assert len(vertices)==15 and 0 in vertices
    nodes=0
    for k in 'UT':
        for pi in range(6):
            for root in range(15):
                domains={root:[0]}
                for i in range(15):
                    if i==root: continue
                    q=PERMS[pi][T15[k][root][i]]+1
                    domains[i]=[v for v in vertices if v!=0 and root_colour[v]==q]
                assigned={root:0}; unused=set(vertices)-{0}
                def dfs():
                    nonlocal nodes
                    nodes+=1
                    if nodes>node_limit: raise RuntimeError('semantic node limit')
                    if len(assigned)==15: return dict(assigned)
                    best,opts=None,None
                    for i,d in domains.items():
                        if i in assigned: continue
                        valid=[]
                        for v in d:
                            if v not in unused: continue
                            good=all(host_colour[ordered_pair(v,u)]==
                                     PERMS[pi][T15[k][i][j]]+1
                                     for j,u in assigned.items())
                            if good: valid.append(v)
                        if not valid: return None
                        if opts is None or len(valid)<len(opts): best,opts=i,valid
                    for v in opts:
                        assigned[best]=v; unused.remove(v)
                        got=dfs()
                        if got is not None: return got
                        unused.add(v); del assigned[best]
                    return None
                got=dfs()
                if got is not None: return {'kind':k,'palette':pi,'root':root,'placement':got,'nodes':nodes}
    return None if nodes<node_limit else (_ for _ in ()).throw(RuntimeError('semantic node limit'))

def main():
    t=time.monotonic(); outside=[0]+list(range(16,58)); a=2
    by_colour={1:list(range(16,30)),2:list(range(30,44)),3:list(range(44,58))}
    root_colour={x:c for c,X in by_colour.items() for x in X}
    outside=by_colour[1]+by_colour[2]+by_colour[3]
    outside=[0]+outside
    old=pb58w.F(58); old.witness(a,outside)
    new=pb58w.F(58); keys=rs.root_shared_witness(new,a,outside,root_colour,return_metadata=True)[:3]
    # Physical root spokes and the guaranteed red edge a--0 are already in every case.
    for x in root_colour:
        old.cl.append([old.e(0,x,root_colour[x])]); new.cl.append([new.e(0,x,root_colour[x])])
    old.cl.append([old.e(a,0,0)]); new.cl.append([new.e(a,0,0)])
    assert old.top==7584 and new.top==7255
    covered=set(); forward=[]
    for k in 'UT':
        for pi in range(6):
            for r in range(15):
                role=placement(k,pi,r,by_colour)
                old_model,rr=physical(old,a,role,k,pi,by_colour); assert rr==r
                add_old_aux(old_model,old,a,outside,role,k,pi)
                assert not violations(old,old_model), ('old source',k,pi,r)
                new_model,_=physical(new,a,role,k,pi,by_colour)
                R,moved=add_new_aux(new_model,role,k,pi,r,keys)
                bad=violations(new,new_model)
                assert not bad, ('new normalized',k,pi,r,R,bad)
                covered.add((k,R))
                forward.append({'source':[k,pi,r],'target':[k,R]})
    assert covered==set(rs.STATES) and len(forward)==180
    # Every normalized state has an explicit old (palette 0) realization too.
    reverse=[]
    for k,R in rs.STATES:
        role=placement(k,0,R,by_colour)
        new_model,_=physical(new,a,role,k,0,by_colour)
        # normalizer(k,0,R) is the identity in this canonical first realizer.
        RR,_=add_new_aux(new_model,role,k,0,R,keys); assert RR==R
        assert not violations(new,new_model), ('new reverse source',k,R)
        old_model,_=physical(old,a,role,k,0,by_colour)
        add_old_aux(old_model,old,a,outside,role,k,0)
        assert not violations(old,old_model), ('old reconstruction',k,R)
        reverse.append([k,R])
    # Wrong physical non-red colour: direct valuations fail, and independent
    # backtracking checks whether any of the 180 old charts can realize the graph.
    role=placement('U',0,0,by_colour)
    old_model,_=physical(old,a,role,k='U',pi=0,by_colour=by_colour)
    add_old_aux(old_model,old,a,outside,role,'U',0)
    vertices=list(role.values()); host_to_role={v:i for i,v in role.items()}
    host_colour={}
    for u,v in itertools.combinations(vertices,2):
        i,j=host_to_role[u],host_to_role[v]
        host_colour[ordered_pair(u,v)]=T15['U'][i][j]+1
    wrong=None
    for (u,v),q in sorted(host_colour.items()):
        if 0 in (u,v): continue
        q2=1+(q%3)
        bad_colours=dict(host_colour); bad_colours[u,v]=q2
        realization=find_original_embedding(bad_colours,root_colour,vertices)
        if realization is None:
            wrong=(u,v,q,q2)
            mo=old_model[:]; set_colour(mo,old,u,v,q2)
            assert violations(old,mo)
            break
    assert wrong is not None
    # Wrong arm/mapping: exchange two active hosts in different root cells while
    # preserving bijectivity; the root support and old root gluing both reject it.
    i,j=next((i,j) for i in range(15) if role[i]!=0 for j in range(15)
             if role[j]!=0 and root_colour[role[i]]!=root_colour[role[j]])
    wrong_role=dict(role); wrong_role[i],wrong_role[j]=wrong_role[j],wrong_role[i]
    old_wrong,_=physical(old,a,role,k='U',pi=0,by_colour=by_colour)
    add_old_aux(old_wrong,old,a,outside,wrong_role,'U',0)
    new_wrong,_=physical(new,a,role,k='U',pi=0,by_colour=by_colour)
    add_new_aux(new_wrong,wrong_role,'U',0,0,keys)
    assert violations(old,old_wrong) and violations(new,new_wrong)
    # Wrong root slot: occupy normalized root role R by an outside host.
    role=placement('U',0,0,by_colour)
    model,_=physical(new,a,role,k='U',pi=0,by_colour=by_colour)
    _,moved=add_new_aux(model,role,'U',0,0,keys)
    x=next(v for v in moved.values() if v!=0); model[keys[2][x,0]]=True
    assert violations(new,model)
    out={'forward_source_models':len(forward),'normalized_targets_covered':len(covered),
         'reverse_models':len(reverse),'old_witness':{'vars':old.top-6612,'clauses':len(old.cl)-43},
         'new_witness':{'vars':new.top-6612,'clauses':len(new.cl)-43},
         'wrong_nonred_colour':{'edge':wrong[:2],'from_to':wrong[2:],'zero_old_semantic_embeddings':True},
         'wrong_arm_aux_rejected_both':[i,j],'wrong_root_slot_rejected':True,
         'elapsed_seconds':time.monotonic()-t}
    print(json.dumps(out,sort_keys=True,indent=2))
    with open('root_shared_control_receipt.json','w') as h:
        json.dump({'summary':out,'forward':forward,'reverse':reverse},h,sort_keys=True,indent=2)

if __name__=='__main__': main()
