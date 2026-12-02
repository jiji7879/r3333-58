#!/usr/bin/env python3
"""Shared-role, root/palette-normalized K58 red-link witness.

This changes auxiliary evidence only: host physical edges, the complete supplied
case base, degree/support caps, and the set of realizable red links are retained.
No solver is called by this module.  See ROOT_SHARED_PROOF.md for the two-way
projection argument and normalization/reconstruction equations.
"""
from __future__ import annotations
import argparse, collections, hashlib, itertools, json, os, time
import compact
from compact import PAIRS15, T15, PERMS, ordered_pair


def colour_isomorphisms(source, target):
    """All bijections with target[q_i,q_j]=source[i,j] for i<j (real edges)."""
    n = len(source); out = []
    def extend(q, unused):
        i = len(q)
        if i == n:
            out.append(tuple(q)); return
        for v in sorted(unused):
            if all(target[v][q[j]] == source[i][j] for j in range(i)):
                extend(q+[v], unused-{v})
    extend([], set(range(n))); return out


def recolour(t, pi):
    return [[pi[t[i][j]] for j in range(15)] for i in range(15)]


AUT = {k: colour_isomorphisms(T15[k], T15[k]) for k in 'UT'}
REPS = {k: tuple(i for i in range(15) if i == min(g[i] for g in AUT[k])) for k in 'UT'}
assert tuple(map(lambda k: len(AUT[k]), 'UT')) == (10, 2)
assert REPS == {'U': (0,1,2), 'T': (0,1,2,4,5,6,7,9,12)}
STATES = tuple((k,r) for k in 'UT' for r in REPS[k])
PALETTE_REALIZERS = {}
for k in 'UT':
    for pi in range(6):
        # source[i,j] = pi[T_k[i,j]], target = T_k.
        realizers = colour_isomorphisms(recolour(T15[k], PERMS[pi]), T15[k])
        assert realizers
        # Store every realizer to make the existential construction independent
        # of a preferred automorphism or a lexicographic accident.
        PALETTE_REALIZERS[k,pi] = tuple(realizers)


def normalizer(k, pi, old_root):
    """Return (R,newpos) with newpos=h∘q and R=newpos[old_root].

    T_k[newpos_i,newpos_j] = pi[T_k[i,j]].  The same physical host is
    reassigned from old role i to new role newpos_i.
    """
    q = PALETTE_REALIZERS[k,pi][0]
    r1 = q[old_root]
    h = next(h for h in AUT[k] if h[r1] in REPS[k])
    newpos = tuple(h[q[i]] for i in range(15))
    R = newpos[old_root]
    assert R in REPS[k] and len(set(newpos)) == 15
    assert all(T15[k][newpos[i]][newpos[j]] == PERMS[pi][T15[k][i][j]]
               for i,j in PAIRS15)
    return R, newpos


# For every position pair, collect permitted ordered root-cell domains and the
# kind-specific chart colour.  Root support rules out every other domain in a
# satisfying valuation; hence retaining this finite union loses no embeddings.
GLUE = {}
for i,j in PAIRS15:
    domains = {}
    for k,r in STATES:
        di,dj = T15[k][r][i]+1, T15[k][r][j]+1
        domains.setdefault((di,dj),set()).add(k)
    GLUE[i,j] = {d:{k:T15[k][i][j]+1 for k in ks} for d,ks in domains.items()}
EXPECTED_GLUE = sum((14*13 if di==dj else 14*14)*len(set(colours.values()))
                    for data in GLUE.values() for (di,dj),colours in data.items())
assert EXPECTED_GLUE == 141834, EXPECTED_GLUE


def root_shared_witness(f, a, cands, root_colour, red=0, return_metadata=False):
    """Encode the same existential U/T chart as pb58w.F.witness.

    cands = [0] + 42 outer candidates in attached order.  root_colour maps each
    outer candidate x to the fixed non-red actual edge colour col(0,x) in 1..3.
    """
    assert len(cands) == 43 and cands[0] == 0 and len(set(cands)) == 43
    assert red == 0 and set(root_colour) == set(cands[1:])
    assert all(root_colour[x] in (1,2,3) for x in cands[1:])
    before, old_top = len(f.cl), f.top
    sel = {state:f.new() for state in STATES}
    kind_u = f.new()
    outside = cands[1:]
    by_colour = {c:[x for x in outside if root_colour[x] == c] for c in (1,2,3)}
    assert all(len(by_colour[c]) == 14 for c in (1,2,3))
    y = {(v,i):f.new() for v in outside for i in range(15)}
    assert f.top-old_top == 643

    f.cl.append(list(sel.values()))
    f.cl += [[-x,-z] for x,z in itertools.combinations(sel.values(),2)]
    for (k,r),s in sel.items():
        f.cl.append([-s, kind_u if k == 'U' else -kind_u])

    for v in outside:
        active = f.e(a,v,red)
        for i in range(15): f.cl.append([-y[v,i],active])
        f.cl.append([-active]+[y[v,i] for i in range(15)])
        f.cl += [[-y[v,i],-y[v,j]] for i,j in PAIRS15]
    root_occupancy = 0
    for i in range(15):
        roots = [sel[k,r] for k,r in STATES if r == i]
        f.cl.append([y[v,i] for v in outside]+roots)
        f.cl += [[-y[v,i],-y[w,i]] for v,w in itertools.combinations(outside,2)]
        for k,r in STATES:
            if r == i:
                for v in outside:
                    f.cl.append([-sel[k,r],-y[v,i]])
                    root_occupancy += 1

    root_support = 0
    for v in outside:
        active = f.e(a,v,red)
        q = root_colour[v]
        for k,r in STATES:
            support = [y[v,j] for j in range(15) if j != r and
                       T15[k][r][j]+1 == q]
            assert len(support) in (4,5)
            f.cl.append([-sel[k,r],-active]+support)
            root_support += 1

    glue_count = 0
    for (i,j),data in GLUE.items():
        for (di,dj),colours in sorted(data.items()):
            choices = ([(None,next(iter(colours.values())))]
                       if len(set(colours.values())) == 1 else sorted(colours.items()))
            for k,q in choices:
                # Only generate a kind guard if the same domain admits the other
                # kind with a different colour.  Otherwise root support proves
                # the selected chart has this colour, so one ternary is enough.
                guard = (-kind_u if k == 'U' else kind_u) if k is not None else None
                for v in by_colour[di]:
                    for w in by_colour[dj]:
                        if v == w: continue
                        cl = [-y[v,i],-y[w,j]]
                        if guard is not None: cl.append(guard)
                        cl.append(f.e(v,w,q))
                        f.cl.append(cl); glue_count += 1
    assert glue_count == EXPECTED_GLUE
    if return_metadata:
        hist = collections.Counter(map(len,f.cl[before:]))
        return sel,kind_u,y,{
            'clauses':len(f.cl)-before,'variables':f.top-old_top,
            'aux_interval':[old_top+1,f.top],'glue':glue_count,
            'root_support':root_support,'root_occupancy':root_occupancy,
            'clause_lengths':dict(sorted(hist.items()))}
    return sel


def build_shared(rootkind, case, nwit):
    """Attached exact nwit=0 base followed by shared-role witnesses."""
    assert 0 <= nwit <= 14
    f = compact.build_compact(rootkind,case,0)  # checked ordered base identity
    A,cells,outside,pinned_link,pinned_colour = compact.case_data(rootkind,case)
    root_colour = {x:pinned_colour[ordered_pair(0,x)] for x in outside[1:]}
    base_top,base_clauses = f.top,len(f.cl)
    metadata = [root_shared_witness(f,a,outside,root_colour,return_metadata=True)[-1]
                for a in A[1:1+nwit]]
    f.case_metadata = {'rootkind':rootkind,'case':list(case),'nwit':nwit,
        'base_clauses':base_clauses,'base_top':base_top,'witnesses':metadata,
        'clauses':len(f.cl),'variables':f.top,'states':[list(x) for x in STATES],
        'normalization':'palette 0 + root orbit representative; shared roles'}
    return f


def cnf_bytes(f): return compact.cnf_bytes(f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rootkind',choices=list('UT'),default='U')
    ap.add_argument('--kind',choices=list('UT'),default='U')
    ap.add_argument('--palette',type=int,default=0)
    ap.add_argument('--position',type=int,default=0)
    ap.add_argument('--nwit',type=int,default=6)
    ap.add_argument('--write')
    args = ap.parse_args(); case = (args.kind,args.palette,args.position)
    import pb58c
    assert case in pb58c.cases()
    t = time.monotonic(); f = build_shared(args.rootkind,case,args.nwit)
    meta = dict(f.case_metadata); meta['build_seconds'] = time.monotonic()-t
    if args.write:
        payload = cnf_bytes(f)
        with open(args.write,'wb') as h: h.write(payload)
        meta.update(bytes=len(payload),path=args.write,sha256=hashlib.sha256(payload).hexdigest())
    print(json.dumps(meta,sort_keys=True))

if __name__ == '__main__': main()
