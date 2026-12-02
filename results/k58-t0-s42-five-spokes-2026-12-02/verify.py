"""Check the exact projection binding, the graph clauses, the LRAT proof and deletion controls."""
import gzip
import hashlib
import json
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent

def checked(test, message):
    if not test:
        raise ValueError(message)

def cnf(data):
    header, *rows = data.decode('ascii').splitlines()
    p, fmt, n, m = header.split()
    checked((p, fmt) == ('p','cnf') and len(rows) == int(m), 'bad DIMACS header')
    out = []
    for row in rows:
        lits = list(map(int,row.split()))
        checked(lits[-1] == 0 and all(0 < abs(x) <= int(n) for x in lits[:-1]), 'bad literal')
        out.append(lits[:-1])
    return out

def check_lrat(base):
    table = {i:c for i,c in enumerate(base,1)}
    proof = (HERE/'S42_core.lrat').read_text().splitlines()
    for line in proof:
        row = list(map(int,line.split()))
        ix = row.index(0)
        number, clause, hints = row[0],row[1:ix],row[ix+1:-1]
        checked(row[-1] == 0 and hints and number == max(table)+1, 'bad LRAT step')
        true = {-x for x in clause}
        checked(not any(-x in true for x in true), 'unexpected tautology')
        for j, hint in enumerate(hints):
            source = table[hint]
            checked(not any(x in true for x in source), 'satisfied hint')
            remaining = [x for x in source if -x not in true]
            if j+1==len(hints):
                checked(not remaining, 'missing conflict')
            else:
                checked(len(remaining)==1, 'hint is not unit')
                true.add(remaining[0])
        table[number]=clause
    checked(table[max(table)] == [], 'missing empty clause')
    return len(proof)

def main():
    body = gzip.decompress((HERE/'S42_full_projection.cnf.gz').read_bytes())
    checked(hashlib.sha256(body).hexdigest()=='7e168e09b0e106205763f6369804a02187496c3d201504bf00723372b77d0ab8','unexpected S42 projection')
    ids=json.loads((HERE/'original_clause_ids.json').read_text())
    full=cnf(body)
    core=cnf((HERE/'S42_core.cnf').read_bytes())
    checked(len(core)==len(set(ids))==139 and core==[full[i-1] for i in ids],'core selection')
    data=json.loads((HERE/'physical_case.json').read_text())
    A,B,C = [set(data[s]) for s in ('A','B','C')]
    S=data['forbidden_five_set']
    checked(set(S)<=A&B and 51 in C-A-B and (49 in B-A) and (50 in B-A),'support geometry')
    palette=set(range(4))
    fixed={(a,b):c for a,b,c in data['A_edges']+data['private_spokes']}
    inverse={4*i+c+1:(a,b,c) for i,(a,b) in enumerate(combinations(range(58),2)) for c in range(4)}
    domains=triangles=caps=0
    for i,cl in zip(ids,core):
        entries=[inverse[abs(x)] for x in cl]
        if i<=1476:
            domains+=1
            a,b,_=entries[0]
            checked(all(x>0 for x in cl) and all(e[:2]==(a,b) for e in entries),'domain')
            allowed={c for _,_,c in entries}
            if (a,b) in fixed:
                checked(fixed[a,b] in allowed, 'pinned domain')
            else:
                forbidden=set()
                if {a,b}<=B or {a,b}<=C: forbidden.add(0)
                if a>=44: forbidden.add(3)
                checked(palette-forbidden<=allowed, 'unjustified domain')
        elif i<=4951:
            triangles+=1
            checked(len(cl)==3 and all(x<0 for x in cl),'triangle clause')
            vertices={v for a,b,_ in entries for v in (a,b)}
            checked(len(vertices)==3 and len(set(entries))==3 and len({c for _,_,c in entries})==1,'triangle')
        else:
            caps+=1
            checked(i==6695 and all(x<0 for x in cl) and entries==[(a,51,2) for a in S],'cap')
    checked((domains,triangles,caps)==(67,71,1),'counts')
    steps=check_lrat(core)
    witnesses=json.loads((HERE/'deletion_models.json').read_text())
    atoms=witnesses['variables']
    checked(atoms==sorted({abs(x) for clause in core for x in clause}), 'variable IDs')
    strings=witnesses['positive_bitstrings']
    checked(len(strings)==len(core),'control count')
    for i,s in enumerate(strings):
        checked(len(s)==len(atoms) and set(s)<={'0','1'},'assignment')
        positive={x for x,v in zip(atoms,s) if v=='1'}
        violated=[j for j,clause in enumerate(core)
                  if not any((x>0)==(abs(x) in positive) for x in clause)]
        checked(violated==[i], 'deletion control')
    print(f'Verified {len(core)} clauses in the original S42 projection, {steps} LRAT steps and {len(strings)} single-deletion models.')
    print('Verified 67 physical edge domains, 71 single-colour triangle clauses and one five-spoke cap at vertex 51.')

if __name__=='__main__':
    main()
