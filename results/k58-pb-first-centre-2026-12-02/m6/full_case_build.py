"""Build/hash an exact NEW six-witness attached case; never invoke a solver."""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import candidate12_acceptance as ca

ATTACH_SHA = {
    "pb58c.py": "bf0b5afc47bbeac0e4eda416a987c1ca833c0113ad6e413b19331c2e71c1c56c",
    "pb58w.py": "410777edd1a82a380b50d597a694be3ff608fb10b99dbaae3e49d68a67b38c58",
    "pb58w_run.py": "7530d09ec588bb65d3b8fd9aac5d49a77528a4011e3740c2666c14350781db67",
}
COMPONENT_SHA = "313a058e2fcbae33a922e0111cd6a099d8baf69de996931ec6c5a262a5a99882"


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def formula_sha(f, stop=None, top=None):
    clauses = f.cl if stop is None else f.cl[:stop]
    top = f.top if top is None else top
    h = hashlib.sha256()
    h.update(f"p cnf {top} {len(clauses)}\n".encode("ascii"))
    for clause in clauses:
        h.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
    return h.hexdigest()


def write_cnf(f, path):
    with path.open("wb") as out:
        out.write(f"p cnf {f.top} {len(f.cl)}\n".encode("ascii"))
        for clause in f.cl:
            out.write((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
    assert sha_file(path) == formula_sha(f)


def build(attachments, component, rootkind, case, cnf=None, active_y=False):
    for name, expected in ATTACH_SHA.items():
        assert sha_file(attachments / name) == expected, name
    assert sha_file(component) == COMPONENT_SHA
    sys.path.insert(0, str(attachments.resolve()))
    import pb58c
    pb58w = ca.load("m6_fullcase_pb58w", attachments / "pb58w.py")
    # pb58c uses the same source; identity is checked before construction.
    assert tuple(tuple(row) for row in pb58w.T15["U"]) == tuple(
        tuple(row) for row in pb58c.T15["U"])
    cs = ca.load("m6_fullcase_frozen_bank", component)
    base = pb58c.build(rootkind, case, 0)
    base_ncl, base_top = len(base.cl), base.top
    base_sha = formula_sha(base)
    assert base_ncl == 445646, base_ncl
    cells = [list(range(1, 16)), list(range(16, 30)),
             list(range(30, 44)), list(range(44, 58))]
    witness_receipts = []
    per_witness_clauses = 234763 if active_y else 232411
    for a in range(2, 8):
        before_ncl, before_top = len(base.cl), base.top
        ca.add_candidate12(base, a, cells, cs, active_y=active_y)
        witness_receipts.append({
            "centre": a, "added_vars": base.top - before_top,
            "added_clauses": len(base.cl) - before_ncl,
        })
        assert base.top - before_top == 2364
        assert len(base.cl) - before_ncl == per_witness_clauses
    assert formula_sha(base, base_ncl, base_top) == base_sha
    assert len(base.cl) == base_ncl + 6 * per_witness_clauses
    assert base.top == base_top + 6 * 2364
    result = {
        "schema": "m6-candidate12-full-case-v1",
        "status": "BUILT_AND_SEMANTICALLY_ACCEPTED_NOT_SOLVED",
        "witness_mode": "inactive-y-bridges" if active_y else "all-clauses-selector-guarded",
        "rootkind": rootkind, "centre_case_zero_based": list(case),
        "physical_centres_with_witnesses": [2, 3, 4, 5, 6, 7],
        "sources_sha256": ATTACH_SHA,
        "frozen_component_sha256": COMPONENT_SHA,
        "base_prefix": {"vars": base_top, "clauses": base_ncl, "sha256": base_sha},
        "witness_additions": witness_receipts,
        "final_vars": base.top, "final_clauses": len(base.cl),
        "final_cnf_sha256": formula_sha(base),
        "original_attached_clause_count_for_arithmetic_comparison": 3981416,
        "semantics_receipt": ("receipts/candidate12-active-acceptance.json" if active_y
                              else "receipts/candidate12-acceptance.json"),
        "solver_called": False,
        "physical_base_or_pins_changed": False,
    }
    if cnf is not None:
        write_cnf(base, cnf)
        result["cnf_file"] = str(cnf)
        result["cnf_file_sha256_verified"] = True
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--attachments", type=Path,
                    default=Path("../../../attachments/see-what-you-can-qcx4"))
    ap.add_argument("--component", type=Path, default=Path("fixed_bank_component.py"))
    ap.add_argument("--rootkind", choices="UT", default="U")
    ap.add_argument("--case", default="U,0,0")
    ap.add_argument("--active-y", action="store_true")
    ap.add_argument("--cnf", type=Path)
    ap.add_argument("--output", type=Path,
                    default=Path("receipts/full-case-U-U0-root0.json"))
    args = ap.parse_args()
    parts = args.case.split(",")
    assert len(parts) == 3 and parts[0] in "UT"
    case = (parts[0], int(parts[1]), int(parts[2]))
    start_cpu, start_wall = time.process_time(), time.monotonic()
    receipt = build(args.attachments, args.component, args.rootkind, case, args.cnf,
                    active_y=args.active_y)
    receipt["process_cpu_seconds"] = round(time.process_time() - start_cpu, 6)
    receipt["wall_seconds"] = round(time.monotonic() - start_wall, 6)
    raw = json.dumps(receipt, indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(raw)
    print(raw, end="")


if __name__ == "__main__":
    main()
