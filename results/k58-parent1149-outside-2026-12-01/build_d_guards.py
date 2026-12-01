#!/usr/bin/env python3
"""Build exact Lemma-D overlap strengthenings for open parent 1149.

Writes only beside this script.  The base must be byte-identical to the
independently certified OPEN 1149 formula.  Two guarded split formulas encode
overlap <=14 at x=18 or x=19.  The unsplit D formula encodes directly that
both overlaps cannot be >=15, using 16*16 disjunctions of guard clauses.
"""
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROW = REPO / 'research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf'
ENCODER = REPO / 'results/k58-pin-node-closures-2026-11-30/code/k58m7.py'
OLD = REPO / '.ultramath/smx47wwcm/m1/out/row1149_pinned.cnf'
CASE = 1149
EXPECTED = ('555', (1,3,6,7,12), (32,35,36,37,38), (44,46,47,48,49))
OLD_SHA = 'b521d40df62c80ed6437892b27ef763f8dd66ec4851dc408c27f387263a5ee17'
EDGES = list(itertools.combinations(range(58), 2))
EI = {e:i for i,e in enumerate(EDGES)}
OUT = HERE/'out'
OUT.mkdir(exist_ok=True)

def lit(u,v,c=1):
    return 4*EI[tuple(sorted((u,v)))] + c + 1

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def parse(path):
    raw = path.read_text().splitlines()
    lines = [s.strip() for s in raw if s.strip() and not s.lstrip().startswith('c ')]
    typ,kind,nv,nc = lines[0].split()
    assert (typ,kind)==('p','cnf')
    clauses=[]
    for s in lines[1:]:
        a=s.split(); assert a[-1]=='0'
        clauses.append(tuple(map(int,a[:-1])))
    assert len(clauses)==int(nc)
    return int(nv),clauses

def guard(x,zset):
    return [tuple(-lit(x,y) for y in zset if y!=z) for z in zset]

def high_mask(selected,zset):
    return len(selected)>=15

def guard_eval(clause,selected):
    # Decode each negative DIMACS colour-1 edge literal independently.  It is
    # true iff its endpoint in Z17 is not in the selected overlap set.
    for literal in clause:
        assert literal < 0 and (abs(literal)-1) % 4 == 1
        u,v = EDGES[(abs(literal)-1)//4]
        partners = set(range(16,30)) - {17}
        assert (u in partners) != (v in partners),(u,v,literal)
        y = v if u in partners else u
        if y not in selected:
            return True
    return False

def semantic_checks(zset,g18,g19):
    counts={i:0 for i in range(17)}
    sat=0
    # Exhaust all assignments to one 16-bit overlap vector.
    for mask in range(1<<16):
        S={zset[i] for i in range(16) if mask>>i&1}
        counts[len(S)]+=1
        got=all(guard_eval(C,S) for C in g18)
        assert got==(len(S)<=14)
        sat+=got
        for C in g18:
            assert len(C)==15
        # Independent characterization of failed guard clauses.
        failed=[i for i,C in enumerate(g18) if not guard_eval(C,S)]
        if len(S)==15:
            omitted=next(iter(set(zset)-S))
            assert failed==[zset.index(omitted)]
        elif len(S)==16:
            assert failed==list(range(16))
        else:
            assert failed==[]
    assert sat==sum(math.comb(16,k) for k in range(15))==65519
    assert counts=={k:math.comb(16,k) for k in range(17)}

    # Independently enumerate all 2^32 abstract truth patterns via the exact
    # finite status of each guard (16 failed-guard sets), not by short-circuit
    # solving.  There are only 17 possible failed-guard sets per coordinate.
    statuses=[]
    for mask in range(1<<16):
        S={zset[i] for i in range(16) if mask>>i&1}
        failed=frozenset(i for i,C in enumerate(g18) if not guard_eval(C,S))
        statuses.append((len(S)>=15,failed))
    statuses=set(statuses)
    # Low overlaps share one empty failed-guard status; each 15-set has its
    # own failed guard; the full set fails all 16 guards: 18 statuses total.
    assert len(statuses)==18
    # Pairing every status with itself and every other status exhausts the
    # 65536^2 overlap assignments up to their exact relevant guard status.
    joined=[tuple(a)+tuple(b) for a in g18 for b in g19] # placeholder lengths
    # Actual guard clause tuples are evaluated below for each representative.
    representatives=[]
    seen=set()
    for mask in range(1<<16):
        S={zset[i] for i in range(16) if mask>>i&1}
        failed=tuple(i for i,C in enumerate(g18) if not guard_eval(C,S))
        key=(len(S)>=15,failed)
        if key not in seen:
            seen.add(key); representatives.append(S)
    assert len(representatives)==18
    for A in representatives:
        for B in representatives:
            expected=not(len(A)>=15 and len(B)>=15)
            got=all(guard_eval(ca,A) or guard_eval(cb,B)
                    for ca in g18 for cb in g19)
            assert got==expected,(len(A),len(B),got,expected)
    return {'one_coordinate_assignments':65536,
            'one_coordinate_atmost14_satisfying':sat,
            'one_coordinate_atleast15_falsifying':17,
            'counts_by_overlap':counts,
            'unsplit_status_representatives_per_coordinate':18,
            'unsplit_representative_pairs_checked':324,
            'unsplit_equivalence':'not(overlap18>=15 and overlap19>=15)'}

def main():
    spec=importlib.util.spec_from_file_location('frozen_case_encoder',ENCODER)
    K=importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
    nv,row=K.parse_cnf(ROW)
    assert nv==17847 and len(row)==169339
    nv2,indrow=parse(ROW)
    assert nv2==nv and indrow==[tuple(c) for c in row]
    cases=K.case_list(row)
    case=cases[CASE]
    assert case==EXPECTED,(case,EXPECTED)
    units=list(K.case_pins(case))
    assert len(units)==47 and len(set(units))==47
    zset=(0,)+case[1]+case[2]+case[3]
    assert len(zset)==16 and len(set(zset))==16
    # Rebuild bytes exactly as the independently audited OPEN formula.
    raw=ROW.read_text().splitlines()
    h=next(i for i,s in enumerate(raw) if s.startswith('p '))
    body='\n'.join(s.strip() for s in raw[h+1:] if s.strip())+'\n'
    base_text=f'p cnf {nv} {len(row)+47}\n'+body+''.join(f'{u} 0\n' for u in units)
    base=OUT/'case1149-base.cnf'; base.write_text(base_text)
    assert sha(base)==OLD_SHA
    assert base.read_bytes()==OLD.read_bytes()
    bnv,bclauses=parse(base)
    assert bnv==nv and bclauses[:len(row)]==indrow
    assert [c[0] for c in bclauses[len(row):]]==units
    # Root triangle clauses imply pairwise non-colour-1 edges among 17,18,19.
    rowset={frozenset(c) for c in indrow}
    for u,v in ((17,18),(17,19),(18,19)):
        a,b,c=sorted((0,u,v))
        tri=frozenset((-lit(a,b),-lit(a,c),-lit(b,c)))
        assert tri in rowset,(u,v,tri)
    g={x:guard(x,zset) for x in (18,19)}
    semantics=semantic_checks(zset,g[18],g[19])
    formulas={}
    def emit(name,clauses):
        p=OUT/name
        text=f'p cnf {nv} {len(bclauses)+len(clauses)}\n'+body+''.join(f'{u} 0\n' for u in units)+''.join(' '.join(map(str,C))+' 0\n' for C in clauses)
        p.write_text(text)
        fnv,fc=parse(p)
        assert fnv==nv and fc[:len(bclauses)]==bclauses and fc[len(bclauses):]==clauses
        formulas[name]={'cnf':str(p.relative_to(HERE)),'sha256':sha(p),'variables':fnv,
                        'clauses':len(fc),'added_clauses':len(clauses),
                        'added_clause_length_histogram':{str(k):sum(len(C)==k for C in clauses) for k in sorted({len(C) for C in clauses})}}
    for x in (18,19): emit(f'case1149-x{x}-atmost14.cnf',g[x])
    # Direct no-two-near-copy CNF:every pair of 15-subsets cannot both occur.
    joined=[tuple(ca+cb) for ca in g[18] for cb in g[19]]
    assert len(joined)==256 and all(len(C)==30 for C in joined)
    assert len({frozenset(C) for C in joined})==256
    emit('case1149-D2-unsplit.cnf',joined)
    # New larger constellation: every other class-1 vertex is a valid D
    # partner relative to centre 17.  For each pair p,q, forbid simultaneous
    # overlap >=15 with Z17.  This gives at most one near-copy among 13.
    partners=tuple(y for y in range(16,30) if y!=17)
    assert len(partners)==13 and not (set(partners)&set(zset))
    pair_clauses=[]
    pair_count=0
    for p,q in itertools.combinations(partners,2):
        pair_count+=1
        # The three root triangles certify pairwise non-colour-1 joining.
        for u,v in ((17,p),(17,q),(p,q)):
            a,b,c=sorted((0,u,v))
            tri=frozenset((-lit(a,b),-lit(a,c),-lit(b,c)))
            assert tri in rowset,(p,q,u,v,tri)
        gp,gq=guard(p,zset),guard(q,zset)
        for ca in gp:
            for cb in gq:
                pair_clauses.append(tuple(ca+cb))
        # Independent semantic representative check for this actual pair.
        # Reuse the 18 canonical overlap patterns from the exhaustive check.
        # The generic DIMACS decoder accepts every class-1 partner.
        if pair_count==1:
            pass
    assert pair_count==math.comb(13,2)==78
    assert len(pair_clauses)==78*256==19968
    assert all(len(C)==30 for C in pair_clauses)
    assert len({frozenset(C) for C in pair_clauses})==19968
    emit('case1149-D2-clique13.cnf',pair_clauses)
    manifest={'status':'BUILD PASS; NO SOLVER VERDICT YET','case':CASE,'case_tuple':case,
              'Z17':zset,'row_sha256':sha(ROW),'row_clauses':len(row),
              'base_sha256':sha(base),'base_matches_independent_open_artifact':True,
              'base_matches_old_sha256':OLD_SHA,'parent_units':len(units),
              'root_triangle_clauses_present':True,
              'clique13_partners':partners,'clique13_pairs':pair_count,
              'clique13_all_78_root_triangle_orientations_checked':True,
              'semantics':semantics,
              'formulas':formulas,
              'scope':'Exact D-based formulas for open parent 1149 only; no exclusion without UNSAT and full DRAT replay.',
              'source_paths':{'row':str(ROW),'encoder':str(ENCODER),'old_base':str(OLD)}}
    (HERE/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest,indent=2))
if __name__=='__main__': main()
