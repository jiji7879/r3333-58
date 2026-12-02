#!/usr/bin/env python3
"""Exact F_18/F_19/F_20 symmetry audit for K58 row 00457a253b04.

Read-only inputs; outputs are confined to this member directory.  This is a
structural/exhaustive toy audit, not a SAT solve of a near or far case.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import os
from pathlib import Path
from typing import Iterable

from pysat.card import CardEnc

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("K58_REPO_ROOT", HERE.parents[2])).resolve()
ROW = ROOT / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
EXPECTED_ROW_SHA256 = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
N = 58
EDGES = list(itertools.combinations(range(N), 2))
EDGE_INDEX = {e: i for i, e in enumerate(EDGES)}
P = 4 * len(EDGES)
A = list(range(1, 16))
B = list(range(16, 30))
C = list(range(30, 44))
D = list(range(44, 58))
OUTSIDE_B = A + C + D
CLASS0_FIRST_AUX = 6613
SENDER_FIRST_GUARD = 11598
SENDER_STRIDE = 478
SENDER_FIRST_CLAUSE = 145053
SENDER_BLOCK_CLAUSES = 1863
SENDER_THRESHOLD_CLAUSES = 797
GLOBAL_FIRST_CLAUSE = 169272
ROW_TOP = 17847
PARENT_INDEX = 1500
PARENT_A = (1, 3, 6, 7, 12)
PARENT_C = (32, 34, 35, 36, 37)
PARENT_D = (44, 45, 47, 48, 49)
PARENT_Z = tuple(sorted(PARENT_A + PARENT_C + PARENT_D))
NEAR_A = (1, 3, 6, 7, 12)
NEAR_C = (32, 35, 36, 37)
NEAR_D = (44, 45, 46, 47, 48)
FAR_A = (1, 3, 5, 8, 10)
FAR_C = (38, 39, 40, 41)
FAR_D = (50, 51, 52, 53, 54)


def var(x: int, y: int, colour: int) -> int:
    return 4 * EDGE_INDEX[tuple(sorted((x, y)))] + 1 + colour


def edge_of(lit: int) -> tuple[int, int, int]:
    q = abs(lit) - 1
    x, y = EDGES[q // 4]
    return x, y, q % 4


def canonical(clause: Iterable[int]) -> tuple[int, ...]:
    return tuple(sorted(clause))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_row():
    raw = ROW.read_bytes()
    assert sha256_bytes(raw) == EXPECTED_ROW_SHA256
    text = raw.decode("ascii")
    lines = text.splitlines()
    assert lines[0] == "p cnf 17847 169339"
    clauses = [tuple(map(int, line.split()[:-1])) for line in lines[1:] if line]
    assert len(clauses) == 169339
    assert all(line.split()[-1] == "0" for line in lines[1:] if line)
    # There are no comments/blank lines; rebuilding preserves the exact bytes.
    rebuilt = lines[0] + "\n" + "".join(
        " ".join(map(str, clause)) + " 0\n" for clause in clauses
    )
    assert rebuilt == text
    return raw, clauses


def sender_guard(v: int) -> int:
    assert 17 <= v <= 29
    return SENDER_FIRST_GUARD + SENDER_STRIDE * (v - 17)


def sender_clause_range(v: int) -> range:
    start = SENDER_FIRST_CLAUSE + SENDER_BLOCK_CLAUSES * (v - 17)
    return range(start, start + SENDER_BLOCK_CLAUSES)


def vertex_permutation(sigma: dict[int, int], v: int) -> int:
    return sigma.get(v, v)


def blockwise_literal_map(lit: int, sigma: dict[int, int]) -> int:
    """Natural candidate automorphism: edge vars + complete class-1 blocks.

    Every other auxiliary variable is left fixed.  Thus this deliberately does
    not hide failures in the class-0 and global order-dependent networks.
    Variables above ROW_TOP (the F_x Sinz counters) are also left fixed.
    """
    sign = -1 if lit < 0 else 1
    a = abs(lit)
    if a <= P:
        x, y, colour = edge_of(a)
        x = vertex_permutation(sigma, x)
        y = vertex_permutation(sigma, y)
        return sign * var(x, y, colour)
    for v in range(17, 30):
        g = sender_guard(v)
        if g <= a <= g + 477:
            w = vertex_permutation(sigma, v)
            return sign * (a - g + sender_guard(w))
    return sign * a


def mapped_set(clauses, sigma):
    return {canonical(blockwise_literal_map(l, sigma) for l in c) for c in clauses}


def mismatches(clauses, sigma):
    target = {canonical(c) for c in clauses}
    bad = []
    for i, clause in enumerate(clauses):
        image = canonical(blockwise_literal_map(l, sigma) for l in clause)
        if image not in target:
            bad.append((i, clause, image))
    return bad


def pin_data(clauses):
    positive = {c[0] for c in clauses if len(c) == 1 and 0 < c[0] <= P}
    negative = {-c[0] for c in clauses if len(c) == 1 and c[0] < 0 and -c[0] <= P}
    known_edges = {(lit - 1) // 4 for lit in positive}
    return positive, negative, known_edges


def regenerated_class0_blocks(clauses):
    """Reconstruct the 15 guarded sequential counters and check every clause."""
    positive, negative, known = pin_data(clauses)
    guard = CLASS0_FIRST_AUX
    start = 135308
    records = []
    all_clauses = []
    for x in A:
        candidates = []
        needed = 14
        for y in A + B + C + D:  # class 1 is intentionally included here
            if y in A:
                continue
            lit = var(x, y, 0)
            if lit in positive:
                needed -= 1
            elif lit not in negative and (lit - 1) // 4 not in known:
                candidates.append(lit)
        enc = CardEnc.atleast(candidates, bound=needed, top_id=guard)
        guarded = [tuple([-guard] + c) for c in enc.clauses]
        actual = clauses[start : start + len(guarded)]
        assert guarded == actual, (x, guard, start)
        records.append({
            "vertex": x,
            "guard": guard,
            "first_clause": start,
            "candidate_count": len(candidates),
            "bound_after_constant_simplification": needed,
            "aux_last": enc.nv,
            "clause_count": len(guarded),
        })
        all_clauses.extend(guarded)
        start += len(guarded)
        guard = enc.nv + 1
    assert guard == SENDER_FIRST_GUARD
    assert start == SENDER_FIRST_CLAUSE
    assert len(all_clauses) == 9745
    return records


def audit_regeneration(clauses):
    records = {"class0_counters": regenerated_class0_blocks(clauses), "senders": []}
    # Every sender's 797 threshold clauses regenerate exactly.  The other
    # 1066 are support selectors, checked below as whole literal blocks.
    for v in range(17, 30):
        guard = sender_guard(v)
        candidates = [var(v, y, 1) for y in OUTSIDE_B]
        enc = CardEnc.atleast(candidates, bound=14, top_id=guard)
        assert enc.nv == guard + 406
        assert len(enc.clauses) == SENDER_THRESHOLD_CLAUSES
        start = SENDER_FIRST_CLAUSE + SENDER_BLOCK_CLAUSES * (v - 17)
        expected = [tuple([-guard] + c) for c in enc.clauses]
        assert expected == clauses[start : start + SENDER_THRESHOLD_CLAUSES]
        records["senders"].append({
            "vertex": v,
            "guard": guard,
            "threshold_clauses": 797,
            "support_clauses": 1066,
            "support_aux_first": guard + 407,
            "support_aux_last": guard + 477,
        })
    guards = [sender_guard(v) for v in range(17, 30)]
    global_enc = CardEnc.atleast(guards, bound=4, top_id=17811)
    assert global_enc.nv == ROW_TOP
    assert len(global_enc.clauses) == 67
    assert [tuple(c) for c in global_enc.clauses] == clauses[GLOBAL_FIRST_CLAUSE:]
    records["global_atleast4"] = {
        "guards": guards,
        "first_aux": 17812,
        "last_aux": 17847,
        "clauses": 67,
    }
    # Clause accounting covers every auxiliary clause and leaves an edge-only prefix.
    assert all(abs(l) <= P for c in clauses[:135308] for l in c)
    assert 135308 + 9745 + 13 * 1863 + 67 == len(clauses)
    return records


def sinz_at_most(xs, k, top):
    """Exact independent transcription of near_copy.py's sequential counter."""
    xs = list(xs)
    n = len(xs)
    if k >= n:
        return [], top
    s = [[top + i * k + j + 1 for j in range(k)] for i in range(n - 1)]
    top += (n - 1) * k
    clauses = [[-xs[0], s[0][0]]] + [[-s[0][j]] for j in range(1, k)]
    for i in range(1, n - 1):
        clauses += [[-xs[i], s[i][0]], [-s[i - 1][0], s[i][0]]]
        for j in range(1, k):
            clauses += [
                [-xs[i], -s[i - 1][j - 1], s[i][j]],
                [-s[i - 1][j], s[i][j]],
            ]
        clauses.append([-xs[i], -s[i - 1][k - 1]])
    clauses.append([-xs[n - 1], -s[n - 2][k - 1]])
    return clauses, top


def parent_units():
    out = [sender_guard(v) for v in range(17, 21)]
    z = set(PARENT_Z)
    for cls in (A, C, D):
        out += [var(17, y, 1) if y in z else -var(17, y, 1) for y in cls]
    assert len(out) == 47
    return out



def cube_for_x(x, support):
    chosen = set(support[0]) | set(support[1]) | set(support[2])
    out = []
    for cls in (A, C, D):
        out += [var(x, y, 1) if y in chosen else -var(x, y, 1) for y in cls]
    assert len(out) == 43
    return out


def formula_parts(x, support=None):
    assert x in (18, 19, 20)
    atmost, top = sinz_at_most([var(x, z, 1) for z in PARENT_Z], 13, ROW_TOP)
    assert top == 18029
    assert len(atmost) == 365
    extra = cube_for_x(x, support) if support is not None else []
    return parent_units(), atmost, extra, top


def formula_bytes(row_raw, x, support=None):
    """Hashable exact near_split-compatible serialisation, returned as bytes."""
    units, atmost, extra, top = formula_parts(x, support)
    row_lines = row_raw.decode("ascii").splitlines()
    body = "".join(line + "\n" for line in row_lines[1:])
    count = 169339 + len(units) + len(atmost) + len(extra)
    chunks = [f"p cnf {top} {count}\n", body]
    chunks += [f"{lit} 0\n" for lit in units]
    chunks += [" ".join(map(str, c)) + " 0\n" for c in atmost]
    chunks += [f"{lit} 0\n" for lit in extra]
    return "".join(chunks).encode("ascii")


def formula_manifest(row_raw):
    manifest = {"parent_case": {
        "index": PARENT_INDEX,
        "shape": "555",
        "A": PARENT_A,
        "C": PARENT_C,
        "D": PARENT_D,
        "Z_sorted": PARENT_Z,
        "guard_units": [sender_guard(v) for v in range(17, 21)],
        "root_counting": "at most 13 on Z; common pinned colour-1 root makes this at most 14 with root",
        "F_variable_last": 18029,
        "F_clause_count_without_cube": 169751,
        "F_clause_count_with_level2_cube": 169794,
    }, "formulas": {}}
    for family, support in (("parent", None), ("near_199.62", (NEAR_A, NEAR_C, NEAR_D)), ("far_0.0", (FAR_A, FAR_C, FAR_D))):
        for x in (18, 19, 20):
            data = formula_bytes(row_raw, x, support)
            # Keep one exact branch formula as an inspectable artefact; the other
            # eight are reproduced byte-for-byte by this script.
            name = f"1500_x{x}_{family}.cnf"
            if family == "parent":
                (HERE / name).write_bytes(data)
            manifest["formulas"][name] = {
                "bytes": len(data),
                "sha256": sha256_bytes(data),
                "written": family == "parent",
            }
    return manifest


def all_s3_permutations():
    out = []
    for images in itertools.permutations((18, 19, 20)):
        out.append({18: images[0], 19: images[1], 20: images[2]})
    return out


def sigma_name(sigma):
    if all(sigma[v] == v for v in (18, 19, 20)):
        return "id"
    unmoved = [v for v in (18, 19, 20) if sigma[v] == v]
    moved = [v for v in (18, 19, 20) if sigma[v] != v]
    if len(moved) == 2:
        return f"({moved[0]} {moved[1]})"
    return f"({18} {sigma[18]} {sigma[sigma[18]]})"


def audit_literal_components(clauses):
    reports = []
    edge_prefix = clauses[:135308]
    class0 = clauses[135308:SENDER_FIRST_CLAUSE]
    global_counter = clauses[GLOBAL_FIRST_CLAUSE:]
    for sigma in all_s3_permutations():
        if all(sigma[v] == v for v in (18, 19, 20)):
            continue
        entry = {"permutation": sigma_name(sigma), "images": {str(k): v for k, v in sigma.items()}}
        assert mapped_set(edge_prefix, sigma) == {canonical(c) for c in edge_prefix}
        for v in range(17, 30):
            block = [clauses[i] for i in sender_clause_range(v)]
            target_v = vertex_permutation(sigma, v)
            target_block = [clauses[i] for i in sender_clause_range(target_v)]
            assert mapped_set(block, sigma) == {canonical(c) for c in target_block}
        entry["edge_prefix_mismatches"] = 0
        entry["all_13_sender_block_mismatches"] = 0
        class0_bad = []
        class0_set = {canonical(c) for c in class0}
        for c in class0:
            image = canonical(blockwise_literal_map(l, sigma) for l in c)
            if image not in class0_set:
                class0_bad.append(image)
        global_bad = []
        global_set = {canonical(c) for c in global_counter}
        for c in global_counter:
            image = canonical(blockwise_literal_map(l, sigma) for l in c)
            if image not in global_set:
                global_bad.append(image)
        entry["class0_counter_mismatches_with_fixed_aux"] = len(class0_bad)
        entry["global_counter_mismatches_with_fixed_aux"] = len(global_bad)
        entry["naive_full_row_mismatches"] = len(mismatches(clauses, sigma))
        assert entry["naive_full_row_mismatches"] == len(class0_bad) + len(global_bad)
        reports.append(entry)
    return reports



def encoding_projection(clauses, input_values):
    aux = sorted({abs(l) for c in clauses for l in c} - set(input_values))
    valuation = dict(input_values)
    for bits in itertools.product((False, True), repeat=len(aux)):
        valuation.update(zip(aux, bits))
        if all(any(valuation[abs(l)] == (l > 0) for l in c) for c in clauses):
            return True
    return False


def audit_small_counter_semantics():
    tests = 0
    # Standard sequential at-least counters: projection is exactly the stated
    # bound, regardless of the input ordering.  Exhaust every small input and
    # every small auxiliary assignment.  The arbitrary-size result is the
    # standard prefix-count induction stated in REPORT.md.
    for n in range(1, 7):
        xs = list(range(1, n + 1))
        for k in range(1, n + 1):
            enc = CardEnc.atleast(xs, bound=k, top_id=n)
            for bits in itertools.product((False, True), repeat=n):
                values = dict(zip(xs, bits))
                got = encoding_projection(enc.clauses, values)
                assert got == (sum(bits) >= k), (n, k, bits)
                tests += 1
    # The appended near guard is likewise checked on both sides for all small
    # input assignments (it maps literally in the actual symmetry proof).
    for n in range(1, 6):
        xs = list(range(1, n + 1))
        for k in range(1, n + 1):
            enc, _ = sinz_at_most(xs, k, n)
            for bits in itertools.product((False, True), repeat=n):
                values = dict(zip(xs, bits))
                got = encoding_projection(enc, values)
                assert got == (sum(bits) <= k), (n, k, bits)
                tests += 1
    return {"input_assignment_tests": tests, "atleast_n_max": 6, "sinz_atmost_n_max": 5}


def audit_branch_clause_maps(clauses):
    """Every non-order-dependent F_x clause maps exactly, counters included.

    The two residual row regions were counted by audit_literal_components.
    Here we check the 47 parent units, all 365 appended Sinz clauses, and all
    43 near/far cube units separately; no whole-formula reparsing is needed.
    """
    units18, atmost18, _, _ = formula_parts(18)
    parent_set = {canonical([u]) for u in units18}
    out = []
    for sigma in all_s3_permutations():
        if all(sigma[v] == v for v in (18, 19, 20)):
            continue
        target_x = vertex_permutation(sigma, 18)
        _, atmost_target, _, _ = formula_parts(target_x)
        # Identical sorted-Z positions and identical fresh aux IDs make this an
        # ordered list equality, stronger than mere clause-set equality.
        mapped_atmost = [tuple(blockwise_literal_map(l, sigma) for l in c) for c in atmost18]
        assert mapped_atmost == [tuple(c) for c in atmost_target]
        mapped_parent = {canonical(blockwise_literal_map(l, sigma) for l in [u]) for u in units18}
        assert mapped_parent == parent_set
        entry = {
            "permutation": sigma_name(sigma),
            "parent_unit_mismatches": 0,
            "atmost_counter_mismatches": 0,
        }
        for family, support in (("near", (NEAR_A, NEAR_C, NEAR_D)), ("far", (FAR_A, FAR_C, FAR_D))):
            source_cube = {canonical([u]) for u in cube_for_x(18, support)}
            target_cube = {canonical([u]) for u in cube_for_x(target_x, support)}
            mapped_cube = {canonical(blockwise_literal_map(l, sigma) for l in [u]) for u in cube_for_x(18, support)}
            assert mapped_cube == target_cube
            entry[family + "_cube_mismatches"] = 0
            entry[family + "_other_naive_residual"] = 0
        out.append(entry)
    return out


def main():
    row_raw, clauses = read_row()
    positive, _, _ = pin_data(clauses)
    free5 = [s for s in itertools.combinations(A, 5)
             if not any(var(x, y, 1) in positive for x, y in itertools.combinations(s, 2))]
    assert len(free5) == 11 and PARENT_A in free5
    # The 555 sector has 11*32*32 cases.  Case 1500 is in its second A block;
    # within that block the flattened C,D indices are independently computed.
    index_a = free5.index(PARENT_A)
    spec_c, twin_c = C[:5], C[5:]
    spec_d, twin_d = D[:5], D[5:]
    def canon(spec, twins, k):
        return [tuple(s) + tuple(twins[:k-j]) for j in range(min(k, 5)+1)
                for s in itertools.combinations(spec, j)]
    cc, dd = canon(spec_c, twin_c, 5), canon(spec_d, twin_d, 5)
    reconstructed_index = ((index_a * len(cc) + cc.index(PARENT_C)) * len(dd) + dd.index(PARENT_D))
    assert reconstructed_index == PARENT_INDEX
    receipt = {
        "row": {"path": str(ROW.relative_to(ROOT)), "sha256": EXPECTED_ROW_SHA256, "clauses": len(clauses), "top": ROW_TOP},
        "parent_1500_reconstructed_index": reconstructed_index,
        "regeneration": audit_regeneration(clauses),
        "literal_component_audit": audit_literal_components(clauses),
        "small_counter_semantics": audit_small_counter_semantics(),
        "branch_clause_maps": audit_branch_clause_maps(clauses),
        "formula_manifest": formula_manifest(row_raw),
        "conclusion": "Existentially model-equivalent under every permutation of 18,19,20 after recomputing class-0 and global-AtLeast4 auxiliary networks; all other clauses map literally. Not a claim of one fixed literal automorphism of every auxiliary variable.",
        "parent_closure_status": "No near/far UNSAT is proved here. Conditional on a complete verified F18 cover, this symmetry transfers UNSAT to F19/F20; the remaining parent-case/Theorem-C and prior coverage chain is separate.",
    }
    (HERE / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({
        "row_sha256": EXPECTED_ROW_SHA256,
        "parent_1500": reconstructed_index,
        "small_counter_tests": receipt["small_counter_semantics"],
        "literal_component_audit": receipt["literal_component_audit"],
        "formula_hashes": receipt["formula_manifest"]["formulas"],
        "receipt": str(HERE / "receipt.json"),
    }, indent=2))


if __name__ == "__main__":
    main()
