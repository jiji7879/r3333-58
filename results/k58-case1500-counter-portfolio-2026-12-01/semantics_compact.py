#!/usr/bin/env python3
"""Machine checks that the compact D layer and the certified full-D layer
force exactly the same condition |(Z18\\Z17) union (Z19\\Z17)| >= 3.

Nothing here is taken on trust from a report:

  A  the 39 OR definitions q_v <-> (a_v or b_v), all 8 truth patterns each,
     re-derived from the emitted compact CNF itself;
  B  complete SAT decisions (DPLL with unit propagation) for every input
     assignment, n = 1..8, for the compact counter and for the certified Sinz
     at-most counter: satisfiable exactly when the counting bound holds;
  C  the n = 39 compact counter: every clause is matched to the template that
     produced it and each template is verified for *all* (capped prefix count,
     input) patterns -- a complete case analysis of the canonical counting
     assignment, hence the completeness (extension) direction at real size;
  D  the same for the certified Sinz at-most-36 layer over the 39 negated q
     variables, including the exact overflow argument;
  E  Kissat 4.0.4 checks on the real 39-input instances, which settle the
     soundness direction at real size:
       counter + "at most 2 true"   -> UNSAT  (no <=2 model is accepted)
       Sinz    + "at most 2 true"   -> UNSAT
       counter + "exactly {1,2,3}"  -> SAT    (a >=3 model is accepted)
       Sinz    + "exactly {1,2,3}"  -> SAT
  F  the compact formulas keep the certified branch/parent clause prefixes.
"""
import itertools
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_compact import (at_least_k_counter, sinz_at_most_k,  # noqa: E402
                           parse_cnf, write_cnf, sha, OUT, REPO)

KISSAT = HERE / "bin/kissat"
SCRATCH = HERE / ".scratch"
N = 39
K = 3


def sat(clause, true_lits):
    return any(l in true_lits for l in clause)


# --------------------------------------------------------------------- DPLL
def dpll(clauses, fixed=None):
    """Complete DPLL with unit propagation; returns a model dict or None."""
    fixed = dict(fixed or {})
    clauses = [tuple(c) for c in clauses]

    def propagate(vals):
        changed = True
        while changed:
            changed = False
            for c in clauses:
                unassigned, sat_c = [], False
                for l in c:
                    v = abs(l)
                    if v in vals:
                        if vals[v] == (l > 0):
                            sat_c = True
                            break
                    else:
                        unassigned.append(l)
                if sat_c:
                    continue
                if not unassigned:
                    return None
                if len(unassigned) == 1:
                    l = unassigned[0]
                    v, want = abs(l), l > 0
                    if v in vals:
                        if vals[v] != want:
                            return None
                    else:
                        vals[v] = want
                        changed = True
        return vals

    def rec(vals):
        vals = propagate(dict(vals))
        if vals is None:
            return None
        for c in clauses:
            if not any(abs(l) in vals and vals[abs(l)] == (l > 0) for l in c):
                v = next(abs(l) for l in c if abs(l) not in vals)
                break
        else:
            return vals
        for want in (True, False):
            nxt = dict(vals)
            nxt[v] = want
            got = rec(nxt)
            if got is not None:
                return got
        return None

    return rec(dict(fixed))


# ---------------------------------------------------------------- templates
def sinz_tagged(n, k, first_aux):
    """Tagged copy of the certified builder; clauses must match exactly."""
    xs = [-i for i in range(1, n + 1)]
    ref, _ = sinz_at_most_k(xs, first_aux, k)
    s = [[None] + [first_aux + k * i + j for j in range(k)]
         for i in range(n - 1)]
    clauses, tags = [], []
    clauses.append((-xs[0], s[0][1]))
    tags.append(("base", 0))
    for i in range(1, n - 1):
        clauses.append((-xs[i], s[i][1]))
        tags.append(("one", i))
        clauses.append((-s[i - 1][1], s[i][1]))
        tags.append(("carry1", i))
    for i in range(1, n):
        clauses.append((-xs[i], -s[i - 1][k]))
        tags.append(("over", i))
    for i in range(1, n - 1):
        for j in range(2, k + 1):
            clauses.append((-xs[i], -s[i - 1][j - 1], s[i][j]))
            tags.append(("fwd", i, j))
            clauses.append((-s[i - 1][j], s[i][j]))
            tags.append(("carryj", i, j))
    assert [tuple(c) for c in clauses] == [tuple(c) for c in ref]
    return clauses, tags, s


def counter_tagged(n, k):
    xs = list(range(1, n + 1))
    cls, nxt, tags = at_least_k_counter(xs, n + 1, k, tagged=True)
    t = {i: {j: n + 1 + k * (i - 1) + j - 1 for j in range(1, k + 1)}
         for i in range(1, n + 1)}
    return cls, tags, t


# ------------------------------------------------------------------- checks
def check_B_exhaustive():
    records = []
    for n in range(1, 9):
        for k in range(1, min(n, 3) + 1):
            xs = list(range(1, n + 1))
            cls, nxt = at_least_k_counter(xs, n + 1, k)
            for mask in range(1 << n):
                fixed = {i + 1: bool(mask >> i & 1) for i in range(n)}
                model = dpll(cls, fixed)
                assert (model is not None) == (mask.bit_count() >= k), \
                    ("at-least counter", n, k, mask)
                if model is not None:
                    assert all(any(model.get(abs(l), False) == (l > 0) for l in c)
                               for c in cls)
            records.append({"n": n, "k": k, "clauses": len(cls),
                            "state_vars": nxt - 1 - n,
                            "input_assignments_fully_decided": 1 << n})
    return records


def check_B_sinz():
    records = []
    for n in range(1, 9):
        for k in range(1, n):
            xs = [-i for i in range(1, n + 1)]
            cls, nxt = sinz_at_most_k(xs, n + 1, k)
            for mask in range(1 << n):
                # variable i carries q_i, the counter input is not q_i
                fixed = {i: not bool(mask >> (i - 1) & 1)
                         for i in range(1, n + 1)}
                model = dpll(cls, fixed)
                assert (model is not None) == (mask.bit_count() <= k), \
                    ("sinz counter", n, k, mask)
                if model is not None:
                    assert all(any(model.get(abs(l), False) == (l > 0) for l in c)
                               for c in cls)
            records.append({"n": n, "k": k, "clauses": len(cls),
                            "state_vars": nxt - 1 - n,
                            "input_assignments_fully_decided": 1 << n})
    return records


def check_C_compact_case_analysis(n=N, k=K):
    """Complete case analysis of the at-least counter at the real size."""
    cls, tags, t = counter_tagged(n, k)
    assert len(cls) == len(tags)
    patterns, bad = 0, []
    counts = {}
    for clause, tag in zip(cls, tags):
        kind = tag[0]
        counts[kind] = counts.get(kind, 0) + 1
        if kind == "base":
            for x in (False, True):
                tl = set()
                tl.add(1 if x else -1)                      # input literal 1
                for j in range(1, k + 1):
                    tl.add(t[1][j] if (1 if x else 0) >= j else -t[1][j])
                patterns += 1
                if not sat(clause, tl):
                    bad.append((list(clause), tag, x))
        elif kind in ("fwd", "carry", "revA", "revB"):
            i, j = tag[1], tag[2]
            for c in range(0, k + 2):
                for x in (False, True):
                    cnt = c + (1 if x else 0)
                    tl = {i if x else -i}
                    for m in range(1, k + 1):
                        tl.add(t[i - 1][m] if c >= m else -t[i - 1][m])
                        tl.add(t[i][m] if cnt >= m else -t[i][m])
                    patterns += 1
                    if not sat(clause, tl):
                        bad.append((list(clause), tag, c, x))
        elif kind == "unit":
            assert len(clause) == 1 and clause[0] == t[n][k]
        else:
            raise AssertionError(tag)
    return {"clauses": len(cls), "aux_vars": n * k, "patterns_checked": patterns,
            "violations": bad, "template_counts": counts,
            "unit_clause": list(cls[-1]), "unit_variable": t[n][k],
            "meaning": "every non-unit clause holds under the canonical counting "
                       "assignment for every input; the unit holds exactly when "
                       "at least k inputs are true"}


def check_D_sinz_case_analysis(n=N, k=N - K):
    """Complete case analysis of the certified Sinz at-most-k layer."""
    first = n + 1
    cls, tags, s = sinz_tagged(n, k, first)
    patterns, over = 0, []
    for clause, tag in zip(cls, tags):
        kind = tag[0]
        if kind == "base":
            for x in (False, True):                       # x = value of xs[0]
                tl = {-1 if x else 1}                     # xs[0] is the literal -1
                tl.add(s[0][1] if (1 if x else 0) >= 1 else -s[0][1])
                patterns += 1
                if not sat(clause, tl):
                    over.append(("base", x))
        elif kind in ("one", "carry1", "fwd", "carryj"):
            i = tag[1]
            for c in range(0, k + 2):
                for x in (False, True):
                    cnt = c + (1 if x else 0)
                    tl = {-(i + 1) if x else (i + 1)}      # xs[i] = -(i+1)
                    for m in range(1, k + 1):
                        tl.add(s[i - 1][m] if c >= m else -s[i - 1][m])
                        if i < n - 1:
                            tl.add(s[i][m] if cnt >= m else -s[i][m])
                    patterns += 1
                    if not sat(clause, tl):
                        over.append((tag, c, x))
        elif kind == "over":
            i = tag[1]
            for c in range(0, k + 2):
                for x in (False, True):
                    tl = {-(i + 1) if x else (i + 1)}
                    tl.add(s[i - 1][k] if c >= k else -s[i - 1][k])
                    patterns += 1
                    if not sat(clause, tl):
                        over.append(("over", i, c, x))
        else:
            raise AssertionError(tag)
    # the only unsatisfied patterns must be exactly "prefix already has k trues
    # and the next input is true", i.e. k+1 trues
    bad = [o for o in over if not (o[0] == "over" and o[2] >= k and o[3] is True)]
    return {"clauses": len(cls), "aux_vars": k * (n - 1), "bound": k,
            "patterns_checked": patterns,
            "unsatisfied_patterns": len(over),
            "unexpected_violations": bad,
            "k_plus_1_patterns": len([o for o in over if o[0] == "over"]),
            "meaning": "canonical assignment satisfies the layer exactly when at "
                       "most k of the 39 negated q variables are true, i.e. at "
                       "least 3 q are true"}


def run_kissat(name, nv, clauses, timeout=300):
    SCRATCH.mkdir(exist_ok=True)
    path = SCRATCH / f"{name}.cnf"
    write_cnf(path, nv, clauses)
    r = subprocess.run([str(KISSAT), "-q", "--time=%d" % timeout, str(path)],
                       capture_output=True, text=True)
    return {"name": name, "sha256": sha(path), "returncode": r.returncode,
            "verdict": {10: "SAT", 20: "UNSAT"}.get(r.returncode, "UNKNOWN"),
            "stdout": r.stdout.strip()[:120]}


def check_E():
    results = []
    cls, nv = at_least_k_counter(list(range(1, N + 1)), N + 1, K)
    cls_s, nv_s = sinz_at_most_k([-i for i in range(1, N + 1)], N + 1, N - K)
    atmost2 = [(-i, -j, -l)
               for i, j, l in itertools.combinations(range(1, N + 1), 3)]
    assert len(atmost2) == 9139
    exactly3 = [(1,), (2,), (3,)] + [(-i,) for i in range(4, N + 1)]
    results.append(run_kissat("compact-counter-atmost2", nv, cls + atmost2))
    results.append(run_kissat("sinz-atmost36-atmost2", nv_s, cls_s + atmost2))
    results.append(run_kissat("compact-counter-exactly3", nv, cls + exactly3))
    results.append(run_kissat("sinz-atmost36-exactly3", nv_s, cls_s + exactly3))
    return results


def check_F_prefixes():
    base_nv, base = parse_cnf(OUT / "case1500-base.cnf")
    _, pos_base = parse_cnf(OUT / "case1500-pos-base.cnf")
    _, neg_base = parse_cnf(OUT / "case1500-neg-base.cnf")
    rec = {}
    for name, brbase in (("pos", pos_base), ("neg", neg_base),
                         ("plain", base)):
        nv, cl = parse_cnf(OUT / f"case1500-{name}-compact-ge3.cnf")
        assert cl[:len(brbase)] == brbase, name
        assert cl[:len(base)] == base, name
        rec[name] = {"variables": nv, "clauses": len(cl),
                     "prefix_equals_certified_base": True,
                     "prefix_equals_branch_base": True}
    rec["parent_sha256"] = sha(OUT / "case1500-base.cnf")
    rec["parent_sha256_expected"] = (
        "56a1b08f136cf5f8343a93a9b1489cdd4223c94cd1d068f727dcc3ddf0f6ef7e")
    assert rec["parent_sha256"] == rec["parent_sha256_expected"]
    return rec


def check_A_or_layer():
    man = json.loads((HERE / "build-compact-manifest.json").read_text())
    nv, cl = parse_cnf(OUT / "case1500-plain-compact-ge3.cnf")
    layer = cl[len(cl) - man["compact_D_layer"]["clauses"]:]
    defs = layer[:117]
    recs = []
    for t in range(39):
        qv = 17847 + 1 + t
        d = [c for c in defs if qv in c or -qv in c]
        assert len(d) == 3, d
        pair_lits = [-x for c in d if len(c) == 2 for x in c if x != qv]
        assert len(pair_lits) == 2, d
        av, bv = sorted(pair_lits)
        tri = [c for c in d if len(c) == 3]
        assert len(tri) == 1 and set(tri[0]) == {av, bv, -qv}, (d, av, bv)
        for x, y, z in itertools.product((False, True), repeat=3):
            vals = {av: x, bv: y, qv: z}
            assert all(any(vals.get(abs(l), False) == (l > 0) for l in c)
                       for c in d) == (z == (x or y))
        recs.append({"q": qv, "a": av, "b": bv})
    return {"definitions": 117, "candidates": len(recs),
            "truth_patterns_checked": 39 * 8, "records": recs}


def main():
    out = {"status": "RUNNING"}
    out["A_or_layer"] = check_A_or_layer()
    out["B_compact_exhaustive_small"] = check_B_exhaustive()
    out["B_sinz_exhaustive_small"] = check_B_sinz()
    out["C_compact_n39_case_analysis"] = check_C_compact_case_analysis()
    out["D_sinz_n39_case_analysis"] = check_D_sinz_case_analysis()
    out["E_kissat_real_instance"] = check_E()
    out["F_prefixes"] = check_F_prefixes()
    verdicts = [r["verdict"] for r in out["E_kissat_real_instance"]]
    ok = (not out["C_compact_n39_case_analysis"]["violations"]
          and not out["D_sinz_n39_case_analysis"]["unexpected_violations"]
          and out["D_sinz_n39_case_analysis"]["k_plus_1_patterns"] > 0
          and verdicts == ["UNSAT", "UNSAT", "SAT", "SAT"])
    out["status"] = "PASS" if ok else "FAIL"
    (HERE / "semantics-compact.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in
                      ("status", "C_compact_n39_case_analysis",
                       "D_sinz_n39_case_analysis", "E_kissat_real_instance")},
                     indent=2))


if __name__ == "__main__":
    main()
