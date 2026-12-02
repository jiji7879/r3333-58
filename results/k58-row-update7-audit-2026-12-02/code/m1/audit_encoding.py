#!/usr/bin/env python3
"""Independent, solver-free encoding audit for Update 7, parent 1500.

This reimplements the case ordering and cubes rather than importing
sender_cases.py or near_split.py. PySAT is used only as an independent
clause-generator comparison for the frozen at-least counters. No SAT search.
"""
import os
from pathlib import Path
from itertools import combinations, product
from math import comb
import collections
import gzip
import hashlib
import json

ROOT = Path(os.environ.get("K58_REPO_ROOT", Path(__file__).resolve().parents[3])).resolve()
ROW = ROOT / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
BUNDLE = ROOT / ".scratch/k58-row-update-7/K58-row-update-7"
OPEN = BUNDLE / "1500_x18.open.json"
OUT = Path(__file__).resolve().parent / "evidence"
EXPECTED_ROW = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
EXPECTED_PARENT = "56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e"
N = 58
EDGES = list(combinations(range(N), 2))
P = 4 * len(EDGES)
CLASS0 = tuple(range(1, 16))
CLASS1 = tuple(range(16, 30))
CLASS2 = tuple(range(30, 44))
CLASS3 = tuple(range(44, 58))
OUTSIDE = CLASS0 + CLASS2 + CLASS3
SPEC2, TWIN2 = CLASS2[:5], CLASS2[5:]
SPEC3, TWIN3 = CLASS3[:5], CLASS3[5:]
GUARDS = (11598, 12076, 12554, 13032)
M = (1, 3, 6, 7, 12)


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def idx(i, j):
    if i > j:
        i, j = j, i
    assert 0 <= i < j < N
    return i * (2 * N - i - 1) // 2 + j - i - 1


def var(i, j, c):
    assert 0 <= c < 4
    return 4 * idx(i, j) + 1 + c


# Check the closed-form edge numbering against a separately built table.
EI = {e: q for q, e in enumerate(EDGES)}
for e, q in EI.items():
    assert idx(*e) == q


def parse_row():
    raw = ROW.read_bytes()
    assert sha_bytes(raw) == EXPECTED_ROW
    lines = [s for s in raw.decode().split("\n") if s.strip()]
    head = lines[0].split()
    assert head[:2] == ["p", "cnf"]
    nv, nc = int(head[2]), int(head[3])
    body = "\n".join(lines[1:]) + "\n"
    clauses = []
    for line in lines[1:]:
        t = [int(x) for x in line.split()]
        assert t[-1] == 0
        clauses.append(tuple(t[:-1]))
    assert len(clauses) == nc
    assert max(abs(x) for c in clauses for x in c) == nv
    return head, body, clauses


def positive_pins(clauses):
    pos = {}
    for c in clauses:
        if len(c) == 1 and 0 < c[0] <= P:
            v = c[0]
            e = EDGES[(v - 1) // 4]
            colour = (v - 1) % 4
            assert e not in pos
            pos[e] = colour
    return pos


def colour(pos, u, v):
    return pos.get(tuple(sorted((u, v))))


def free_sets(pos, k):
    return [s for s in combinations(CLASS0, k)
            if not any(colour(pos, u, v) == 1 for u, v in combinations(s, 2))]


def canonical_support(spec, twins, k):
    return [tuple(s) + tuple(twins[:k-j])
            for j in range(min(k, 5) + 1)
            for s in combinations(spec, j)]


def parent_cases(pos):
    for shape, ka, kc, kd in (("555", 5, 5, 5), ("455", 4, 5, 5),
                               ("545", 5, 4, 5), ("554", 5, 5, 4)):
        for a in free_sets(pos, ka):
            for c in canonical_support(SPEC2, TWIN2, kc):
                for d in canonical_support(SPEC3, TWIN3, kd):
                    yield shape, a, c, d


def parent_units(case):
    _, a, c, d = case
    ans = list(GUARDS)
    for cls, chosen in ((CLASS0, a), (CLASS2, c), (CLASS3, d)):
        chosen = set(chosen)
        ans.extend(var(17, y, 1) if y in chosen else -var(17, y, 1)
                   for y in cls)
    assert len(ans) == 47 and len(set(ans)) == 47
    return ans


def cube(x, a, c, d):
    ans = []
    for cls, chosen in ((CLASS0, a), (CLASS2, c), (CLASS3, d)):
        chosen = set(chosen)
        ans.extend(var(x, y, 1) if y in chosen else -var(x, y, 1)
                   for y in cls)
    assert len(ans) == 43 and len({abs(q) for q in ans}) == 43
    return ans


def at_most(xs, k, top):
    """The exact Sinz list emitted by near_copy.py, reimplemented here."""
    xs = list(xs)
    n = len(xs)
    if k >= n:
        return [], top
    assert 0 < k < n
    s = [[top + i*k + j + 1 for j in range(k)] for i in range(n-1)]
    top += (n-1)*k
    cl = [[-xs[0], s[0][0]]] + [[-s[0][j]] for j in range(1, k)]
    for i in range(1, n-1):
        cl += [[-xs[i], s[i][0]], [-s[i-1][0], s[i][0]]]
        for j in range(1, k):
            cl += [[-xs[i], -s[i-1][j-1], s[i][j]],
                   [-s[i-1][j], s[i][j]]]
        cl.append([-xs[i], -s[i-1][k-1]])
    cl.append([-xs[n-1], -s[n-2][k-1]])
    return cl, top


def eval_clause(c, values):
    return any(values[abs(q)] == (q > 0) for q in c)


def canonical_counter_model(xs, k, top, bits):
    """Existential extension for every input of weight at most k."""
    cl, newtop = at_most(xs, k, top)
    values = {i+1: bool(bits[i]) for i in range(len(xs))}
    # State s[i][j] iff the prefix x[0]..x[i] has at least j+1 true inputs.
    for i in range(len(xs)-1):
        prefix = sum(bits[:i+1])
        for j in range(k):
            values[top + i*k + j + 1] = prefix >= j+1
    assert len(values) == len(xs) + newtop-top
    return values, all(eval_clause(c, values) for c in cl)


def up_conflict(clauses, units):
    """Small naive unit propagator, used only for the 16 violating inputs."""
    val = {}
    for q in units:
        if abs(q) in val and val[abs(q)] != (q > 0):
            return True
        val[abs(q)] = q > 0
    changed = True
    while changed:
        changed = False
        for c in clauses:
            unknown = []
            for q in c:
                v = abs(q)
                if v not in val:
                    unknown.append(q)
                elif val[v] == (q > 0):
                    break
            else:
                if not unknown:
                    return True
                if len(unknown) == 1:
                    q = unknown[0]
                    val[abs(q)] = q > 0
                    changed = True
    return False


def check_near_counter_semantics():
    # At n=15,k=13: explicit models for all 32752 accepted input assignments,
    # and unit-propagation refutations of all 16 rejected assignments.
    n, k, top = 15, 13, 100
    xs = list(range(1, n+1))
    cl, newtop = at_most(xs, k, top)
    accepted = rejected = 0
    for bits in product((0, 1), repeat=n):
        if sum(bits) <= k:
            _, ok = canonical_counter_model(xs, k, top, bits)
            assert ok, bits
            accepted += 1
        else:
            units = [xs[i] if bits[i] else -xs[i] for i in range(n)]
            assert up_conflict(cl, units), bits
            rejected += 1
    assert (accepted, rejected) == (32752, 16)
    return {"parameters": [n, k], "accepted_with_explicit_auxiliary_model": accepted,
            "rejected_by_unit_propagation": rejected, "clauses": len(cl),
            "auxiliary_variables": newtop-top}


def reps(spec, twins, z, size):
    tin = tuple(t for t in twins if t in z)
    tout = tuple(t for t in twins if t not in z)
    out = []
    for ns in range(min(size, len(spec))+1):
        for sp in combinations(spec, ns):
            for a in range(min(size-ns, len(tin))+1):
                b = size-ns-a
                if b <= len(tout):
                    out.append((sp + tin[:a] + tout[:b],
                                comb(len(tin), a)*comb(len(tout), b)))
    assert sum(w for _, w in out) == comb(len(spec)+len(twins), size)
    return out


def exhaustively_check_reps(spec, twins, z, size):
    """Partition every subset by its S_tin x S_tout orbit, not by a script name."""
    rr = reps(spec, twins, z, size)
    tin = tuple(t for t in twins if t in z)
    tout = tuple(t for t in twins if t not in z)
    by_signature = {}
    for rep, weight in rr:
        s = set(rep)
        ns = len(s & set(spec))
        sig = (rep[:ns], len(s & set(tin)))
        assert sig not in by_signature
        by_signature[sig] = (rep, weight)
    observed = collections.Counter()
    for sub in combinations(spec+twins, size):
        s = set(sub)
        sig = (tuple(v for v in spec if v in s), len(s & set(tin)))
        observed[sig] += 1
        assert sig in by_signature
        rep, _ = by_signature[sig]
        assert len(set(rep) & set(tin)) == sig[1]
        assert len(set(rep) & set(tout)) == size-len(sig[0])-sig[1]
    assert set(observed) == set(by_signature)
    for sig, (_, weight) in by_signature.items():
        assert observed[sig] == weight
    return {"size": size, "representatives": len(rr),
            "subsets_exhaustively_partitioned": comb(14, size),
            "orbit_weight_sum": sum(w for _, w in rr)}


def level1(a_sets, z):
    c4, c5 = reps(SPEC2, TWIN2, z, 4), reps(SPEC2, TWIN2, z, 5)
    ans = []
    for a in a_sets:
        for c, w in (c5 if len(a) == 4 else c4+c5):
            ans.append((a, c, w))
    return ans


def level2(a, c, z):
    sizes = (4, 5) if len(a)+len(c) == 10 else (5,)
    return [(d, w) for size in sizes for d, w in reps(SPEC3, TWIN3, z, size)]


def write_formula(path, head, body, extra_clauses, top):
    text = f"p cnf {top} {int(head[3])+len(extra_clauses)}\n" + body
    text += "".join(" ".join(map(str, c)) + " 0\n" for c in extra_clauses)
    path.write_text(text)
    lines = path.read_text().splitlines()
    h = lines[0].split()
    assert [int(h[2]), int(h[3])] == [top, int(head[3])+len(extra_clauses)]
    got = [tuple(map(int, s.split()[:-1])) for s in lines[1:]]
    if extra_clauses:
        assert got[-len(extra_clauses):] == [tuple(c) for c in extra_clauses]
    assert max(abs(q) for c in got for q in c) <= top
    return {"path": str(path.relative_to(Path(__file__).resolve().parent)),
            "sha256": sha_file(path), "variables": top, "clauses": len(got),
            "bytes": path.stat().st_size}


def verify_frozen_guards(row_clauses):
    from pysat.card import CardEnc
    import importlib.metadata
    checks = []
    for v in range(17, 30):
        g = 11598 + 478*(v-17)
        xs = [var(v, y, 1) for y in OUTSIDE]
        assert len(xs) == 43
        enc = CardEnc.atleast(xs, bound=14, top_id=g)
        dual = CardEnc.atmost([-q for q in xs], bound=29, top_id=g)
        assert dual.clauses == enc.clauses and dual.nv == enc.nv
        generated = {tuple([-g, *c]) for c in enc.clauses}
        frozen_short = {c for c in row_clauses if -g in c and len(c) <= 4}
        assert generated == frozen_short
        assert enc.nv-g == 406 and len(enc.clauses) == 797
        support = [c for c in row_clauses if -g in c and len(c) > 4]
        assert len(support) == 1 and len(support[0]) == 72
        checks.append({"vertex": v, "guard": g, "degree_inputs": 43,
                       "at_least": 14, "degree_auxiliary": 406,
                       "degree_clauses": 797, "support_disjunctions": 1})
    all_guards = [11598+478*i for i in range(13)]
    enc = CardEnc.atleast(all_guards, bound=4, top_id=17811)
    dual = CardEnc.atmost([-q for q in all_guards], bound=9, top_id=17811)
    assert dual.clauses == enc.clauses and dual.nv == enc.nv
    frozen_global = {c for c in row_clauses if any(abs(q) >= 17812 for q in c)}
    assert set(map(tuple, enc.clauses)) == frozen_global
    assert enc.nv == 17847 and len(enc.clauses) == 67
    return {"python_sat": importlib.metadata.version("python-sat"),
            "degree_blocks": checks,
            "global_guard_counter": {"inputs": all_guards, "at_least": 4,
                                      "clauses": 67, "auxiliary": [17812, 17847],
                                      "exact_clause_set_match": True}}


def main():
    OUT.mkdir(exist_ok=True)
    head, body, row_clauses = parse_row()
    assert [int(head[2]), int(head[3])] == [17847, 169339]
    pos = positive_pins(row_clauses)
    cases = list(parent_cases(pos))
    assert len(cases) == 125248
    assert collections.Counter(c[0] for c in cases) == {"555": 11264, "455": 92160,
                                                         "545": 10912, "554": 10912}
    case = cases[1500]
    assert case == ("555", M, (32, 34, 35, 36, 37), (44, 45, 47, 48, 49))
    a_sets = sorted({c[1] for c in cases}, key=lambda s: (-len(s), s))
    assert len(a_sets) == 101
    z17 = {0} | set(case[1]) | set(case[2]) | set(case[3])
    z16 = {y for y in (0,)+OUTSIDE if colour(pos, 16, y) == 1}
    expected16 = {0, 1, 3, 6, 7, 12, *range(30, 35), *range(44, 49)}
    expected17 = {0, 1, 3, 6, 7, 12, 32, 34, 35, 36, 37, 44, 45, 47, 48, 49}
    assert z16 == expected16 and z17 == expected17
    assert len(z16 & z17) == 12 and len(z16 | z17) == 20
    for x in range(16, 21):
        assert colour(pos, 0, x) == 1

    orbit = {
        "class2": [exhaustively_check_reps(SPEC2, TWIN2, z17, k) for k in (4, 5)],
        "class3": [exhaustively_check_reps(SPEC3, TWIN3, z17, k) for k in (4, 5)]}
    l1 = level1(a_sets, z17)
    assert len(l1) == 11474 and sum(w for _, _, w in l1) == 213213
    # The full weighted A,C,D count, unlike Update 7's A,C-only 213213.
    full_weight = 11*(comb(14, 4)*comb(14, 5) +
                      comb(14, 5)*(comb(14, 4)+comb(14, 5))) + 90*comb(14, 5)**2
    assert full_weight == 448896448
    l2_representatives = sum(len(level2(a, c, z17)) for a, c, _ in l1)
    assert l2_representatives == 788697

    records_raw = OPEN.read_bytes()
    assert sha_bytes(records_raw) == "b11e0ebfd9a402aa7e37e735a7e41ab20310d27f00fa96cbabe3d9c5e0bb9e31"
    records = json.loads(records_raw)
    assert len(records) == 154 and len({r["key"] for r in records}) == 154
    for r in records:
        i, j = map(int, r["key"].split("."))
        a, c, _ = l1[i]
        d, _ = level2(a, c, z17)[j]
        assert [r["A"], r["C"], r["D"]] == [list(a), list(c), list(d)]
        zx = {0, *r["A"], *r["C"], *r["D"]}
        assert r["shared_with_17"] == len(zx & z17)
        assert r["shared_with_16"] == len(zx & z16)
    near = [r for r in records if set(r["A"]) <= set(M)]
    near_ids = {id(r) for r in near}
    far = [r for r in records if id(r) not in near_ids]
    assert (len(near), len(far)) == (144, 10)
    assert min(r["shared_with_17"] for r in near) == 10
    assert max(r["shared_with_17"] for r in near) == 14
    assert min(r["shared_with_16"] for r in near) == 10
    assert max(r["shared_with_16"] for r in near) == 16
    inside = [r for r in near if {0, *r["A"], *r["C"], *r["D"]} <= z16 | z17]
    assert len(inside) == 49
    copies = [r["key"] for r in near if {0, *r["A"], *r["C"], *r["D"]} == z16]
    assert len(copies) == 1
    assert all(len(r["A"]) in (4, 5) for r in far)
    assert all(r["C"] in ([38, 39, 40, 41], [38, 39, 40, 41, 42]) and
               r["D"] == [50, 51, 52, 53, 54] for r in far)
    assert min(r["shared_with_17"] for r in far) == 1
    assert max(r["shared_with_17"] for r in far) == 3
    assert all(r["shared_with_17"] == r["shared_with_16"] for r in far)
    by_key = {r["key"]: r for r in records}
    assert by_key["199.62"]["shared_with_17"] == 14
    assert by_key["199.62"]["shared_with_16"] == 12
    assert by_key["0.0"]["A"] == [1, 3, 5, 8, 10]
    assert by_key["0.0"]["C"] == [38, 39, 40, 41]
    assert by_key["0.0"]["D"] == [50, 51, 52, 53, 54]
    assert by_key["199.62"]["A"] == list(M)
    assert by_key["199.62"]["C"] == [32, 35, 36, 37]
    assert by_key["199.62"]["D"] == [44, 45, 46, 47, 48]

    units = parent_units(case)
    counter_inputs = [var(18, y, 1) for y in sorted(z17-{0})]
    near_counter, top = at_most(counter_inputs, 13, int(head[2]))
    assert len(counter_inputs) == 15 and len(near_counter) == 365 and top == 18029
    fresh = {abs(q) for c in near_counter for q in c if abs(q) >= 17848}
    assert fresh == set(range(17848, 18030))
    semantic_test = check_near_counter_semantics()

    formulas = {}
    formulas["parent1500"] = write_formula(OUT/"1500-parent.cnf", head, body,
                                            [(q,) for q in units], 17847)
    assert formulas["parent1500"]["sha256"] == EXPECTED_PARENT
    oldbase = ROOT / "results/k58-case1500-positive-branch-2026-12-01/out/case1500-base.cnf.gz"
    with gzip.open(oldbase, "rb") as f:
        old_raw = f.read()
    assert old_raw == (OUT/"1500-parent.cnf").read_bytes()
    f18_extra = [(q,) for q in units] + near_counter
    formulas["F18"] = write_formula(OUT/"1500_x18-F18.cnf", head, body, f18_extra, top)
    for key in ("0.0", "199.62"):
        r = by_key[key]
        extra = f18_extra + [(q,) for q in cube(18, r["A"], r["C"], r["D"])]
        formulas["case"+key] = write_formula(OUT/f"1500_x18_case{key}.cnf",
                                               head, body, extra, top)

    assert formulas["F18"]["sha256"] == "ee7eecdfc71516bb00debdef3a575f6ff05c41618cadc3b6dca792004fada6f1"
    assert formulas["case0.0"]["sha256"] == "b6db08dcaee42e44a05b579e9ea2907f5a9170ba8684f71e302605f6bb142a7e"
    assert formulas["case199.62"]["sha256"] == "648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e"

    # Distinguish the earlier 50-positive-placement/D-layer object by its
    # actual clauses. It shares the exact parent prefix but is not F18.
    old_positive = ROOT / "results/k58-case1500-positive-branch-2026-12-01/out/case1500-pos-D2-union-ge3.cnf.gz"
    with gzip.open(old_positive, "rb") as f:
        positive_raw = f.read()
    assert sha_bytes(positive_raw) == "4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441"
    positive_lines = positive_raw.decode().splitlines()
    ph = positive_lines[0].split()
    assert [int(ph[2]), int(ph[3])] == [19254, 172256]
    positive_clauses = [tuple(map(int, s.split()[:-1])) for s in positive_lines[1:]]
    own_parent_lines = (OUT/"1500-parent.cnf").read_text().splitlines()
    own_parent_clauses = [tuple(map(int, s.split()[:-1])) for s in own_parent_lines[1:]]
    assert positive_clauses[:169386] == own_parent_clauses
    placement_units = positive_clauses[169386:169436]
    assert len(placement_units) == 50
    assert all(len(c) == 1 and c[0] > 0 for c in placement_units)
    assert len({c[0] for c in placement_units}) == 50
    assert len(positive_clauses[169436:]) == 2820
    separate_positive = {"sha256": sha_bytes(positive_raw), "variables": 19254,
                         "clauses": 172256, "shared_parent_clauses": 169386,
                         "positive_placement_units": 50, "D_layer_clauses": 2820,
                         "distinction": "No F18 at-most-13 near counter and no 43-literal 199.62 neighbourhood cube; a different encoding/object."}

    guard = verify_frozen_guards(row_clauses)
    identity = {
        "status": "PASS: structural identities only; no solver verdict",
        "row": {"path": str(ROW.relative_to(ROOT)), "sha256": EXPECTED_ROW,
                "variables": 17847, "clauses": 169339},
        "open_json_sha256": sha_bytes(records_raw),
        "parent_case": {"index": 1500, "shape_A_C_D": case,
                        "units": units, "unit_count": 47,
                        "Z16": sorted(z16), "Z17": sorted(z17),
                        "intersection": sorted(z16 & z17), "union": sorted(z16 | z17)},
        "enumeration": {"parent_cases": len(cases), "A_sets": len(a_sets),
                        "level1_representatives": len(l1),
                        "level1_weight_sum_A_C": sum(w for _, _, w in l1),
                        "level2_representatives_if_all_split": l2_representatives,
                        "full_weight_A_C_D": full_weight},
        "orbit_partition_checks": orbit,
        "record_partition": {"total": len(records), "near_A_subset_M": len(near),
                             "far_complement": len(far), "near_inside_Z16_union_Z17": len(inside),
                             "exact_copies_of_16": copies,
                             "near_shared17_range": [10, 14], "near_shared16_range": [10, 16],
                             "far_shared_ranges": [1, 3],
                             "far_C_values": sorted({tuple(r["C"]) for r in far}),
                             "far_D_values": sorted({tuple(r["D"]) for r in far}),
                             "shared17_shared16_histogram": [
                                 {"pair": list(k), "count": v} for k, v in sorted(collections.Counter(
                                     (r["shared_with_17"], r["shared_with_16"]) for r in records).items())]},
        "near_guard": {"physical_inputs": counter_inputs,
                       "meaning": "at most 13 colour-1 neighbours in Z17 minus root; root is separately pinned colour 1",
                       "top_before": 17847, "top_after": top,
                       "fresh_range": [17848, 18029], "clauses": len(near_counter),
                       "finite_semantics_check": semantic_test},
        "frozen_guards": guard,
        "formulas": formulas,
        "separate_earlier_positive_object": separate_positive,
        "scope": "The 154 records are retimed/open records, not proofs or a complete cover ledger. The separate 50-positive-placement/D-layer formula is not the F18 cube."
    }
    (OUT/"identity.json").write_text(json.dumps(identity, indent=2) + "\n")
    literals = {key: {"A": r["A"], "C": r["C"], "D": r["D"],
                      "cube": cube(18, r["A"], r["C"], r["D"])}
                for key, r in by_key.items() if key in ("0.0", "199.62")}
    (OUT/"named-cube-literals.json").write_text(json.dumps(literals, indent=2)+"\n")
    print(json.dumps(identity, indent=2))


if __name__ == "__main__":
    main()
