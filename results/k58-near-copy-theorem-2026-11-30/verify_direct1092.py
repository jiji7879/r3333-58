#!/usr/bin/env python3
"""Focused fresh replay of the OLD direct row-level proof for case 1092.
Temporary CNF/proof files live below this audit directory and are removed after
success.  This is independent of, and no evidence for, the new Theorem-C route.
"""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SCRATCH = REPO / ".scratch" / "nearcopy-direct1092"
SCRATCH.mkdir(parents=True, exist_ok=True)
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
OLD = REPO / ".ultramath/smx2h1nhy/m6/data/rowcensus"
CHECKER = REPO / ".ultramath/smx2ohdb1/m6/bin/drat-trim"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    spec = importlib.util.spec_from_file_location(
        "k58_direct1092_encoder",
        REPO / "results/k58-pin-node-closures-2026-11-30/code/k58m7.py")
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    nv, clauses = K.parse_cnf(ROW)
    case = K.case_list(clauses)[1092]
    units = K.case_pins(case)
    record = next(json.loads(line) for line in (OLD / "records.jsonl").read_text().splitlines()
                  if json.loads(line)["index"] == 1092)
    lines = ["p cnf %d %d" % (nv, len(clauses) + len(units))]
    lines += [" ".join(map(str, clause)) + " 0" for clause in clauses]
    lines += ["%d 0" % unit for unit in units]
    cnf = SCRATCH / "row1092.cnf"
    cnf.write_text("\n".join(lines) + "\n")
    assert sha(cnf) == record["formula_sha256"], (sha(cnf), record["formula_sha256"])
    proof = SCRATCH / "row1092.drat"
    with gzip.open(OLD / "proofs/p01092.drat.gz", "rb") as src, proof.open("wb") as dst:
        for block in iter(lambda: src.read(1 << 20), b""):
            dst.write(block)
    assert sha(proof) == record["trimmed_sha256"]
    run = subprocess.run([str(CHECKER), str(cnf), str(proof), "-t", "600"],
                         text=True, capture_output=True, timeout=650)
    log = run.stdout + run.stderr
    (HERE / "direct1092-drat-check.log").write_text(log)
    ok = run.returncode == 0 and "s VERIFIED" in run.stdout
    summary = {
        "scope": "old direct row.cnf + case 1092's 47 units only",
        "case": 1092,
        "case_tuple": [case[0], *map(list, case[1:])],
        "cnf_sha256": sha(cnf),
        "proof_sha256": sha(proof),
        "proof_bytes": proof.stat().st_size,
        "checker_returncode": run.returncode,
        "fresh_drat_verified": ok,
        "theorem_c_or_capped_formula_used": False,
    }
    rendered = json.dumps(summary, indent=2) + "\n"
    (HERE / "direct1092-summary.json").write_text(rendered)
    print(rendered, end="")
    if ok:
        cnf.unlink()
        proof.unlink()
    assert ok


if __name__ == "__main__":
    main()
