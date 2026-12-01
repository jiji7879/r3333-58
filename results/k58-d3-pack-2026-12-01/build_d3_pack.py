#!/usr/bin/env python3
r"""Build the "D3" constraint pack for a second-sender case of K58 row 00457a253b04.

MATHEMATICS (one Lean theorem; no new mathematical lemma is claimed here)
-----------------------------------------------------------------------
`K58.lemmaD_three_58` (lean/K58/LemmaD.lean) says: for a triangle-free
4-edge-colouring of K_58, a centre x, a colour c, and a function p with
  hD : for every d in D,  d != c  and  x != p d  and  chi(x, p d) = d,
  |D| = 3,
we have
  24 <= |N_c(x) union |_{d in D} N_c(p d)|.

For a second-sender case of row 00457a253b04 the centre is x = 17, the colour
is c = 1, and the case units pin

  Z17 := N_1(17) = {0} union A union C union D        (|Z17| = 16, shape 555)

because the row has the unit literals chi(0,v) = 1 for every v in {16,...,29}
and the triangle clauses on (0,u,v), which force chi(u,v) != 1 for all pairs
u,v in {17,18,19,20}.  Both are checked literally by this script.

Hence for any three vertices p,q,r joined to 17 in pairwise distinct colours
among {0,2,3} the theorem gives, with D = {0,2,3},

  |(Z_p union Z_q union Z_r) \ Z17| >= 24 - |Z17| = 8.        (D3)

This is the k = 3 instance of Lemma D.  The existing case-1500 D layer uses
only the k = 2 instance (outside union >= 3), i.e. `no_two_near_copy`.

Colour distinctness at 17 is NOT removable (it is the hD hypothesis of the
k = 3 form), so the pack is generated per colour triple: the 6 permutations of
(0,2,3) on the three edges (17,18), (17,19), (17,20).  Each branch is a plain
restriction of the exact parent, and the 6 branches together cover every model
in which those three edges are rainbow.

SEMANTICS OF THE EXTENSION
--------------------------
The added clauses introduce only fresh variables:
  * q_v <-> (chi(18,v)=1 or chi(19,v)=1 or chi(20,v)=1) for the 38 candidates
    v outside Z17 union {17,18,19,20}   (all 16 truth patterns checked);
  * a counter asserting #{v : q_v} >= 8: an at-least-k suffix counter carrying
    BOTH implications, checked exhaustively for small parameters and at the
    real size on boundary inputs.
Every model of a branch extends to a model of the strengthened branch by
assigning the fresh variables their defining predicates; conversely every model
of the strengthened branch restricts to a model of the branch.  The extension
is exactly equivalent, not one-sided.

No CNF is weakened, no unit is dropped, and no timeout/SAT/UNKNOWN is treated
as evidence.  A branch verdict is reported only after a full
`drat-trim -p -U -W -I` replay against the exact branch CNF.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
ENCODER = REPO / "results/k58-pin-node-closures-2026-11-30/code/k58m7.py"
ROW_SHA = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
ROW_SHAPE = (17847, 169339)
COLOUR = 1
CENTRE = 17
PARTNERS = (18, 19, 20)
EDGES = list(itertools.combinations(range(58), 2))
EI = {e: i for i, e in enumerate(EDGES)}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


K = load_module("frozen_case_encoder", ENCODER)


def lit(u, v, c=COLOUR):
    assert u != v
    return 4 * EI[tuple(sorted((u, v)))] + c + 1


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def parse_cnf(path):
    lines = [s.strip() for s in path.read_text().splitlines()
             if s.strip() and not s.lstrip().startswith("c ")]
    tag, kind, nv, nc = lines[0].split()
    assert (tag, kind) == ("p", "cnf")
    clauses = []
    for line in lines[1:]:
        fields = line.split()
        assert fields[-1] == "0"
        clauses.append(tuple(map(int, fields[:-1])))
    assert len(clauses) == int(nc)
    return int(nv), clauses


# --------------------------------------------------------------------------
# at-least-k suffix counter with BOTH implications
# --------------------------------------------------------------------------

def at_least_k_counter(xs, first_aux, k):
    """Exact suffix counter: a[i][j] <-> "at least j of xs[i:] are true"."""
    n = len(xs)
    assert 1 <= k <= n
    a = {}
    nxt = first_aux
    for i in range(n):
        for j in range(1, min(k, n - i) + 1):
            a[(i, j)] = nxt
            nxt += 1
    clauses = []

    def truth(i, j):
        if j == 0:
            return True
        if i >= n or j > n - i:
            return False
        return a[(i, j)]

    def add(*ls):
        out = []
        for x in ls:
            if x is True:
                return
            if x is False:
                continue
            out.append(x)
        clause = tuple(dict.fromkeys(out))
        if len(clause) == 0:
            clauses.append(())
        elif not any(-x in clause for x in clause):
            clauses.append(clause)

    def neg(x):
        if x is True:
            return False
        if x is False:
            return True
        return -x

    for i in range(n):
        for j in range(1, min(k, n - i) + 1):
            curt = a[(i, j)]
            up_l = truth(i + 1, j - 1)
            up_c = truth(i + 1, j)
            add(neg(xs[i]), neg(up_l), curt)     # x_i & A_{j-1}(i+1) -> A_j(i)
            add(neg(up_c), curt)                 # A_j(i+1) -> A_j(i)
            add(-curt, xs[i], up_c)              # A_j(i) -> x_i or A_j(i+1)
            add(-curt, up_l, up_c)               # A_j(i) -> A_{j-1}(i+1) or A_j(i+1)
    out = truth(0, k)
    assert out is not True and out is not False
    clauses.append((out,))          # assert the bound
    return clauses, nxt, out


def aux_var(first, n, k, i, j):
    return first + sum(min(k, n - t) for t in range(i)) + (j - 1)


# --------------------------------------------------------------------------
# propagation / DPLL used by the semantics checks
# --------------------------------------------------------------------------

def propagate(clauses, assign):
    assign = dict(assign)
    changed = True
    while changed:
        changed = False
        for clause in clauses:
            unassigned = 0
            last = 0
            sat = False
            for l in clause:
                v = abs(l)
                if v in assign:
                    if assign[v] == (l > 0):
                        sat = True
                        break
                else:
                    unassigned += 1
                    last = l
            if sat:
                continue
            if unassigned == 0:
                return None
            if unassigned == 1:
                assign[abs(last)] = last > 0
                changed = True
    return assign


def satisfied(clause, assign):
    return any(abs(l) in assign and assign[abs(l)] == (l > 0) for l in clause)


def dpll(clauses, assign):
    res = propagate(clauses, assign)
    if res is None:
        return None
    assign = res
    if all(satisfied(c, assign) for c in clauses):
        return assign
    var = None
    for clause in clauses:
        if not satisfied(clause, assign):
            for l in clause:
                if abs(l) not in assign:
                    var = abs(l)
                    break
            if var is not None:
                break
    assert var is not None
    for val in (True, False):
        a2 = dict(assign)
        a2[var] = val
        got = dpll(clauses, a2)
        if got is not None:
            return got
    return None


def exhaustive_small_counter():
    """All inputs, all k, n <= 7: satisfiable over aux exactly when >= k true."""
    records = []
    for n in range(1, 8):
        xs = list(range(1, n + 1))
        for k in range(1, n + 1):
            clauses, nxt, out = at_least_k_counter(xs, n + 1, k)
            aux = list(range(n + 1, nxt))
            for xmask in range(1 << n):
                fixed = {i + 1: bool(xmask >> i & 1) for i in range(n)}
                sol = dpll(clauses, fixed)
                cnt = bin(xmask).count("1")
                assert (sol is not None) == (cnt >= k), (n, k, xmask, cnt, sol is not None)
                if sol is not None:
                    assert sol[out] is True
            records.append({"n": n, "k": k, "aux_vars": len(aux), "clauses": len(clauses),
                            "input_assignments": 1 << n,
                            "check": "DPLL over aux for every input assignment",
                            "projection": "satisfiable iff at least k inputs are true"})
    return records


# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", type=int, default=1553)
    ap.add_argument("--expect-base-sha", default=None)
    ap.add_argument("--out", default="out")
    ap.add_argument("--skip-small", action="store_true")
    args = ap.parse_args()
    out = HERE / args.out
    out.mkdir(exist_ok=True)

    nv, row = K.parse_cnf(ROW)
    assert (nv, len(row)) == ROW_SHAPE, (nv, len(row))
    assert sha(ROW) == ROW_SHA
    cases = K.case_list(row)
    case = cases[args.case]
    units = list(K.case_pins(case))
    assert len(units) == 47 and len(set(units)) == 47

    raw = ROW.read_text().splitlines()
    h = next(i for i, line in enumerate(raw) if line.startswith("p "))
    body = "\n".join(line.strip() for line in raw[h + 1:] if line.strip()) + "\n"
    assert body.count("\n") == len(row)
    base_text = f"p cnf {nv} {len(row) + 47}\n" + body + "".join(f"{u} 0\n" for u in units)
    base = out / f"case{args.case}-base.cnf"
    base.write_text(base_text)
    base_sha = sha(base)
    if args.expect_base_sha:
        assert base_sha == args.expect_base_sha, (base_sha, args.expect_base_sha)

    # ---------------- structural audit of the theorem hypotheses -------
    row_units = {c[0] for c in row if len(c) == 1}
    rowset = {frozenset(c) for c in row}
    zset = (0,) + tuple(case[1]) + tuple(case[2]) + tuple(case[3])
    assert len(zset) == 16 and len(set(zset)) == 16
    outside = list(range(1, 16)) + list(range(30, 58))
    assert len(outside) == 43
    uset = set(units)
    for y in outside:
        assert (lit(CENTRE, y) if y in set(zset) else -lit(CENTRE, y)) in uset
    for y in zset:
        if y != 0:
            assert lit(CENTRE, y) in uset
    assert lit(17, 0) in row_units
    for v in PARTNERS:
        assert lit(0, v) in row_units
    for u, v in itertools.combinations((CENTRE,) + PARTNERS, 2):
        assert frozenset((-lit(0, u), -lit(0, v), -lit(u, v))) in rowset
        assert -lit(u, v) not in row_units
    assert all(v not in set(zset) for v in PARTNERS)
    # the triangle-freeness hypothesis hG of every Lemma D statement, checked
    # as literal clause presence over the whole K_58 vertex set
    tri_total = tri_missing = 0
    for i, j, k in itertools.combinations(range(58), 3):
        for c in range(4):
            cl = frozenset((-lit(i, j, c), -lit(i, k, c), -lit(j, k, c)))
            tri_total += 1
            if cl not in rowset:
                tri_missing += 1
    assert tri_missing == 0, tri_missing

    candidates = tuple(v for v in range(58)
                       if v not in set(zset) | {CENTRE} | set(PARTNERS))
    n_cand = len(candidates)
    threshold = 24 - len(zset)
    assert threshold == 8 and n_cand == 38, (threshold, n_cand)

    if args.skip_small:
        small = []
    else:
        print("exhaustive small counter check (n <= 7, all k) ...", flush=True)
        small = exhaustive_small_counter()
        print(f"  {len(small)} (n,k) families exhaustive OK", flush=True)

    audit = {
        "case_id": args.case,
        "case_tuple": [case[0]] + [list(x) for x in case[1:]],
        "base_sha256": base_sha, "row_sha256": ROW_SHA,
        "base_variables": nv, "base_clauses": len(row) + 47,
        "Z17": sorted(zset), "Z17_size": len(zset),
        "centre": CENTRE, "colour": COLOUR, "partners": list(PARTNERS),
        "units_chi_0_v_eq_1": [lit(0, v) for v in (CENTRE,) + PARTNERS],
        "triangle_clauses": [[-lit(0, u), -lit(0, v), -lit(u, v)]
                             for u, v in itertools.combinations((CENTRE,) + PARTNERS, 2)],
        "triangle_clauses_all_present": {"checked": tri_total, "missing": tri_missing,
                                         "note": "4 * C(58,3) clauses; hG is literally in the CNF"},
        "conclusion": ("units chi(0,u)=1 with the triangle clauses force chi(u,v)!=1 for "
                       "every pair u,v in {17,18,19,20}; hence 18,19,20 are non-colour-1 "
                       "neighbours of 17 in every model, and Z17 = {0} u A u C u D"),
    }

    manifest = {
        "status": "BUILD + SEMANTICS; no solver verdict",
        "theorem": "K58.lemmaD_three_58 (lean/K58/LemmaD.lean)",
        "constraint": (f"|(Z18 u Z19 u Z20) \\ Z17| >= {threshold} in every model whose "
                       "chi(17,18), chi(17,19), chi(17,20) are pairwise distinct"),
        "colour_split": "6 permutations of (0,2,3) on the three partner edges",
        "candidates": list(candidates), "candidate_count": n_cand,
        "audit": audit,
    }
    branch_records = []
    counter_check = None
    for perm in itertools.permutations((0, 2, 3)):
        pins = [lit(CENTRE, 18, perm[0]), lit(CENTRE, 19, perm[1]), lit(CENTRE, 20, perm[2])]
        assert len(set(pins)) == 3
        tag = "".join(map(str, perm))
        plain = out / f"case{args.case}-rainbow{tag}-plain.cnf"
        plain.write_text(f"p cnf {nv} {len(row) + 47 + 3}\n" + body
                         + "".join(f"{u} 0\n" for u in units)
                         + "".join(f"{p} 0\n" for p in pins))
        pnv, pcl = parse_cnf(plain)
        assert pnv == nv
        assert pcl[:len(row) + 47] == [tuple(c) for c in row] + [(u,) for u in units]
        assert [c[0] for c in pcl[len(row) + 47:]] == pins

        first_aux = nv + 1
        q = {v: first_aux + i for i, v in enumerate(candidates)}
        added = []
        for v in candidates:
            a, b, c3, qv = lit(18, v), lit(19, v), lit(20, v), q[v]
            defs = [(-a, qv), (-b, qv), (-c3, qv), (a, b, c3, -qv)]
            for av, bv, cv, qval in itertools.product((False, True), repeat=4):
                vals = {a: av, b: bv, c3: cv, qv: qval}
                assert all(satisfied(cl, vals) for cl in defs) == (qval == (av or bv or cv)), \
                    (v, av, bv, cv, qval)
            added.extend(defs)
        counter_start = first_aux + n_cand
        counter, counter_next, out_lit = at_least_k_counter(
            [q[v] for v in candidates], counter_start, threshold)
        added.extend(counter)

        if counter_check is None:
            xs = [q[v] for v in candidates]
            trials = {0: [()], 1: [tuple(candidates[:1])],
                      3: [tuple(candidates[i] for i in (5, 30, 37))],
                      7: [tuple(candidates[:7]), tuple(candidates[31:])],
                      8: [tuple(candidates[:8]), tuple(candidates[30:])],
                      9: [tuple(candidates[:9])], 37: [tuple(candidates[:37])],
                      38: [tuple(candidates)]}
            bad = []
            for count, sets in trials.items():
                for chosen in sets:
                    vals = {q[v]: (v in chosen) for v in candidates}
                    fixed = [(x,) if vals[x] else (-x,) for x in xs]
                    if count >= threshold:
                        suffix = [0] * (n_cand + 1)
                        for i in range(n_cand - 1, -1, -1):
                            suffix[i] = suffix[i + 1] + (1 if vals[xs[i]] else 0)
                        ext = dict(vals)
                        for i in range(n_cand):
                            for j in range(1, min(threshold, n_cand - i) + 1):
                                ext[aux_var(counter_start, n_cand, threshold, i, j)] = suffix[i] >= j
                        ext[out_lit] = True
                        if not all(satisfied(cl, ext) for cl in counter):
                            bad.append(("witness_fail", count, sorted(chosen)))
                    else:
                        if propagate(counter + fixed, {}) is not None:
                            bad.append(("no_conflict", count, sorted(chosen)))
            assert not bad, bad
            counter_check = {
                "inputs": n_cand, "threshold": threshold,
                "encoder": "at-least-k suffix counter, both implications",
                "aux_vars": counter_next - counter_start, "clauses": len(counter),
                "small_parameter_exhaustive": small,
                "real_size_trials": {str(k): len(v) for k, v in trials.items()},
                "outcome": ("every tested input with >= 8 true q has an explicit satisfying "
                            "state assignment; every tested input with <= 7 true q is refuted "
                            "by unit propagation"),
                "dual_sinz_reference_aux_vars": (n_cand - 1) * (n_cand - threshold),
            }
        maxvar = counter_next - 1
        text = (f"p cnf {maxvar} {len(row) + 47 + 3 + len(added)}\n" + body
                + "".join(f"{u} 0\n" for u in units)
                + "".join(f"{p} 0\n" for p in pins)
                + "".join(" ".join(map(str, cl)) + " 0\n" for cl in added))
        strong = out / f"case{args.case}-rainbow{tag}-d3.cnf"
        strong.write_text(text)
        snv, scl = parse_cnf(strong)
        assert snv == maxvar
        assert scl[:len(row) + 47 + 3] == [tuple(c) for c in row] + [(u,) for u in units] \
            + [(p,) for p in pins]
        assert scl[len(row) + 47 + 3:] == [tuple(c) for c in added]
        assert all(abs(l) <= maxvar for cl in scl for l in cl)
        branch_records.append({
            "permutation": list(perm), "pins": pins,
            "plain_cnf": str(plain.relative_to(HERE)), "plain_sha256": sha(plain),
            "plain_variables": nv, "plain_clauses": len(row) + 47 + 3,
            "d3_cnf": str(strong.relative_to(HERE)), "d3_sha256": sha(strong),
            "d3_variables": maxvar, "d3_clauses": len(scl),
            "d3_added_clauses": len(added),
            "q_variables": [first_aux, first_aux + n_cand - 1],
            "counter_variables": [counter_start, maxvar],
        })
        print(f"branch {tag}: plain {sha(plain)[:12]}  d3 {sha(strong)[:12]} "
              f"({maxvar} vars, {len(scl)} clauses)", flush=True)

    manifest["branches"] = branch_records
    manifest["counter_check"] = counter_check
    manifest["or_layer"] = {"candidates": n_cand, "clauses": 4 * n_cand,
                            "truth_patterns_checked_per_candidate": 16}
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("wrote", HERE / "manifest.json")


if __name__ == "__main__":
    main()
