#!/usr/bin/env python3
"""Build parent-1149 exact D2-outside and guarded-D3 CNF strengthenings.

The source is the independently audited, byte-identical open 1149 parent.
D2 pair constraints and D3 rainbow constraints are semantic strengthenings,
not clauses claimed to be DRAT derivations from the parent.
"""
import hashlib
import itertools
import json
from pathlib import Path
from pysat.card import CardEnc, EncType

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SOURCE = HERE / 'out/case1149-base.cnf'
OUT = HERE / 'out'
EXPECTED_SOURCE = 'b521d40df62c80ed6437892b27ef763f8dd66ec4851dc408c27f387263a5ee17'
Z17 = (0, 1, 3, 6, 7, 12, 32, 35, 36, 37, 38, 44, 46, 47, 48, 49)
BLOCK1 = tuple(range(16, 30))
SENDERS = tuple(x for x in BLOCK1 if x != 17)
U = tuple(z for z in range(58) if z not in Z17 and z not in BLOCK1)
EDGES = list(itertools.combinations(range(58), 2))
EI = {e:i for i,e in enumerate(EDGES)}
ORIENTATIONS = tuple(itertools.permutations((0, 2, 3)))


def lit(u, v, colour=1):
    return 4 * EI[tuple(sorted((u, v)))] + colour + 1


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def parse(path):
    lines = path.read_text().splitlines()
    active = [s.strip() for s in lines if s.strip() and not s.lstrip().startswith('c ')]
    hdr = active[0].split()
    assert hdr[:2] == ['p', 'cnf']
    nv, nc = map(int, hdr[2:])
    clauses = []
    for s in active[1:]:
        fields = s.split()
        assert fields[-1] == '0'
        clauses.append(tuple(map(int, fields[:-1])))
    assert len(clauses) == nc
    assert all(a != 0 and abs(a) <= nv for c in clauses for a in c)
    return nv, clauses


def check_source_semantics(source, unitset, clauseset):
    # Exact Z17=N_1(17): positives are units; other non-arm vertices have
    # negative case pins; arm vertices are excluded by root triangles.
    assert len(Z17) == 16 and len(set(Z17)) == 16
    assert len(SENDERS) == 13 and len(U) == 28 and len(set(U)) == 28
    assert not set(U) & set(Z17) and not set(U) & set(BLOCK1)
    for z in Z17:
        assert lit(17, z) in unitset, ('missing positive Z17 unit', z)
    for z in range(58):
        if z == 17 or z in Z17 or z in BLOCK1:
            continue
        assert -lit(17, z) in unitset, ('missing negative non-Z17 pin', z)
    assert lit(0, 17) in unitset
    for p in BLOCK1:
        assert lit(0, p) in unitset
        if p != 17:
            tri = frozenset((-lit(0, 17), -lit(0, p), -lit(17, p)))
            assert tri in clauseset, ('missing 17-arm triangle', p)
        for q in BLOCK1:
            if p < q:
                tri = frozenset((-lit(0, p), -lit(0, q), -lit(p, q)))
                assert tri in clauseset, ('missing arm-independence triangle', p, q)
    for p, q in itertools.combinations(SENDERS, 2):
        for u, v in ((17, p), (17, q), (p, q)):
            a, b, c = sorted((0, u, v))
            tri = frozenset((-lit(a, b), -lit(a, c), -lit(b, c)))
            assert tri in clauseset, ('D2 orientation missing', p, q, u, v)


def main():
    assert sha(SOURCE) == EXPECTED_SOURCE
    snv, source = parse(SOURCE)
    assert (snv, len(source)) == (17847, 169386)
    unitset = {c[0] for c in source if len(c) == 1}
    clauseset = {frozenset(c) for c in source}
    check_source_semantics(source, unitset, clauseset)
    raw = SOURCE.read_text().splitlines()
    header_index = next(i for i, s in enumerate(raw) if s.startswith('p '))

    nextvar = snv
    pair_added = []
    pair_records = []
    for x, y in itertools.combinations(SENDERS, 2):
        start_clauses = len(pair_added)
        start_var = nextvar
        qs = []
        for z in U:
            nextvar += 1
            v = nextvar
            a, b = lit(x, z), lit(y, z)
            qs.append(v)
            defs = [(-v, a, b), (-a, v), (-b, v)]
            pair_added.extend(defs)
        card = CardEnc.atleast(lits=qs, bound=3, top_id=nextvar,
                               encoding=EncType.seqcounter)
        cc = [tuple(c) for c in card.clauses]
        nextvar = card.nv
        pair_added.extend(cc)
        pair_records.append({
            'senders': [x, y], 'qs': qs, 'bound': 3,
            'counter_clauses': len(cc), 'first_variable': start_var + 1,
            'last_variable': nextvar,
            'first_added_clause': start_clauses,
            'clauses': len(pair_added) - start_clauses,
        })
    pair_nv = nextvar
    pair_path = OUT / 'case1149-D2-outside3.cnf'

    def emit(path, nv, added):
        lines = raw[:]
        lines[header_index] = f'p cnf {nv} {len(source) + len(added)}'
        lines.extend(' '.join(map(str, c)) + ' 0' for c in added)
        tmp = path.with_suffix(path.suffix + '.tmp')
        tmp.write_text('\n'.join(lines) + '\n')
        pnv, parsed = parse(tmp)
        assert pnv == nv and len(parsed) == len(source) + len(added)
        assert parsed[:len(source)] == source
        assert parsed[len(source):] == added
        tmp.replace(path)

    emit(pair_path, pair_nv, pair_added)

    # Retain exactly the pair clauses and append one guarded D3 block for each
    # unordered sender triple.  The six products range over all bijections
    # between the senders and non-c colours {0,2,3}.
    all_added = list(pair_added)
    triple_records = []
    for senders in itertools.combinations(SENDERS, 3):
        start_clauses = len(all_added)
        start_var = nextvar
        ts = []
        for colours in ORIENTATIONS:
            edges = [lit(17, s, d) for s, d in zip(senders, colours)]
            nextvar += 1
            t = nextvar
            ts.append(t)
            all_added.extend([(-t, a) for a in edges])
            all_added.append(tuple([-a for a in edges] + [t]))
        nextvar += 1
        rainbow = nextvar
        all_added.append(tuple([-rainbow] + ts))
        all_added.extend((-t, rainbow) for t in ts)
        qs = []
        for z in U:
            edges = [lit(s, z, 1) for s in senders]
            nextvar += 1
            q = nextvar
            qs.append(q)
            all_added.append(tuple([-q] + edges))
            all_added.extend((-a, q) for a in edges)
        card = CardEnc.atleast(lits=qs, bound=8, top_id=nextvar,
                               encoding=EncType.seqcounter)
        rawcard = [tuple(c) for c in card.clauses]
        nextvar = card.nv
        guarded = [tuple([-rainbow] + list(c)) for c in rawcard]
        all_added.extend(guarded)
        triple_records.append({
            'senders': list(senders), 'products': ts, 'rainbow': rainbow,
            'qs': qs, 'bound': 8, 'counter_clauses': len(guarded),
            'first_variable': start_var + 1, 'last_variable': nextvar,
            'first_added_clause_after_pair': start_clauses - len(pair_added),
            'clauses': len(all_added) - start_clauses,
        })
    full_path = OUT / 'case1149-D23-rainbow-full.cnf'
    emit(full_path, nextvar, all_added)
    assert len(pair_records) == 78 and len(triple_records) == 286
    assert all_added[:len(pair_added)] == pair_added
    manifest = {
        'status': 'BUILD AND SOURCE HYPOTHESIS PASS; NO SOLVER VERDICT',
        'parent_case': 1149,
        'source': str(SOURCE.relative_to(HERE)),
        'source_sha256': EXPECTED_SOURCE,
        'source_variables': snv, 'source_clauses': len(source),
        'Z17': Z17, 'Z17_card': 16, 'block1': BLOCK1,
        'senders': SENDERS, 'outside_universe': U, 'outside_card': 28,
        'all_78_D2_orientations_checked': True,
        'all_class1_independence_triangles_checked': True,
        'perfect_balance_assumed': False,
        'pair_bound': 3, 'pair_count': len(pair_records),
        'pair_added_clauses': len(pair_added),
        'pair_variables': pair_nv,
        'triple_bound': 8, 'triple_count': len(triple_records),
        'triple_orientations_per_block': 6,
        'triple_added_clauses': len(all_added) - len(pair_added),
        'pysat_encoding': 'CardEnc.atleast, EncType.seqcounter; exact OR definitions; D3 counter clauses guarded by -rainbow',
        'formulas': {
            pair_path.name: {
                'path': str(pair_path.relative_to(HERE)),
                'sha256': sha(pair_path), 'variables': pair_nv,
                'clauses': len(source) + len(pair_added),
                'added_clauses': len(pair_added),
                'bytes': pair_path.stat().st_size,
            },
            full_path.name: {
                'path': str(full_path.relative_to(HERE)),
                'sha256': sha(full_path), 'variables': nextvar,
                'clauses': len(source) + len(all_added),
                'added_clauses': len(all_added),
                'bytes': full_path.stat().st_size,
            },
        },
        'pairs': pair_records,
        'triples': triple_records,
        'scope': 'Exact semantic D2/D3 strengthenings of open parent 1149 only. No exclusion without UNSAT and full DRAT replay plus semantic transport.',
    }
    (HERE / 'outside-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps({k: v for k, v in manifest.items() if k not in ('pairs', 'triples')}, indent=2))


if __name__ == '__main__':
    main()
