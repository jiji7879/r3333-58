#!/usr/bin/env python3
"""Independent structural and finite-semantic audit of the two 1149 CNFs.

This does not invoke the builder and uses a closed-form DIMACS edge map.
The SAT calls here test only finite encoding semantics, not the K58 target.
"""
import hashlib
import itertools
import json
import random
from pathlib import Path
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
M = json.loads((HERE / 'outside-manifest.json').read_text())
SOURCE = HERE / 'out/case1149-base.cnf'
PAIR = HERE / 'out/case1149-D2-outside3.cnf'
FULL = HERE / 'out/case1149-D23-rainbow-full.cnf'
Z17 = tuple(M['Z17'])
BLOCK1 = tuple(M['block1'])
SENDERS = tuple(M['senders'])
U = tuple(M['outside_universe'])
ORIENTATIONS = tuple(itertools.permutations((0, 2, 3)))


def edge_index(i, j):
    assert i < j
    return i * (2 * 58 - i - 1) // 2 + (j - i - 1)


def lit(u, v, colour=1):
    i, j = sorted((u, v))
    return 4 * edge_index(i, j) + colour + 1


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def parse(path):
    lines = path.read_text().splitlines()
    active = [s.strip() for s in lines if s.strip() and not s.lstrip().startswith('c ')]
    h = active[0].split()
    assert h[:2] == ['p', 'cnf']
    nv, nc = map(int, h[2:])
    clauses = []
    for s in active[1:]:
        a = s.split()
        assert a[-1] == '0'
        clauses.append(tuple(map(int, a[:-1])))
    assert len(clauses) == nc
    assert all(v and abs(v) <= nv for c in clauses for v in c)
    return nv, clauses


def normalized_counter(card, qs):
    aux = sorted({abs(a) for c in card for a in c} - set(qs))
    numbering = {v: i + 1 for i, v in enumerate(qs)}
    numbering.update({v: len(qs) + i + 1 for i, v in enumerate(aux)})
    norm = [tuple(numbering[abs(a)] * (1 if a > 0 else -1) for a in c)
            for c in card]
    return norm, aux


def q_assumptions(qs, chosen):
    return [q if i in chosen else -q for i, q in enumerate(qs)]


def main():
    # Verify the closed-form map against a separately enumerated list.
    explicit = list(itertools.combinations(range(58), 2))
    for i, (u, v) in enumerate(explicit):
        assert edge_index(u, v) == i

    assert sha(SOURCE) == M['source_sha256']
    snv, source = parse(SOURCE)
    pnv, pair = parse(PAIR)
    fnv, full = parse(FULL)
    assert pnv == M['formulas'][PAIR.name]['variables']
    assert fnv == M['formulas'][FULL.name]['variables']
    assert sha(PAIR) == M['formulas'][PAIR.name]['sha256']
    assert sha(FULL) == M['formulas'][FULL.name]['sha256']
    assert len(pair) == M['formulas'][PAIR.name]['clauses']
    assert len(full) == M['formulas'][FULL.name]['clauses']
    assert pair[:len(source)] == source and full[:len(source)] == source
    assert len(pair) - len(source) == 16536
    assert len(full) - len(source) == 145522
    pair_extra = pair[len(source):]
    assert full[len(source):len(pair)] == pair_extra
    extra = full[len(pair):]
    assert len(extra) == 128986

    # Re-derive all physical D hypotheses from units/triangles in the source.
    units = {c[0] for c in source if len(c) == 1}
    cset = {frozenset(c) for c in source}
    for z in Z17:
        assert lit(17, z) in units
    for z in range(58):
        if z != 17 and z not in Z17 and z not in BLOCK1:
            assert -lit(17, z) in units
    for p in BLOCK1:
        assert lit(0, p) in units
        if p != 17:
            assert frozenset((-lit(0, 17), -lit(0, p), -lit(17, p))) in cset
        for q in BLOCK1:
            if p < q:
                assert frozenset((-lit(0, p), -lit(0, q), -lit(p, q))) in cset

    pos = 0
    canonical = None
    fresh_pair = set()
    for x, y in itertools.combinations(SENDERS, 2):
        qs = []
        for z in U:
            block = pair_extra[pos:pos + 3]
            pos += 3
            a, b = lit(x, z), lit(y, z)
            candidates = set(map(abs, block[0])) - {a, b}
            assert len(candidates) == 1
            q = candidates.pop()
            qs.append(q)
            fresh_pair.add(q)
            assert q > snv and block == [(-q, a, b), (-a, q), (-b, q)]
            # Independently exhaust the truth table of this OR equivalence.
            for av, bv, qv in itertools.product((False, True), repeat=3):
                values = {a: av, b: bv, q: qv, -a: not av, -b: not bv, -q: not qv}
                sat = all(any(values[l] for l in c) for c in block)
                assert sat == (qv == (av or bv))
        card = pair_extra[pos:pos + 128]
        pos += 128
        assert len(card) == 128
        norm, aux = normalized_counter(card, qs)
        assert len(aux) == 75
        assert all(v > snv for v in aux)
        assert min(aux) > max(qs)
        fresh_pair.update(aux)
        if canonical is None:
            canonical = norm
            canonical_qs = list(range(1, len(U) + 1))
        else:
            assert norm == canonical, (x, y, 'non-isomorphic pair counter')
    assert pos == len(pair_extra)
    assert len(fresh_pair) == pnv - snv == 8034

    # Independently decide the canonical 28-input pair counter.  Exhaust all
    # 3,683 assignments of weight <=3, then test every larger weight and random
    # boundary patterns.  Auxiliaries remain existential.
    solver = Solver(bootstrap_with=canonical)
    pair_checks = 0
    for k in range(4):
        for chosen in itertools.combinations(range(len(U)), k):
            verdict = solver.solve(assumptions=q_assumptions(canonical_qs, set(chosen)))
            assert verdict == (k >= 3), (k, chosen, verdict)
            pair_checks += 1
    rng = random.Random(1149003)
    for k in list(range(4, 29)) + [3] * 128 + [2] * 128:
        chosen = set(rng.sample(range(len(U)), k))
        verdict = solver.solve(assumptions=q_assumptions(canonical_qs, chosen))
        assert verdict == (k >= 3), (k, verdict)
        pair_checks += 1
    solver.delete()

    # D3 blocks: exact six-product rainbow OR, ternary outside OR, and one
    # counter guarded by -rainbow on every clause.
    pos = 0
    canonical3 = None
    first_block = None
    first_info = None
    fresh3 = set()
    for senders in itertools.combinations(SENDERS, 3):
        start = pos
        ts = []
        for colours in ORIENTATIONS:
            edges = [lit(17, s, d) for s, d in zip(senders, colours)]
            block = extra[pos:pos + 4]
            pos += 4
            t = -block[0][0]
            assert t > pnv
            ts.append(t)
            fresh3.add(t)
            assert block == [(-t, a) for a in edges] + [tuple([-a for a in edges] + [t])]
        rainbow = -extra[pos][0]
        pos += 1
        assert rainbow > pnv and extra[pos - 1] == tuple([-rainbow] + ts)
        assert extra[pos:pos + 6] == [(-t, rainbow) for t in ts]
        pos += 6
        fresh3.add(rainbow)
        qs = []
        for z in U:
            edges = [lit(s, z, 1) for s in senders]
            q = -extra[pos][0]
            pos += 1
            assert q > pnv and extra[pos - 1] == tuple([-q] + edges)
            assert extra[pos:pos + 3] == [(-a, q) for a in edges]
            pos += 3
            qs.append(q)
            fresh3.add(q)
        card = extra[pos:pos + 308]
        pos += 308
        assert len(card) == 308 and all(c[0] == -rainbow for c in card)
        rawcard = [c[1:] for c in card]
        norm, aux = normalized_counter(rawcard, qs)
        assert len(aux) == 160 and min(aux) > max(qs)
        assert all(v > pnv for v in aux)
        fresh3.update(aux)
        if canonical3 is None:
            canonical3 = norm
            first_block = extra[start:pos]
            first_info = (senders, rainbow, qs)
        else:
            assert norm == canonical3, (senders, 'non-isomorphic triple counter')
    assert pos == len(extra)
    assert len(fresh3) == fnv - pnv == 55770

    senders, rainbow, qs = first_info
    solver = Solver(bootstrap_with=first_block)
    pattern_checks = 0
    rng = random.Random(1149008)

    def colour_assumptions(colours):
        return [lit(17, s, d) if d == chosen else -lit(17, s, d)
                for s, chosen in zip(senders, colours) for d in (0, 2, 3)]

    for colours in itertools.product((0, 2, 3), repeat=3):
        active = len(set(colours)) == 3
        ca = colour_assumptions(colours)
        allq = q_assumptions(qs, set(range(len(U))))
        assert solver.solve(assumptions=ca + allq + [rainbow]) == active
        assert solver.solve(assumptions=ca + allq + [-rainbow]) == (not active)
        pattern_checks += 2
        samples = [set(range(k)) for k in (0, 7, 8, 28)]
        samples += [set(rng.sample(range(len(U)), k)) for k in (7, 7, 8, 8)]
        for chosen in samples:
            verdict = solver.solve(assumptions=ca + q_assumptions(qs, chosen))
            assert verdict == ((not active) or len(chosen) >= 8), (colours, len(chosen), verdict)
            pattern_checks += 1

    # Complete low boundary through weight four for one active orientation;
    # randomized weights 5--8 plus samples of every accepting weight.
    ca = colour_assumptions((0, 2, 3))
    triple_checks = 0
    for k in range(5):
        for chosen in itertools.combinations(range(len(U)), k):
            assert not solver.solve(assumptions=ca + q_assumptions(qs, set(chosen)))
            triple_checks += 1
    for k in [5, 6, 7] * 128 + [8] * 512 + list(range(8, 29)):
        chosen = set(rng.sample(range(len(U)), k))
        verdict = solver.solve(assumptions=ca + q_assumptions(qs, chosen))
        assert verdict == (k >= 8), (k, verdict)
        triple_checks += 1
    solver.delete()

    receipt = {
        'status': 'PASS',
        'source_sha256': M['source_sha256'],
        'pair_sha256': sha(PAIR), 'full_sha256': sha(FULL),
        'source_prefix_clauses': len(source),
        'edge_map_pairs_cross_checked': len(explicit),
        'pair_or_definitions': 78 * 28,
        'pair_counter_networks_isomorphic': 78,
        'pair_counter_fresh_aux_per_block': 75,
        'pair_semantic_q_assignments_checked': pair_checks,
        'pair_complete_low_boundary': 'all C(28,0)+...+C(28,3)=3683 assignments',
        'triple_product_indicators': 286 * 6,
        'triple_or_definitions': 286 * 28,
        'triple_counter_networks_isomorphic': 286,
        'triple_counter_fresh_aux_per_block': 160,
        'rainbow_and_colour_pattern_semantic_checks': pattern_checks,
        'triple_active_boundary_checks': triple_checks,
        'triple_complete_checked_low_boundary': 'all assignments of weights 0 through 4; weights 5--7 randomized, never claimed exhaustive',
        'fresh_variables_d3': len(fresh3),
        'scope': 'Finite encoding verification only; no SAT/UNSAT verdict for either K58 formula and no exclusion.',
    }
    (HERE / 'outside-verify.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
