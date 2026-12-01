#!/usr/bin/env python3
"""Check the retained six replay receipts and emit their compact summary."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
manifest = json.loads((HERE / "manifest.json").read_text())
assert manifest["status"] == "BUILD AND FINITE SEMANTICS PASS"
assert len(manifest["formulas"]) == 6
assert {(r["case"], r["vertex"]) for r in manifest["formulas"]} == {
    (case, x) for case in (1166, 1825, 1828) for x in (18, 19)
}
assert all(r["vertex"] != 20 for r in manifest["formulas"])
records = []
for expected in manifest["formulas"]:
    case, x = expected["case"], expected["vertex"]
    cnf = HERE / expected["cnf"]
    sha = hashlib.sha256(cnf.read_bytes()).hexdigest()
    assert sha == expected["cnf_sha256"]
    log_path = HERE / "logs" / f"case{case}-x{x}-drat.log"
    text = log_path.read_text()
    assert "fresh_extended_formula_verdict=PASS" in text
    assert "returncode=0" in text
    assert "s VERIFIED" in text
    assert "0 RAT lemmas in core" in text
    assert f"cnf_sha256={sha}" in text
    assert f"proof_raw_sha256={expected['proof_raw_sha256']}" in text
    core = re.search(r"c (\d+) of 169402 clauses in core", text)
    lemmas = re.search(r"c (\d+) of (\d+) lemmas in core using (\d+) resolution steps", text)
    verifier_time = re.search(r"c verification time: ([0-9.]+) seconds", text)
    wall = re.search(r"wall_seconds=([0-9.]+)", text)
    assert core and lemmas and verifier_time and wall
    record = dict(expected)
    record.update({
        "drat_verdict": "s VERIFIED",
        "rat_lemmas_in_core": 0,
        "core_clauses": int(core.group(1)),
        "core_lemmas": int(lemmas.group(1)),
        "parsed_lemmas": int(lemmas.group(2)),
        "resolution_steps": int(lemmas.group(3)),
        "verification_seconds": float(verifier_time.group(1)),
        "wall_seconds_including_decompression": float(wall.group(1)),
        "log": str(log_path.relative_to(HERE)),
    })
    records.append(record)
    print(f"PASS case={case} F_{x} cnf={sha[:12]} core={core.group(1)} "
          f"steps={lemmas.group(3)} verified={verifier_time.group(1)}s")
summary = {
    "status": "ALL SIX FRESH DRAT REPLAYS PASS",
    "finite_guard_semantics": manifest["guard_semantics"],
    "formula_count": 6,
    "F20_used": False,
    "theoremC_used_for_these_replays": False,
    "new_parent_exclusions": 0,
    "global_cover_certified": 101594,
    "global_cover_open": 11585,
    "second_sender_exclusions": 65790,
    "second_sender_effective_open": 28738,
    "second_sender_hard_parents_open": 8061,
    "scope_note": (
        "These are UNSAT certificates for parent+at-most-14-guard formulas. "
        "The direct bare-parent proofs for 1166/1825/1828 stand independently. "
        "For 1825/1828 the exact same bare-parent proofs were replayed on the "
        "extended formulas, so no D-based closure or count delta is claimed."
    ),
    "records": records,
}
(HERE / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print("ALL SIX RETAINED RECEIPTS PASS; F20 not built or used; new exclusions = 0")
