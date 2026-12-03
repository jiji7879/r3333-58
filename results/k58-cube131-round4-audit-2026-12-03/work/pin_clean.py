"""Independently rebuild the 'clean red model does not extend' pin instance.

Inputs (hash-bound):
  bundle/first-full.cnf         sha256 0c89c4e6d65a95b4b872cf7c698539a04d05a2d88fdb3a2530a1bd27cb95d538
  m8/work/r6.bits.gz            = results/clean_red_model.bits.gz
Output: pin_full.cnf  (first-full + 1653 colour-0 pins read off the model)
No project script is imported; the variable layout is the documented
var(x,y,k) = 1+k+4*(a*(115-a)//2+b-a-1), a<b, applied from the DIMACS header.
"""
import gzip, hashlib, itertools, json, sys
from pathlib import Path

REPO = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
FULL = REPO/'.scratch/k58-131-2026-12-03/bundle/first-full.cnf'
BITS = REPO/'.ultramath/smx71kety/m8/work/r6.bits.gz'
OUT  = Path(sys.argv[1] if len(sys.argv) > 1 else 'pin_full.cnf')


def var(x, y, k):
    a, b = sorted((x, y))
    return 1 + k + 4*(a*(115-a)//2 + b-a-1)


def main():
    raw = FULL.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    header, body = raw.split(b'\n', 1)
    h = header.split()
    assert h[0] == b'p' and h[1] == b'cnf', header
    nv, nc = int(h[2]), int(h[3])
    # exact clause count of the body, token by token
    nzero = 0
    for tok in body.split():
        if tok == b'0':
            nzero += 1
    print('first-full.cnf sha256', digest)
    print('header p cnf', nv, nc, ' clause-terminators counted', nzero, 'match', nzero == nc)

    bits = gzip.decompress(BITS.read_bytes())
    print('bits bytes', len(bits), '-> capacity', 8*len(bits), '>= vars', nv)

    def val(v):
        i = v-1
        return bool(bits[i//8] >> (i % 8) & 1)

    adj = [set() for _ in range(58)]
    units = []
    nred = 0
    for x, y in itertools.combinations(range(58), 2):
        v = var(x, y, 0)
        if val(v):
            units.append(v); nred += 1
            adj[x].add(y); adj[y].add(x)
        else:
            units.append(-v)
    print('red edges', nred, 'pins', len(units))
    assert all(len(s) == 15 for s in adj), [len(s) for s in adj]
    assert all(not (adj[x] & adj[y]) for x, y in itertools.combinations(range(58), 2) if y in adj[x])
    print('15-regular and triangle-free: OK')

    # no direct contradiction between a pin unit and a unit clause already in the formula
    formula_units = set()
    for line in body.split(b'\n'):
        p = line.split()
        if len(p) == 2 and p[1] == b'0':
            if p[0].lstrip(b'-').isdigit():
                formula_units.add(int(p[0]))
    direct = sorted(u for u in units if -u in formula_units)
    print('unit clauses in first-full', len(formula_units), 'pins directly contradicted', len(direct), direct[:10])

    # cross-check against the file m8 actually ran
    other = REPO/'.ultramath/smx71kety/m8/work/pin_test.cnf'
    new = b'p cnf %d %d\n' % (nv, nc + len(units)) + body + \
          b''.join(('%d 0\n' % u).encode() for u in units)
    OUT.write_bytes(new)
    print('wrote', OUT, 'bytes', len(new), 'sha256', hashlib.sha256(new).hexdigest())
    if other.exists():
        ob = other.read_bytes()
        print('pin_test.cnf sha256', hashlib.sha256(ob).hexdigest(), 'bytes', len(ob),
              'identical to mine:', ob == new)
        if ob != new:
            print('  first 80 bytes mine  ', new[:80])
            print('  first 80 bytes theirs', ob[:80])
    json.dump({'first_full_sha256': digest, 'pin_cnf_sha256': hashlib.sha256(new).hexdigest(),
               'pins': len(units), 'red_edges': nred, 'nvar': nv, 'nclause': nc + len(units),
               'direct_unit_conflicts': direct},
              open('pin_build.json', 'w'), indent=1)

main()
