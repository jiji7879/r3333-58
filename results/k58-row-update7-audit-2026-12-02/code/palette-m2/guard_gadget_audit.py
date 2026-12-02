#!/usr/bin/env python3
"""Independent guard/catalogue-gadget audit for near record 199.62.

No SAT solver is called.  The only full CNF read is the accepted guard-0/U
artifact.  The near-base colour permutation itself is deliberately NOT checked
here; that is the separate physical-base obligation.  This script establishes
exact guard orbits and an explicit valuation transfer for the added gadget.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("K58_PALETTE_ROOT", HERE.parents[2])).resolve()
PRIOR = ROOT / ".ultramath/smx5jyx8o/m6"
ROW = ROOT / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
FIXED00 = PRIOR / "near199_62_fixed00_U.cnf"
MANIFEST = PRIOR / "manifest_fixed24.json"
ROW_SHA = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
BASE_SHA = "648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e"
FIXED00_SHA = "cdbf4f28f95a3a374d513aeff46d11f94c3d40c1cea0148170f8884ab023f93f"
EDGES = list(itertools.combinations(range(58), 2))
EI = {e: i for i, e in enumerate(EDGES)}
NONROOT = (0, 2, 3)                 # internal Fin-4 colour IDs; colour 1 fixed
A, C, D = range(1, 16), range(30, 44), range(44, 58)
PARENT = ((1, 3, 6, 7, 12), (32, 34, 35, 36, 37), (44, 45, 47, 48, 49))
CUBE = ((1, 3, 6, 7, 12), (32, 35, 36, 37), (44, 45, 46, 47, 48))
GUARD_UNITS = (11598, 12076, 12554, 13032)
DC = (0, 0, 1, 1, 2, 2, 2, 1, 0, 2, 0, 1, 0, 1, 2, 0)
TRADE = {21, 22, 28, 31, 37, 38, 44, 47, 88, 91, 104, 107, 140, 143, 188, 191}
EXPECTED_H = (2, 4, 5, 8, 9, 10, 11, 13, 14, 15, 19, 20, 21, 22, 23,
              24, 25, 26, 27, 28, 29, 30, 31, 33, 34, 38, 39, 40, 41,
              42, 43, 49, 50, 51, 52, 53, 54, 55, 56, 57)
LOCAL_PERMS = list(itertools.permutations(range(3)))  # lexicographic image order

# Independent transcription of the finite certificates in
# R4333Lean/CriticalTemplatePaletteSymmetry.lean.  Entry code maps i to e(i).
U_VERTEX_MAPS = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14),
    (0, 8, 6, 14, 11, 3, 13, 5, 10, 2, 12, 4, 1, 9, 7),
    (2, 1, 14, 13, 7, 4, 11, 8, 5, 6, 9, 10, 0, 3, 12),
    (2, 0, 6, 4, 10, 8, 14, 12, 1, 3, 5, 7, 9, 11, 13),
    (1, 4, 14, 11, 3, 6, 12, 9, 7, 2, 8, 13, 5, 0, 10),
    (1, 5, 2, 6, 13, 9, 14, 10, 4, 0, 7, 3, 8, 12, 11),
)
T_VERTEX_MAPS = (
    (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14),
    (7, 8, 1, 14, 10, 5, 12, 3, 11, 4, 13, 2, 6, 9, 0),
    (1, 3, 9, 11, 7, 12, 6, 13, 10, 8, 2, 0, 5, 14, 4),
    (4, 9, 0, 13, 8, 12, 5, 1, 3, 14, 7, 10, 6, 2, 11),
    (2, 7, 13, 8, 0, 6, 12, 10, 4, 1, 11, 14, 5, 3, 9),
    (9, 13, 14, 10, 1, 6, 5, 2, 7, 3, 0, 4, 12, 11, 8),
)


def var(u: int, v: int, c: int) -> int:
    return 4 * EI[min(u, v), max(u, v)] + 1 + c


def decode_edge(a: int) -> tuple[int, int, int]:
    u, v = EDGES[(a - 1) // 4]
    return u, v, (a - 1) % 4


def guards() -> list[tuple[int, int, int]]:
    out = []
    for d in NONROOT:
        for e in NONROOT:
            for f in NONROOT:
                if f != d and f != e:
                    out.append((d, e, f))
    assert len(out) == 12
    return out


GUARDS = guards()
RAINBOW_REP = (0, 2, 3)              # accepted generator's guard 2
EQUAL_REP = (0, 0, 2)                # accepted generator's guard 0


def orientation_units(g: tuple[int, int, int]) -> list[int]:
    d, e, _ = g
    return [var(18, 16, d), var(18, 17, e)]


def template(kind: str) -> tuple[tuple[int, ...], ...]:
    assert kind in ("U", "T")
    mat = []
    for i in range(15):
        row = []
        for j in range(15):
            c = DC[i ^ j]
            if kind == "T" and 16 * min(i, j) + max(i, j) in TRADE:
                c = (0, 2, 1)[c]
            row.append(c)
        mat.append(tuple(row))
    return tuple(mat)


MATS = {"U": template("U"), "T": template("T")}


def sinz_at_most(xs: list[int], k: int, top: int) -> tuple[list[list[int]], int]:
    if k >= len(xs):
        return [], top
    s = [[top + 1 + i * k + j for j in range(k)] for i in range(len(xs) - 1)]
    top += (len(xs) - 1) * k
    ans = [[-xs[0], s[0][0]]] + [[-s[0][j]] for j in range(1, k)]
    for i in range(1, len(xs) - 1):
        ans.extend(([-xs[i], s[i][0]], [-s[i - 1][0], s[i][0]]))
        for j in range(1, k):
            ans.extend(([-xs[i], -s[i - 1][j - 1], s[i][j]],
                        [-s[i - 1][j], s[i][j]]))
        ans.append([-xs[i], -s[i - 1][k - 1]])
    ans.append([-xs[-1], -s[-1][k - 1]])
    return ans, top


def text_clause(c: list[int] | tuple[int, ...]) -> str:
    return " ".join(map(str, c)) + " 0\n"


def build_base() -> tuple[str, list[int], list[int], list[int]]:
    raw = ROW.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == ROW_SHA
    text = raw.decode("ascii")
    lines = text.splitlines(keepends=True)
    assert lines[0] == "p cnf 17847 169339\n"
    row_body = "".join(lines[1:])
    row_clauses = [tuple(map(int, line.split()[:-1])) for line in lines[1:]]
    row_units = [c[0] for c in row_clauses if len(c) == 1]
    z = set().union(*map(set, PARENT))
    parent = list(GUARD_UNITS)
    for cls, chosen in zip((A, C, D), PARENT):
        parent += [var(17, y, 1) if y in chosen else -var(17, y, 1) for y in cls]
    counter, top = sinz_at_most([var(18, y, 1) for y in sorted(z)], 13, 17847)
    assert (top, len(counter), len(parent)) == (18029, 365, 47)
    cube = []
    for cls, chosen in zip((A, C, D), CUBE):
        cube += [var(18, y, 1) if y in chosen else -var(18, y, 1) for y in cls]
    assert len(cube) == 43
    body = row_body + "".join(f"{u} 0\n" for u in parent)
    body += "".join(text_clause(c) for c in counter)
    body += "".join(f"{u} 0\n" for u in cube)
    base = f"p cnf {top} {len(row_clauses) + 47 + 365 + 43}\n" + body
    assert (top, len(row_clauses) + 455) == (18029, 169794)
    assert hashlib.sha256(base.encode()).hexdigest() == BASE_SHA
    return base, row_units, parent, cube


def eligible_hosts(row_units: list[int], parent: list[int], cube: list[int],
                   g: tuple[int, int, int]) -> tuple[int, ...]:
    f = g[2]
    units = set(row_units + parent + cube + orientation_units(g))
    positive: dict[tuple[int, int], set[int]] = {}
    for lit in units:
        if not 0 < lit <= 4 * len(EDGES):
            continue
        u, v, c = decode_edge(lit)
        positive.setdefault((u, v), set()).add(c)
    assert all(len(cs) == 1 for cs in positive.values())
    ans = []
    for v in range(58):
        if v == 18 or -var(18, v, f) in units:
            continue
        fixed = positive.get((min(18, v), max(18, v)), set())
        if fixed and f not in fixed:
            continue
        ans.append(v)
    return tuple(ans)


def make_gadget(mat: tuple[tuple[int, ...], ...], hosts: tuple[int, ...],
                forbidden: int, *, first_var: int = 18030, q: int = 18,
                edge_var=var, arm_var=lambda v: var(18, v, 0),
                mvar=None) -> tuple[list[tuple[int, ...]], dict]:
    """One-hot, injective, arm-contained colour-preserving embedding.

    For custom toy calls, edge_var(u,v,c), arm_var(v), and mvar(i,v) supply
    atoms.  For actual calls the arm colour is overridden below.
    """
    n, m = len(mat), len(hosts)
    if mvar is None:
        mvar = lambda i, v: first_var + m * i + hosts.index(v)
    palette = tuple(c for c in range(4) if c != forbidden)
    cl: list[tuple[int, ...]] = []
    for i in range(n):
        cl.append(tuple(mvar(i, v) for v in hosts))
        for u, v in itertools.combinations(hosts, 2):
            cl.append((-mvar(i, u), -mvar(i, v)))
    for v in hosts:
        for i, j in itertools.combinations(range(n), 2):
            cl.append((-mvar(i, v), -mvar(j, v)))
    for i in range(n):
        for v in hosts:
            cl.append((-mvar(i, v), arm_var(v)))
    for i, j in itertools.combinations(range(n), 2):
        c = palette[mat[i][j]]
        for u, v in itertools.combinations(hosts, 2):
            cl.append((-mvar(i, u), -mvar(j, v), edge_var(u, v, c)))
            cl.append((-mvar(i, v), -mvar(j, u), edge_var(u, v, c)))
    counts = {
        "at_least_one": n,
        "local_at_most_one": n * (m * (m - 1) // 2),
        "injective": m * (n * (n - 1) // 2),
        "arm_membership": n * m,
        "internal_colour_both_orders": 2 * (n * (n - 1) // 2) * (m * (m - 1) // 2),
    }
    assert len(cl) == sum(counts.values())
    assert len({mvar(i, v) for i in range(n) for v in hosts}) == n * m
    return cl, counts


def actual_gadget(g: tuple[int, int, int], kind: str) -> tuple[list[tuple[int, ...]], dict]:
    f = g[2]
    return make_gadget(MATS[kind], EXPECTED_H, f,
                       arm_var=lambda v: var(18, v, f))


def evaluate(c: tuple[int, ...] | list[int], values: dict[int, bool]) -> bool:
    return any(values.get(abs(lit), False) == (lit > 0) for lit in c)


def canonical(c: tuple[int, ...] | list[int]) -> tuple[int, ...]:
    return tuple(sorted(c, key=lambda x: (abs(x), x < 0)))


def representative(g: tuple[int, int, int]) -> tuple[int, int, int]:
    return RAINBOW_REP if g[0] != g[1] else EQUAL_REP


def host_perms():
    for images in itertools.permutations(NONROOT):
        p = {1: 1}
        p.update(zip(NONROOT, images))
        yield p


def perm_name(p: dict[int, int]) -> str:
    return ",".join(f"{c}->{p[c]}" for c in NONROOT)


def find_perm(source, target) -> dict[int, int]:
    hits = [p for p in host_perms()
            if tuple(p[c] for c in source) == target]
    assert len(hits) == 1
    return hits[0]


def local_palette_perm(f: int, p: dict[int, int]) -> tuple[int, ...]:
    fp = p[f]
    source = tuple(c for c in range(4) if c != f)
    target = tuple(c for c in range(4) if c != fp)
    tau = tuple(target.index(p[c]) for c in source)
    assert tau in LOCAL_PERMS
    return tau


def vertex_map(kind: str, tau: tuple[int, ...]) -> tuple[int, ...]:
    code = LOCAL_PERMS.index(tau)
    return (U_VERTEX_MAPS if kind == "U" else T_VERTEX_MAPS)[code]


def audit_palette_certificates() -> dict:
    checks = 0
    for kind, maps in (("U", U_VERTEX_MAPS), ("T", T_VERTEX_MAPS)):
        mat = MATS[kind]
        for code, (tau, e) in enumerate(zip(LOCAL_PERMS, maps)):
            assert sorted(e) == list(range(15))
            for i, j in itertools.combinations(range(15), 2):
                assert mat[e[i]][e[j]] == tau[mat[i][j]], (kind, code, i, j)
                checks += 1
    # A deliberately non-palette-symmetric toy matrix shows why the certified
    # U/T fact is necessary and cannot be replaced by a general aesthetic claim.
    toy = ((0, 0, 0), (0, 0, 1), (0, 1, 0))
    tau = LOCAL_PERMS[2]  # swap local colours 0 and 1
    assert not any(all(toy[e[i]][e[j]] == tau[toy[i][j]]
                       for i, j in itertools.combinations(range(3), 2))
                   for e in itertools.permutations(range(3)))
    return {"ordered_edge_checks": checks, "types": 2, "colour_permutations_each": 6,
            "negative_non_palette_symmetric_K3_rejected": True}


def source_model(g: tuple[int, int, int], kind: str) -> dict[int, bool]:
    """A positive control for the added guard+gadget only, not a near-base model."""
    d, e, f = g
    hosts = EXPECTED_H
    image = hosts[:15]
    mat = MATS[kind]
    a: dict[int, bool] = {}
    # Give all four colour atoms exact-one values on every edge that can occur
    # in the guard, arm or selected internal subgraph.
    relevant = {(min(18, v), max(18, v)) for v in (16, 17) + hosts}
    relevant |= {(min(u, v), max(u, v)) for u, v in itertools.combinations(image, 2)}
    for u, v in relevant:
        chosen = 1
        if (u, v) in {(16, 18), (17, 18)}:
            chosen = d if u == 16 else e
        elif 18 in (u, v) and (v if u == 18 else u) in image:
            chosen = f
        elif u in image and v in image:
            i, j = image.index(u), image.index(v)
            chosen = tuple(c for c in range(4) if c != f)[mat[i][j]]
        for c in range(4):
            a[var(u, v, c)] = c == chosen
    for i in range(15):
        for j, v in enumerate(hosts):
            a[18030 + 40 * i + j] = v == image[i]
    return a


def transfer_values(a: dict[int, bool], p: dict[int, int], kind: str,
                    tau: tuple[int, ...]) -> dict[int, bool]:
    b: dict[int, bool] = {}
    # Transfer every assigned physical edge atom, including false values.
    by_edge: dict[tuple[int, int], dict[int, bool]] = {}
    for atom, value in a.items():
        if atom > 4 * len(EDGES):
            continue
        u, v, c = decode_edge(atom)
        by_edge.setdefault((u, v), {})[c] = value
    for (u, v), colours in by_edge.items():
        for c, value in colours.items():
            b[var(u, v, p[c])] = value
    e = vertex_map(kind, tau)
    # beta(M(e(i),v)) = alpha(M(i,v)); equivalently
    # beta(M(k,v)) = alpha(M(e^-1(k),v)).  This is a fresh target valuation,
    # not an assertion that the original M assignment survives unchanged.
    for i in range(15):
        for j in range(40):
            b[18030 + 40 * e[i] + j] = a[18030 + 40 * i + j]
    return b


def audit_orbits_and_transfers() -> dict:
    all_g = set(GUARDS)
    assert len({g for g in all_g if representative(g) == RAINBOW_REP}) == 6
    assert len({g for g in all_g if representative(g) == EQUAL_REP}) == 6
    for p in host_perms():
        image = {tuple(p[c] for c in g) for g in all_g}
        assert image == all_g
    orbit_records = []
    transfer_records = []
    seen_perms = set()
    for source in GUARDS:
        target = representative(source)
        p = find_perm(source, target)
        seen_perms.add(tuple(p[c] for c in NONROOT))
        orbit_records.append({"source": GUARDS.index(source), "source_def": source,
                              "target": GUARDS.index(target), "target_def": target,
                              "host_permutation": perm_name(p)})
        for kind in ("U", "T"):
            f, fp = source[2], target[2]
            assert p[f] == fp
            tau = local_palette_perm(f, p)
            e = vertex_map(kind, tau)
            alpha = source_model(source, kind)
            source_clauses, source_counts = actual_gadget(source, kind)
            assert all(evaluate([c], alpha) for c in orientation_units(source))
            assert all(evaluate(c, alpha) for c in source_clauses)
            beta = transfer_values(alpha, p, kind, tau)
            target_clauses, target_counts = actual_gadget(target, kind)
            assert source_counts == target_counts
            assert sum(beta[18030 + 40 * i + j]
                       for i in range(15) for j in range(40)) == 15
            assert all(evaluate([c], beta) for c in orientation_units(target))
            bad = [c for c in target_clauses if not evaluate(c, beta)]
            assert not bad, (source, target, kind, tau, bad[:1])
            transfer_records.append({
                "source_guard": GUARDS.index(source), "target_guard": GUARDS.index(target),
                "kind": kind, "local_palette_permutation_images": tau,
                "local_palette_code": LOCAL_PERMS.index(tau),
                "vertex_map": e, "source_gadget_clauses_satisfied": len(source_clauses),
                "target_gadget_clauses_satisfied": len(target_clauses),
            })
    assert len(seen_perms) == 6
    return {
        "orbits": {"rainbow_guard_indices": [2, 3, 4, 7, 8, 9],
                   "equal_colour_guard_indices": [0, 1, 5, 6, 10, 11],
                   "representatives": {"rainbow": 2, "equal_colour": 0}},
        "guard_mappings": orbit_records,
        "all_six_host_permutations_seen": True,
        "successful_full_artifact_transfers": len(transfer_records),
        "transfers": transfer_records,
    }


def audit_naive_literal_failure() -> dict:
    """Guard 0/U -> guard 5/U by swapping host colours 0 and 2.

    Keeping M fixed maps guard, host membership and injectivity correctly, but
    the local palette is swapped.  It is not a clause-set automorphism.
    """
    source, target = GUARDS[0], GUARDS[5]
    p = find_perm(source, target)
    tau = local_palette_perm(source[2], p)
    kind = "U"
    source_clauses, _ = actual_gadget(source, kind)
    target_clauses, _ = actual_gadget(target, kind)
    target_set = {canonical(c) for c in target_clauses}

    def rename(lit: int) -> int:
        if lit < -4 * len(EDGES) or lit > 4 * len(EDGES):
            return lit  # fresh M variables stay numerically fixed
        u, v, c = decode_edge(abs(lit))
        out = var(u, v, p[c])
        return out if lit > 0 else -out

    mismatches = []
    for c in source_clauses:
        image = tuple(rename(lit) for lit in c)
        if canonical(image) not in target_set:
            mismatches.append((c, image))
    expected_bad_local_pairs = sum(tau[MATS[kind][i][j]] != MATS[kind][i][j]
                                   for i, j in itertools.combinations(range(15), 2))
    expected = expected_bad_local_pairs * 2 * (40 * 39 // 2)
    assert len(mismatches) == expected
    alpha = source_model(source, kind)
    beta_naive = transfer_values(alpha, p, kind, LOCAL_PERMS[0])
    false_naive = [c for c in target_clauses if not evaluate(c, beta_naive)]
    assert false_naive
    beta_good = transfer_values(alpha, p, kind, tau)
    assert all(evaluate(c, beta_good) for c in target_clauses)
    damaged = dict(beta_good)
    # Damage the colour of the internal host edge used by local vertices 0,1.
    u, v = EXPECTED_H[0], EXPECTED_H[1]
    # Select the currently true colour on this assigned host edge.
    chosen = next(c for c in range(4) if damaged[var(u, v, c)])
    alternative = next(c for c in range(4) if c != target[2] and c != chosen)
    damaged[var(u, v, chosen)] = False
    damaged[var(u, v, alternative)] = True
    assert not all(evaluate(c, damaged) for c in target_clauses)
    return {
        "source_guard": 0, "target_guard": 5, "kind": kind,
        "host_permutation": perm_name(p), "induced_local_permutation": tau,
        "mapped_gadget_clause_mismatches_with_M_fixed": len(mismatches),
        "expected_from_changed_local_colour_edges": expected,
        "first_source_clause": mismatches[0][0],
        "first_unmatched_image_clause": mismatches[0][1],
        "naive_M_valuation_false_target_clauses": len(false_naive),
        "first_naive_false_target_clause": false_naive[0],
        "explicit_vertex_reextension_satisfies_all": True,
        "one_changed_used_host_edge_rejected": True,
    }


def audit_toy_gadget() -> dict:
    """Exhaust all 3-colourings/injections on K4 against a K3 local pattern."""
    mat = ((0, 0, 1), (0, 0, 2), (1, 2, 0))
    hosts = (0, 1, 2, 3)
    pairs = list(itertools.combinations(hosts, 2))
    edge_var = lambda u, v, c: 1000 + 10 * pairs.index((u, v)) + c
    mvar = lambda i, v: 1 + 4 * i + v
    arm_var = lambda v: 500 + v
    clauses, _ = make_gadget(mat, hosts, 3, edge_var=edge_var,
                             arm_var=arm_var, mvar=mvar)
    injections = list(itertools.permutations(hosts, 3))
    tested = positive = 0
    for colours in itertools.product(range(3), repeat=6):
        actual = dict(zip(pairs, colours))
        expected = any(all(actual[tuple(sorted((image[i], image[j])))] == mat[i][j]
                           for i, j in itertools.combinations(range(3), 2))
                       for image in injections)
        found = False
        for image in injections:
            values = {500 + v: True for v in hosts}
            for (u, v), c in actual.items():
                for k in range(3):
                    values[edge_var(u, v, k)] = k == c
            for i in range(3):
                for v in hosts:
                    values[mvar(i, v)] = image[i] == v
            if all(evaluate(c, values) for c in clauses):
                found = True
                break
        assert found == expected, (colours, found, expected)
        positive += found
        tested += 1
    return {"K4_three_colourings": tested, "injections_examined_per_colouring": 24,
            "positive_colourings": positive, "clauses_per_instance": len(clauses),
            "direct_embedding_equivalence_exhaustive": True}


def audit_full_representative(base: str) -> dict:
    raw = FIXED00.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == FIXED00_SHA
    actual = raw.decode("ascii")
    lines = actual.splitlines()
    assert lines[0] == "p cnf 18629 350111"
    base_lines = base.splitlines()
    assert len(base_lines) == 169795
    assert lines[1:169795] == base_lines[1:]
    tail = [tuple(map(int, line.split()[:-1])) for line in lines[169795:]]
    assert len(tail) == 180317
    assert [list(c) for c in tail[:2]] == [[u] for u in orientation_units(GUARDS[0])]
    gadget, counts = actual_gadget(GUARDS[0], "U")
    assert len(gadget) == 180315
    assert tail[2:] == gadget
    added_body = "".join(f"{u} 0\n" for u in orientation_units(GUARDS[0]))
    added_body += "".join(text_clause(c) for c in gadget)
    return {
        "sha256": FIXED00_SHA, "header": lines[0],
        "near_base_prefix_clauses_byte_compared_after_ascii_decode": 169794,
        "orientation_units_replayed": 2, "gadget_clauses_replayed_in_exact_order": 180315,
        "counts": counts, "fresh_M_first": 18030, "fresh_M_last": 18629,
        "added_tail_sha256": hashlib.sha256(added_body.encode()).hexdigest(),
        "full_clause_lines": len(lines) - 1,
    }


def audit_root_pin_obstruction(row_units: list[int]) -> dict:
    """Every nonidentity palette move sends a near model outside Near.

    If alpha satisfies exact-one and the positive root unit colour c, then its
    pi-recolouring makes colour pi(c), not c, true on that root edge.  The
    unchanged target still contains the positive unit for c.  This is a direct
    implication about the exact formula, not an inference from solver status.
    """
    units = set(row_units)
    witness_vertex = {0: 1, 2: 30, 3: 44}
    root_examples = []
    for v in range(1, 58):
        c = 0 if v in A else 1 if v in range(16, 30) else 2 if v in C else 3
        required = var(0, v, c)
        assert required in units
        assert sum(var(0, v, k) in units for k in range(4)) == 1
        if v in (1, 16, 30, 44):
            root_examples.append({"root_edge": [0, v], "colour": c, "positive_unit": required})
    assert len(root_examples) == 4
    records = []
    for p in host_perms():
        if all(p[c] == c for c in NONROOT):
            continue
        moved = [c for c in NONROOT if p[c] != c]
        assert moved
        c = moved[0]
        v = witness_vertex[c]
        required = var(0, v, c)
        mapped = var(0, v, p[c])
        assert required in units and mapped != required
        assert sum(var(0, v, k) in units for k in range(4)) == 1
        records.append({"host_permutation": perm_name(p), "root_edge": [0, v],
                        "source_and_target_positive_unit": required,
                        "colour_after_recolouring": p[c],
                        "true_literal_after_recolouring": mapped,
                        "target_positive_unit_is_falsified": True})
    assert len(records) == 5
    return {
        "conclusion": "no nonidentity simultaneous non-root colour permutation gives the assumed Near-to-Near arbitrary-model transfer",
        "reason": "frozen positive root-edge pins use each literal class colour and remain unchanged in Near",
        "all_57_root_edges_have_exactly_one_positive_colour_unit": True,
        "representative_root_units": root_examples,
        "all_five_nonidentity_permutations": records,
        "does_not_assert_SAT_or_UNSAT": True,
    }


def main() -> None:
    base, row_units, parent, cube = build_base()
    manifest = json.loads(MANIFEST.read_text())
    assert manifest["near_base_sha256"] == BASE_SHA and len(manifest["branches"]) == 24
    host_records = []
    for i, g in enumerate(GUARDS):
        h = eligible_hosts(row_units, parent, cube, g)
        assert h == EXPECTED_H
        records = [b for b in manifest["branches"] if b["orientation"]["index"] == i]
        assert len(records) == 2
        for b, kind in zip(records, ("U", "T")):
            assert b["kind"] == kind and tuple(b["host_vertices"]) == h
            assert (b["hosts"], b["map_first"], b["map_last"], b["top"]) == (40, 18030, 18629, 18629)
            assert (b["added_orientation_units"], b["added_gadget_clauses"], b["total_clauses"]) == (2, 180315, 350111)
            d, e, f = g
            assert (b["orientation"]["d"], b["orientation"]["e"], b["orientation"]["f"]) == (d, e, f)
        host_records.append({"guard": i, "def": g, "host_count": len(h)})
    result = {
        "scope": "exact guard/gadget quotient plus a focused root-pin negative control for the required base transfer",
        "row_sha256": ROW_SHA, "near_base_sha256": BASE_SHA,
        "root_pin_obstruction": audit_root_pin_obstruction(row_units),
        "common_eligible_hosts": EXPECTED_H,
        "manifest_guards_checked": host_records,
        "palette_certificates": audit_palette_certificates(),
        "toy_gadget": audit_toy_gadget(),
        "orbits_and_transfers": audit_orbits_and_transfers(),
        "naive_literal_negative_control": audit_naive_literal_failure(),
        "full_guard0_U_representative": audit_full_representative(base),
        "solver_calls": 0,
        "abstract_guard_gadget_orbit_representatives_NOT_A_NEAR_COVER": [[2, "U"], [2, "T"], [0, "U"], [0, "T"]],
        "validated_S3_reduced_near_cover": None,
        "not_claimed": ["near-base colour symmetry", "SAT or UNSAT", "DRAT transfer",
                        "record 199.62 closure", "parent closure", "F18 cover", "Ramsey advance"],
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
