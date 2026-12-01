#!/usr/bin/env python3
"""Independent structural/semantic audit of work/06861-c18-dpair-dglobal.cnf."""
import gzip, hashlib, itertools, json, random
from pathlib import Path
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
TARGET = HERE / "work/06861-c18-dpair-dglobal.cnf"
SOURCE = REPO / "results/k58-wall-16161411-near-copy-2026-12-01/parent-plus-Clause18.cnf.gz"
MANIFEST = json.loads((HERE / "work/dpair-manifest.json").read_text())
M = frozenset(MANIFEST["M"])
SENDERS = tuple(MANIFEST["senders"])
U = tuple(MANIFEST["outside_universe"])
EDGES = list(itertools.combinations(range(58), 2))
EI = {e:i for i,e in enumerate(EDGES)}
def lit(u,v,c=1): return 4*EI[tuple(sorted((u,v)))]+c+1
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def parse(raw):
    lines = raw.decode().splitlines()
    active = [s for s in lines if s and not s.startswith("c")]
    h = active[0].split(); assert h[:2] == ["p","cnf"]
    nv,nc = int(h[2]),int(h[3])
    cls = [tuple(int(a) for a in s.split()[:-1]) for s in active[1:]]
    assert len(cls)==nc and all(s.split()[-1]=="0" for s in active[1:])
    assert all(a and abs(a)<=nv for c in cls for a in c)
    return nv,cls

def main():
    target_raw = TARGET.read_bytes()
    assert sha_bytes(target_raw) == MANIFEST["sha256"]
    source_raw = gzip.open(SOURCE,"rb").read()
    assert sha_bytes(source_raw) == MANIFEST["source_plain_sha256"]
    snv,source = parse(source_raw)
    tnv,target = parse(target_raw)
    assert (snv,len(source)) == (19533,184336)
    assert (tnv,len(target)) == (MANIFEST["variables"],MANIFEST["clauses"])
    assert target[:len(source)] == source
    extra = target[len(source):]
    pair_total = MANIFEST["pair_total_clauses"]
    assert len(extra) == pair_total + MANIFEST["global"]["definition_clauses"] + MANIFEST["global"]["cardinality_clauses"]
    assert len(set(map(frozenset,extra))) == len(extra)

    pos=0; canonical=None; canonical_q=None
    for x,y in itertools.combinations(SENDERS,2):
        q=[]
        for z in U:
            v=MANIFEST["variables"] # not used; recover q from exact definitions below
            a,b=lit(x,z),lit(y,z)
            block=extra[pos:pos+3]; pos+=3
            # Identify q as the unique variable occurring in all three defs with
            # polarity -,+ at the expected positions. This also proves freshness.
            candidates=set(map(abs,block[0]))-{a,b}
            assert len(candidates)==1
            (v,)=candidates; q.append(v)
            assert v>19533
            assert block == [(-v,a,b),(-a,v),(-b,v)]
        card=extra[pos:pos+165]; pos+=165
        variables=sorted({abs(a) for c in card for a in c}-set(q))
        assert len(variables)==92 and all(v>19533 for v in variables)
        assert not variables or min(variables)>max(q)
        # Pair-local canonical numbering: q in U order, then counter variables.
        numbering={v:i+1 for i,v in enumerate(q)}
        offset=len(q)
        numbering.update({v:offset+i+1 for i,v in enumerate(variables)})
        norm=[tuple(numbering[abs(a)]*(1 if a>0 else -1) for a in c) for c in card]
        if canonical is None:
            canonical=norm; canonical_q=list(range(1,len(U)+1))
        assert norm==canonical, (x,y,"non-isomorphic counter")
    assert pos==pair_total

    # Global OR indicators q_z <-> OR_{x=18..32} col(x,z,1).
    global_q=[]
    for z in U:
        edges=[lit(x,z) for x in SENDERS]
        block=extra[pos:pos+16]; pos+=16
        v=block[0][0]
        assert v<0 and -v>19533
        v=-v; global_q.append(v)
        assert block[0] == tuple([-v]+edges)
        assert block[1:] == [(-a,v) for a in edges]
    ginfo=MANIFEST["global"]
    gcard=extra[pos:pos+ginfo["cardinality_clauses"]]; pos+=ginfo["cardinality_clauses"]
    assert pos==len(extra)
    gvars=sorted({abs(a) for c in gcard for a in c}-set(global_q))
    assert len(gvars)==162 and all(v>19533 for v in gvars) and min(gvars)>max(global_q)
    numbering={v:i+1 for i,v in enumerate(global_q)}
    numbering.update({v:28+i for i,v in enumerate(gvars)})
    gcanonical=[tuple(numbering[abs(a)]*(1 if a>0 else -1) for a in c) for c in gcard]

    # Independently decide the complete network under every boundary assignment
    # with at most four true q variables, plus random high assignments. The
    # counter auxiliaries remain existential, exactly as in the target.
    solver=Solver(bootstrap_with=canonical)
    checked=0
    for k in range(5):
        for true_set in itertools.combinations(canonical_q,k):
            assumptions=[v if v in true_set else -v for v in canonical_q]
            verdict=solver.solve(assumptions=assumptions)
            assert verdict == (k>=4),(k,true_set,verdict)
            checked+=1
    rng=random.Random(68061)
    for k in list(range(5,28))+[rng.randrange(5,28) for _ in range(512)]:
        true_set=set(rng.sample(canonical_q,k))
        assumptions=[v if v in true_set else -v for v in canonical_q]
        assert solver.solve(assumptions=assumptions)
        checked+=1
    solver.delete()

    gsolver=Solver(bootstrap_with=gcanonical)
    gchecked=0
    for k in range(5):
        for true_set in itertools.combinations(list(range(1,28)),k):
            assumptions=[v if v in true_set else -v for v in range(1,28)]
            assert gsolver.solve(assumptions=assumptions) == (k>=9)
            gchecked+=1
    rng=random.Random(968061)
    sizes=list(range(28))+[8]*512+[9]*512
    for k in sizes:
        true_set=set(rng.sample(list(range(1,28)),k))
        assumptions=[v if v in true_set else -v for v in range(1,28)]
        assert gsolver.solve(assumptions=assumptions) == (k>=9),(k,assumptions)
        gchecked+=1
    gsolver.delete()
    receipt={
      "status":"PASS", "target_sha256":MANIFEST["sha256"],
      "source_prefix_clauses":len(source), "new_clauses":len(extra),
      "pairs":105, "or_definitions_per_pair":27,
      "counter_networks_isomorphic":105, "boundary_and_random_q_assignments":checked,
      "boundary_exact":"pair: all C(27,0)+...+C(27,4)=20854 assignments",
      "global_or_definitions":27, "global_q_assignments_checked":gchecked,
      "global_bound":9,
      "scope":"encoding verification only; no SAT/UNSAT verdict for target"
    }
    (HERE/"work/verify-encoding.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt,indent=2))
if __name__=="__main__": main()
