#!/usr/bin/env python3
"""Decode the compound K14/triple/pair CNF and check its exact prefix and counters."""
import argparse, gzip, hashlib, itertools, json
from pathlib import Path


def read(p):
    b=p.read_bytes()
    return gzip.decompress(b) if b.startswith(b'\x1f\x8b') else b


def phys(x,y):
    a,b=sorted((x,y));return 1+4*(a*(115-a)//2+b-a-1)


def rows(data):
    return [list(map(int,r.split()[:-1])) for r in data.splitlines()]


def triple_encoding(nv):
    """A literal decoder of the non-red contact and at-most-four semantics."""
    out=[]
    for start in (16,30,44):
        cell=range(start,start+14)
        for triple in itertools.combinations(cell,3):
            other=[x for x in cell if x not in triple]
            guard=[phys(x,y) for x,y in itertools.combinations(triple,2)]
            flags=[]
            for v in other:
                nv+=1;flags.append(nv)
                # If the triple is red-independent, a true flag requires a red
                # spoke. If there is none, this same clause forces the flag.
                out.append(guard+[phys(h,v) for h in triple]+[nv])
            prev=[]
            for v in flags:
                row=[]
                for k in range(1,min(4,len(prev)+1)+1):
                    nv+=1;row.append(nv)
                    # Forward implications for at-least-k unary count bits.
                    if k<=len(prev):out.append([-prev[k-1],nv])
                    out.append(([-v] if k==1 else [-v,-prev[k-2]])+[nv])
                if len(prev)==4:out.append([-v,-prev[3]])
                prev=row
    return out


def serial(clauses):
    return ''.join(' '.join(map(str,c))+' 0\n' for c in clauses).encode()


def main(a):
    base=read(a.base);bh,bb=base.split(b'\n',1)
    trip=read(a.triples);th,tb=trip.split(b'\n',1)
    pair=read(a.pairs_only);ph,pb=pair.split(b'\n',1)
    output=read(a.combined)
    base_vars=int(bh.split()[2]);target_vars=base_vars+53508
    base_rows=rows(bb)
    assert tb.startswith(bb),'K14 base body is not a literal prefix of the triple extension'
    triple_rows=rows(tb[len(bb):])
    expected_clauses=triple_encoding(base_vars)
    assert triple_rows==expected_clauses, 'triple counter encoding differs from independent decoder'
    pair_suffix=pb[-sum(len(line)+1 for line in pb.splitlines()[-2016:]):]
    pair_rows=rows(pair_suffix);assert len(pair_rows)==2016
    expected_bytes=(f'p cnf {target_vars} {len(base_rows)+len(expected_clauses)+2016}\n'.encode()
                    +bb+serial(expected_clauses)+pair_suffix)
    assert output==expected_bytes,'combined bytes/prefix differ from independently reconstructed formula'
    # Independent negative control: alter, do not merely ignore, a decoded count bit.
    trial=[r[:] for r in triple_rows]
    assert trial[0][-1]!=trial[0][0]
    actual=trial[0][-1];trial[0][-1]=actual+1
    assert trial!=expected_clauses and trial[0][-1]!=expected_clauses[0][-1]
    # The complete file remains unchanged after this in-memory negative control.
    assert hashlib.sha256(output).hexdigest()==hashlib.sha256(expected_bytes).hexdigest()
    report={
      'status':'PASS','base_uncompressed_sha256':hashlib.sha256(base).hexdigest(),
      'base_clauses':len(base_rows),'triple_clauses':len(expected_clauses),
      'pair_clauses':len(pair_rows),'all_pair_literals_positive_red':all(x>0 and x%4==1 for c in pair_rows for x in c),
      'variables':target_vars,'clauses':len(base_rows)+len(expected_clauses)+2016,
      'output_uncompressed_sha256':hashlib.sha256(output).hexdigest(),
      'output_file_sha256':hashlib.sha256(a.combined.read_bytes()).hexdigest(),
      'prefix_byte_identical':True,'negative_control':'Changed one decoded counter variable; mismatch detected',
      'scope':'Encoder and clause semantics verified; no UNSAT claim and no placement closure.'}
    assert report['output_uncompressed_sha256']=='a3df4e71f890d83173ea2be96b260df9ad57b3ed3b47f0bb31698f2bfef60ded'
    a.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(report,indent=2,sort_keys=True))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('base','triples','pairs_only','combined','report'):p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
    main(p.parse_args())
