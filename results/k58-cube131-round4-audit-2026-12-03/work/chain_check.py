"""Independent audit of the cube-131 red-CEGAR round chain r3->r6, placement 38d/120:14b/111.

Streaming version: CNFs are never held in memory. No project module is imported.
Checks
  1. the round-4 model is a complete model of r4_in.cnf (the round-4 input);
  2. the round-4 certificate in r4_adv.json re-computes (alpha, outside alpha,
     failing red-edge matchings, validity of every saved expansion set);
  3. the terminal model r6.bits is a complete model of r6_in.cnf (= r5_next);
  4. its red graph has the claimed clean properties;
  5. it satisfies every clause of bundle-v2/first-strengthened.cnf.
"""
import gzip, hashlib, itertools, json, sys
from pathlib import Path

REPO = Path('/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo')
W = REPO/'.ultramath/smx71kety/m8/work'
N = 58
PAIRS = list(itertools.combinations(range(N), 2))
MARKS = set(range(1, 16))
OUT = set(range(16, 58))
sys.stdout.reconfigure(line_buffering=True)


def edge(x, y):
    a, b = sorted((x, y))
    return 1 + 4*(a*(115-a)//2 + b-a-1)


def scan_cnf(path, bits=None, label=''):
    """Parse a CNF, return (nv,nc,sha256,nbad,first_bad); optionally check a model."""
    h = hashlib.sha256()
    op = gzip.open if str(path).endswith('.gz') else open
    nv = nc = None
    ncl = nbad = 0
    first_bad = None
    val = None
    cur = []
    with op(path, 'rb') as f:
        for line in f:
            h.update(line)
            if not line.strip() or line[:1] == b'c':
                continue
            if line[:1] == b'p':
                p = line.split(); nv, nc = int(p[2]), int(p[3])
                if bits is not None:
                    assert len(bits)*8 >= nv, (len(bits)*8, nv)
                    val = bytearray(nv+2)
                    for v in range(1, nv+1):
                        i = v-1
                        val[v] = bits[i//8] >> (i % 8) & 1
                continue
            for t in line.split():
                v = int(t)
                if v:
                    cur.append(v)
                else:
                    ncl += 1
                    if val is not None and not any(val[abs(l)] == (l > 0) for l in cur):
                        nbad += 1
                        if first_bad is None: first_bad = tuple(cur)
                    cur = []
    assert not cur and nv is not None and ncl == nc, (path, ncl, nc)
    if val is not None:
        print(f'  {label}: {nv} vars, {ncl} clauses, unsatisfied {nbad}'
              + ('' if not nbad else f', first {first_bad}'))
    else:
        print(f'  {label}: {nv} vars, {ncl} clauses')
    return nv, nc, h.hexdigest(), nbad, first_bad


def load_bits(path):
    return gzip.decompress(path.read_bytes())


def graph(bits):
    adj = [set() for _ in range(N)]
    for x, y in PAIRS:
        i = edge(x, y)-1
        if bits[i//8] >> (i % 8) & 1:
            adj[x].add(y); adj[y].add(x)
    return adj


def max_independent(adj, verts=None):
    """Exact maximum independent set = max clique of the complement (branch and bound)."""
    verts = list(range(N)) if verts is None else sorted(verts)
    k = {v: i for i, v in enumerate(verts)}
    n = len(verts)
    comp = [0]*n
    for v in verts:
        m = 0
        for u in verts:
            if u != v and u not in adj[v]:
                m |= 1 << k[u]
        comp[k[v]] = m
    best = 0; bestR = 0

    def expand(size, P, R):
        nonlocal best, bestR
        if not P:
            if size > best:
                best = size; bestR = R
            return
        order = []; bound = []
        Q = P; c = 0
        while Q:
            c += 1
            v = (Q & -Q).bit_length()-1
            Q &= ~comp[v]
            order.append(v); bound.append(c)
        for i in range(len(order)-1, -1, -1):
            v = order[i]
            if size + bound[i] <= best:
                return
            expand(size+1, P & comp[v], R | (1 << v))
            P &= ~(1 << v)

    expand(0, (1 << n)-1, 0)
    return best, tuple(verts[k] for k in range(n) if bestR >> k & 1)


def match_size(adj, left, right):
    matched = {}
    def aug(x, seen):
        for y in sorted(adj[x] & right):
            if y in seen: continue
            seen.add(y)
            if y not in matched or aug(matched[y], seen):
                matched[y] = x; return True
        return False
    for x in sorted(left):
        aug(x, set())
    return len(matched)


def cert(adj, label):
    deg = [len(adj[v]) for v in range(N)]
    nred = sum(1 for x, y in PAIRS if y in adj[x])
    wedges = sum(1 for x, y in PAIRS if y in adj[x] and (adj[x] & adj[y]))
    cod = {}
    bad_cod = []
    for x, y in PAIRS:
        c = len(adj[x] & adj[y])
        cod[c] = cod.get(c, 0)+1
        if c > 12: bad_cod.append((x, y, c))
    hall = []
    for x, y in PAIRS:
        if y in adj[x]:
            m = match_size(adj, adj[x]-{y}, adj[y]-{x})
            if m < 12: hall.append((x, y, m))
    alpha, wit = max_independent(adj)
    oalpha, owit = max_independent(adj, OUT)
    Wm = adj[1] | adj[2] | adj[3]
    D = set(range(N)) - Wm - {1, 2, 3}
    dalpha, dwit = max_independent(adj, D)
    r = {'label': label, 'red_edges': nred, 'min_degree': min(deg), 'max_degree': max(deg),
         'wedges': wedges, 'alpha': alpha, 'alpha_witness': list(wit),
         'outside_alpha': oalpha, 'outside_witness': list(owit),
         'max_codegree': max(cod), 'codegree_hist': dict(sorted(cod.items())),
         'n_bad_codegree': len(bad_cod), 'bad_codegree_sample': bad_cod[:5],
         'n_failing_matchings': len(hall), 'failing_matchings': hall,
         'mark_union_size': len(Wm), 'zero_in_mark_union': 0 in Wm,
         'D_size': len(D), 'alpha_D': dalpha, 'alpha_D_witness': list(dwit)}
    print(f'  {label}: edges {nred} deg[{min(deg)},{max(deg)}] wedges {wedges} alpha {alpha} '
          f'outside_alpha {oalpha} maxcodeg {max(cod)} bad-codeg {len(bad_cod)} '
          f'failing-matchings {len(hall)} |AuBuC| {len(Wm)} alpha(D) {dalpha}')
    return r


def main():
    rep = {}
    print('== round 4')
    b4 = load_bits(W/'r4.bits.gz')
    nv4, nc4, d4, nbad4, fb4 = scan_cnf(W/'r4_in.cnf', b4, 'r4 model vs r4_in.cnf')
    assert d4 == '42435826c2a89da3d87cfaaba0e613cc85a5b6689c35dc324e33b500e89de949', d4
    assert nbad4 == 0
    adj4 = graph(b4)
    rec4 = cert(adj4, 'r4 model')
    adv = json.loads((W/'r4_adv.json').read_text())
    fe_match = sorted(map(tuple, adv['failing_edges'])) == sorted((x, y) for x, y, m in rec4['failing_matchings'])
    bad = []
    for q in adv['expansion_sets']:
        q = list(q)
        if not set(q) <= OUT or len(set(q)) != len(q):
            bad.append(('domain', q)); continue
        if any(y in adj4[x] for x, y in itertools.combinations(q, 2)):
            bad.append(('not red-free', q)); continue
        nm = len(set().union(*(adj4[x] & MARKS for x in q))) if q else 0
        if len(q) - nm < 2:
            bad.append(('deficiency', q, len(q)-nm))
    print('  r4_adv.json: alpha', adv['alpha'], 'outside_alpha', adv['outside_alpha'],
          'failing_edges', len(adv['failing_edges']), 'expansion_sets', len(adv['expansion_sets']),
          'input_sha256', adv['input_sha256'])
    print('  input sha matches r4_in:', adv['input_sha256'] == d4,
          '| alpha match:', adv['alpha'] == rec4['alpha'],
          '| outside match:', adv['outside_alpha'] == rec4['outside_alpha'],
          '| failing-edge set match:', fe_match,
          '| saved expansion sets valid:', not bad, bad[:2])
    rep['round4'] = {'input_sha256': d4, 'model_bits_sha256': hashlib.sha256(b4).hexdigest(),
                     'clauses': nc4, 'vars': nv4, 'cert': rec4,
                     'adv_alpha': adv['alpha'], 'adv_outside_alpha': adv['outside_alpha'],
                     'adv_status': adv.get('status'), 'adv_input_sha256': adv['input_sha256'],
                     'adv_n_expansion_sets': len(adv['expansion_sets']),
                     'expansion_sets_valid': not bad, 'failing_edges_match': fe_match}

    print('== round 6 (terminal)')
    b6 = load_bits(W/'r6.bits.gz')
    nv6, nc6, d6, nbad6, fb6 = scan_cnf(W/'r6_in.cnf', b6, 'r6 model vs r6_in.cnf')
    assert d6 == '3aff7c8f06496d830611dc29e7f29a728acf6f8c745c77427342be9213d463ad', d6
    assert nbad6 == 0
    adj6 = graph(b6)
    rec6 = cert(adj6, 'r6 clean model')
    assert rec6['alpha'] == 16 and rec6['n_bad_codegree'] == 0 and rec6['n_failing_matchings'] == 0
    assert rec6['alpha_D'] <= 13
    wit = [13, 14, 16, 17, 27, 28, 30, 31, 34, 37, 40, 49, 50, 52, 55, 57]
    print('  documented 16-witness red-independent:',
          all(y not in adj6[x] for x, y in itertools.combinations(wit, 2)))
    print('== first-strengthened.cnf vs the terminal clean model')
    nvS, ncS, dS, nbadS, fbS = scan_cnf(REPO/'.scratch/k58-131-2026-12-03/bundle-v2/first-strengthened.cnf',
                                        b6, 'r6 model vs first-strengthened.cnf')
    assert nbadS == 0
    rep['round6'] = {'input_sha256': d6, 'vars': nv6, 'clauses': nc6,
                     'model_bits_sha256': hashlib.sha256(b6).hexdigest(), 'cert': rec6,
                     'first_strengthened_sha256': dS, 'first_strengthened_clauses': ncS,
                     'witness_ok': all(y not in adj6[x] for x, y in itertools.combinations(wit, 2))}
    Path('chain_report.json').write_text(json.dumps(rep, indent=1)+'\n')
    print('wrote chain_report.json')

main()
