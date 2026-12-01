#!/usr/bin/env python3
"""Build and certify the F_18/F_19 at-most-14 overlap formulas.

Only files below this member's directory are written. The row encoder is used
for the frozen 47-unit parent construction; all guard semantics and the literal
map are independently checked here.
"""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import subprocess
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
ENCODER = REPO / "results/k58-pin-node-closures-2026-11-30/code/k58m7.py"
CHECKER = REPO / ".ultramath/smx2ohdb1/m6/bin/drat-trim"
OUT = HERE / "out"
LOGS = HERE / "logs"

CASES = {
    1166: ("555", (1, 3, 6, 7, 12), (33, 35, 36, 37, 38),
           (46, 48, 49, 50, 51)),
    1825: ("555", (1, 3, 6, 7, 12), (32, 33, 34, 35, 36),
           (44, 49, 50, 51, 52)),
    1828: ("555", (1, 3, 6, 7, 12), (32, 33, 34, 35, 36),
           (47, 49, 50, 51, 52)),
}
PROOFS = {
    (1166, 18): REPO / ".ultramath/smx40e671/m1/drat/row1166-x18.drat.gz",
    (1166, 19): REPO / ".ultramath/smx40e671/m2/work/proof.drat.gz",
    (1825, 18): REPO / ".ultramath/smx44pohy/m2/row1825.drat.gz",
    (1825, 19): REPO / ".ultramath/smx44pohy/m2/row1825.drat.gz",
    (1828, 18): REPO / ".ultramath/smx44pohy/m3/case1828/parent1828.drat.gz",
    (1828, 19): REPO / ".ultramath/smx44pohy/m3/case1828/parent1828.drat.gz",
}
EXPECTED_PROOF = {
    (1166, 18): (689303321,
                 "15d7817be89740137806fc2065b787e0c47034a82a4a29c8f88abc7d43ddae05",
                 "98c2266d06c240782627dd1e851becea9c37be8b39264ebb541766ad5be180df"),
    (1166, 19): (689038621,
                 "eb03771604d7440814ad5907947203c326589d179f3c963ed6d9099354165c5d",
                 "fe6d94ee6c1b1822651e20224ac09e30f048f1fc9c25d5e57c79ce372badbd74"),
    (1825, 18): (675820669,
                 "9c06f5174adfa8153bc83d3376b000dc7c77ccd576b8c537e3c5bbbe469765f1",
                 "c590adc07896f382778a8d872035e26378c6a86c57c1308b82617b7a289da3c2"),
    (1825, 19): (675820669,
                 "9c06f5174adfa8153bc83d3376b000dc7c77ccd576b8c537e3c5bbbe469765f1",
                 "c590adc07896f382778a8d872035e26378c6a86c57c1308b82617b7a289da3c2"),
    (1828, 18): (733290129,
                 "fd51439b597b4b526f761b1f5bc4fb16762f0021c8b1d94676efcf6049d018cc",
                 "0ca1a80f18d3a91cbd58fc94f7756f6a95b8328cdf036247be5ef7584de53b9b"),
    (1828, 19): (733290129,
                 "fd51439b597b4b526f761b1f5bc4fb16762f0021c8b1d94676efcf6049d018cc",
                 "0ca1a80f18d3a91cbd58fc94f7756f6a95b8328cdf036247be5ef7584de53b9b"),
}
EDGES = list(itertools.combinations(range(58), 2))
EI = {e: i for i, e in enumerate(EDGES)}


def lit(u, v, colour=1):
    return 4 * EI[tuple(sorted((u, v)))] + colour + 1


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def load_encoder():
    spec = importlib.util.spec_from_file_location("frozen_case_encoder", ENCODER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parse_noncomment_cnf(path):
    lines = [line.strip() for line in path.read_text().splitlines()
             if line.strip() and not line.lstrip().startswith("c ")]
    header = lines[0]
    _, kind, nv, nc = header.split()
    assert kind == "cnf"
    clauses = [tuple(map(int, line.split()[:-1])) for line in lines[1:]]
    assert len(clauses) == int(nc)
    assert all(line.split()[-1] == "0" for line in lines[1:])
    return int(nv), clauses


def guard_clauses(x, zset):
    # One clause for each 15-subset Z\{z}: not all its 15 edges have colour 1.
    return [tuple(-lit(x, y) for y in zset if y != z) for z in zset]


def evaluate_guard(zset, selected):
    """Evaluate using the mathematical edge Booleans, independently of DIMACS."""
    return all(any(y not in selected for y in zset if y != z) for z in zset)


def exhaustive_guard_check(zset):
    zset = tuple(zset)
    assert len(zset) == 16 and len(set(zset)) == 16
    counts = {k: 0 for k in range(17)}
    valid = 0
    for mask in range(1 << 16):
        selected = {zset[i] for i in range(16) if mask >> i & 1}
        size = len(selected)
        actual = evaluate_guard(zset, selected)
        expected = size <= 14
        assert actual == expected, (mask, size, actual)
        counts[size] += 1
        valid += actual
    assert valid == sum(math.comb(16, k) for k in range(15)) == 65519
    assert counts == {k: math.comb(16, k) for k in range(17)}
    # Explicitly test the unique boundary violation for each 15-subset.
    for z in zset:
        selected = set(zset) - {z}
        assert not evaluate_guard(zset, selected)
        selected_lits = {lit(18, y) for y in selected}
        clauses = guard_clauses(18, zset)
        failures = [i for i, clause in enumerate(clauses)
                    if not any((-literal) not in selected_lits for literal in clause)]
        assert failures == [zset.index(z)], (z, failures)
    assert not evaluate_guard(zset, set(zset))
    return {"assignments": 65536, "satisfying_at_most_14": valid,
            "falsifying_overlap_at_least_15": 17,
            "counts_by_overlap_size": counts}


def build_all():
    OUT.mkdir(exist_ok=True)
    LOGS.mkdir(exist_ok=True)
    K = load_encoder()
    nv, row = K.parse_cnf(ROW)
    assert nv == 17847 and len(row) == 169339
    nv2, independent_row = parse_noncomment_cnf(ROW)
    assert nv2 == nv and independent_row == [tuple(c) for c in row]
    row_clause_set = {frozenset(c) for c in row}
    # Root triangle clauses make 17,18,19 pairwise non-colour-1 joined.
    for u, v in ((17, 18), (17, 19), (18, 19)):
        a, b, c = sorted((0, u, v))
        triangle = frozenset((-lit(a, b), -lit(a, c), -lit(b, c)))
        assert triangle in row_clause_set, (u, v, triangle)
    raw = ROW.read_text().splitlines()
    h = next(i for i, line in enumerate(raw) if line.startswith("p "))
    body = "\n".join(line.strip() for line in raw[h + 1:] if line.strip()) + "\n"
    records = []
    semantics = None
    cases = K.case_list(row)
    for case_id, expected in CASES.items():
        case = cases[case_id]
        assert case == expected, (case_id, case)
        zset = (0,) + tuple(case[1]) + tuple(case[2]) + tuple(case[3])
        assert len(zset) == 16 and len(set(zset)) == 16
        units = list(K.case_pins(case))
        assert len(units) == 47 and len(set(units)) == 47
        # Independently decode the 43 case indicators at vertex 17. The other
        # 14 colour-1 edges are fixed by the row/template, not by case_pins.
        unit_set = set(units)
        case_vertices = list(range(1, 16)) + list(range(30, 58))
        assert len(case_vertices) == 43
        for y in case_vertices:
            if y in zset:
                assert lit(17, y) in unit_set
            else:
                assert -lit(17, y) in unit_set
        base_text = f"p cnf {nv} {len(row) + 47}\n" + body + "".join(
            f"{u} 0\n" for u in units)
        base_path = OUT / f"case{case_id}-base.cnf"
        base_path.write_text(base_text)
        base_nv, base_clauses = parse_noncomment_cnf(base_path)
        assert base_nv == nv and len(base_clauses) == len(row) + 47
        assert base_clauses[:len(row)] == [tuple(c) for c in row]
        assert [c[0] for c in base_clauses[len(row):]] == units
        current_semantics = exhaustive_guard_check(zset)
        if semantics is None:
            semantics = current_semantics
        else:
            assert current_semantics == semantics
        for x in (18, 19):
            clauses = guard_clauses(x, zset)
            assert len(clauses) == 16 and all(len(c) == 15 for c in clauses)
            assert len({frozenset(c) for c in clauses}) == 16
            formula_text = f"p cnf {nv} {len(row) + 47 + 16}\n" + body + "".join(
                f"{u} 0\n" for u in units) + "".join(
                " ".join(map(str, c)) + " 0\n" for c in clauses)
            path = OUT / f"case{case_id}-x{x}-atmost14.cnf"
            path.write_text(formula_text)
            f_nv, f_clauses = parse_noncomment_cnf(path)
            assert f_nv == nv and len(f_clauses) == len(row) + 63
            assert f_clauses[:len(base_clauses)] == base_clauses
            assert f_clauses[len(base_clauses):] == clauses
            records.append({
                "case": case_id, "vertex": x, "case_tuple": case,
                "Z17": zset, "parent_units": 47, "guard_clauses": 16,
                "guard_literals_per_clause": 15,
                "cnf": str(path.relative_to(HERE)),
                "cnf_sha256": sha_file(path), "cnf_clauses": len(f_clauses),
                "base_cnf_sha256": sha_file(base_path),
                "proof_gzip": str(PROOFS[(case_id, x)].relative_to(REPO)),
                "proof_gzip_sha256": EXPECTED_PROOF[(case_id, x)][1],
                "proof_raw_sha256": EXPECTED_PROOF[(case_id, x)][2],
                "proof_source": ("existing at-most-14 guard proof" if case_id == 1166
                                 else "existing bare-parent proof replayed on extended formula")
            })
            print(f"BUILD PASS case={case_id} x={x} clauses={len(f_clauses)} sha={sha_file(path)}")
    manifest = {
        "status": "BUILD AND FINITE SEMANTICS PASS",
        "row_sha256": sha_file(ROW), "row_clauses": len(row),
        "triple_noncolour1_root_triangle_clauses_present": True,
        "guard_semantics": semantics,
        "formulas": records,
        "scope": "F_18 and F_19 only; no F_20, no new ledger exclusion, no bare-parent closure claim"
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"status": manifest["status"], "guard_semantics": semantics}, indent=2))


def replay(case_id, x):
    key = (case_id, x)
    assert key in PROOFS and x in (18, 19)
    cnf = OUT / f"case{case_id}-x{x}-atmost14.cnf"
    assert cnf.exists(), "run --build first"
    proof_gz = PROOFS[key]
    expected_bytes, expected_gz_sha, expected_raw_sha = EXPECTED_PROOF[key]
    assert sha_file(proof_gz) == expected_gz_sha
    work = HERE / "work"
    work.mkdir(exist_ok=True)
    proof = work / f"case{case_id}-x{x}.drat"
    raw_sha = hashlib.sha256()
    size = 0
    with gzip.open(proof_gz, "rb") as src, proof.open("wb") as dst:
        while block := src.read(1 << 20):
            dst.write(block)
            raw_sha.update(block)
            size += len(block)
    assert size == expected_bytes and raw_sha.hexdigest() == expected_raw_sha
    start = time.monotonic()
    run = subprocess.run([str(CHECKER), str(cnf), str(proof), "-t", "1800"],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    elapsed = time.monotonic() - start
    proof.unlink()
    verdict = ("s VERIFIED" in run.stdout and run.returncode == 0)
    header = (f"case={case_id} x={x}\ncnf={cnf}\nproof_gz={proof_gz}\n"
              f"proof_raw_bytes={size}\nproof_raw_sha256={raw_sha.hexdigest()}\n"
              f"cnf_sha256={sha_file(cnf)}\nchecker={CHECKER}\n"
              f"returncode={run.returncode}\nwall_seconds={elapsed:.3f}\n"
              f"fresh_extended_formula_verdict={'PASS' if verdict else 'FAIL'}\n")
    log = LOGS / f"case{case_id}-x{x}-drat.log"
    log.write_text(header + "\n--- drat-trim output ---\n" + run.stdout)
    print(header)
    print("\n".join(run.stdout.splitlines()[-18:]))
    if not verdict:
        raise SystemExit(f"DRAT replay failed; see {log}")
    print(f"REPLAY PASS case={case_id} x={x}; log={log.relative_to(HERE)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--replay", nargs=2, type=int, metavar=("CASE", "X"))
    args = parser.parse_args()
    if args.build:
        build_all()
    if args.replay:
        replay(*args.replay)
    if not args.build and not args.replay:
        parser.error("choose --build and/or --replay CASE X")


if __name__ == "__main__":
    main()
