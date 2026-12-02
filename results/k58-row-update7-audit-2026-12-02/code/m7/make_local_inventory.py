#!/usr/bin/env python3
"""Record the actually retained local proof objects for the six requested parents."""
from pathlib import Path
import hashlib
import json

REPO = Path(__file__).resolve().parents[3]
SUMMARY = REPO / "results/k58-case1166-row-closure-2026-12-01/summary.json"
PKG = REPO / "results/k58-case1166-row-closure-2026-12-01"
s = json.loads(SUMMARY.read_text())
records = {
    18: (
        ".ultramath/smx40e671/m1/formulas/row1166-x18.cnf",
        ".ultramath/smx40e671/m1/drat/row1166-x18.drat.gz",
        ".ultramath/smx40e671/m1/drat/row1166-x18.drat",
        None,
    ),
    19: (
        ".ultramath/smx40e671/m2/work/x19.cnf",
        ".ultramath/smx40e671/m2/work/proof.drat.gz",
        ".ultramath/smx40e671/m2/work/proof.drat",
        ".ultramath/smx40e671/m2/work/drat-trim-forward-RUP.log",
    ),
    20: (
        ".ultramath/smx40e671/m3/row_x20_guard.cnf",
        ".ultramath/smx40e671/m3/proof_x20.drat.gz",
        None,
        ".ultramath/smx40e671/m3/drat_trim_x20_forward.log",
    ),
}

def log_record(rel):
    p = REPO / rel
    text = p.read_text()
    return {
        "path": rel,
        "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
        "verified": "s VERIFIED" in text,
        "zero_rat_core": "0 RAT lemmas in core" in text,
        "warning_lines": text.count("WARNING"),
    }

guards = {}
for x, (cnf, gz, raw, forward) in records.items():
    info = s["theoremC_guard_corroboration"][f"x{x}"]
    backward = log_record(f"results/k58-case1166-row-closure-2026-12-01/x{x}-drat.log")
    entry = {
        "formula": {
            "path": cnf,
            "exists": (REPO / cnf).is_file(),
            "bytes": (REPO / cnf).stat().st_size,
            "sha256": info["cnf_sha256"],
            "encoding": "row.cnf + 47 case pins + sixteen direct 15-literal at-most-14 clauses; no auxiliary variables",
        },
        "proof_gzip": {
            "path": gz,
            "exists": (REPO / gz).is_file(),
            "bytes": (REPO / gz).stat().st_size,
            "sha256": info["proof_gzip_sha256"],
            "decompressed_bytes": info["proof_bytes"],
            "decompressed_sha256": info["proof_sha256"],
        },
        "plain_proof_also_retained": raw,
        "backward_checker_log": backward,
        "forward_rup_only_checker_log": log_record(forward) if forward else None,
        "provenance": "new local replacement artifact from smx40e671, not the unshipped UPDATE_6 remote near_row proof",
    }
    guards[str(x)] = entry

out = {
    "scope": "UPDATE_6 parents 1166,10786,18692,18927,63671,111686 and x=18,19,20",
    "historical_producer_location_reported": "user remote near_row/proofs/{parent}_x{x}.cnf and .drat",
    "historical_producer_artifacts_located_locally": False,
    "fresh_m7_drat_replay": False,
    "fresh_m7_replay_reason": "1166 was already independently replayed and must not be duplicated; no eligible guard proof was located for the other five parents",
    "parents": {
        "1166": {
            "status": "three later local guard proofs retained and metadata/hash-verified; separate direct bare-parent certificate also retained",
            "in_reconstructed_65796_union": True,
            "guard_formulas": guards,
            "explicit_second_independent_replay_f19": log_record("results/k58-lemma-d-instances-2026-12-01/independent-replay-1166-19.log"),
            "metadata_verifier_log": "1166-metadata-verify.log (in m7 directory)",
        },
        **{str(p): {
            "status": "no parent-x guard CNF, raw or compressed DRAT, or checker replay located in the searched workspace/archives",
            "in_reconstructed_65796_union": False,
            "guard_formulas": None,
        } for p in (10786, 18692, 18927, 63671, 111686)},
    },
    "absence_scope": "point-in-time filename/content-ledgers search plus 301 ZIP central directories; this is not a claim about the user's remote filesystem",
}
Path("local-proof-inventory.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps({
    "parents": {p: v["status"] for p, v in out["parents"].items()},
    "1166": {x: {
        "cnf_exists": g["formula"]["exists"],
        "proof_gzip_exists": g["proof_gzip"]["exists"],
        "backward": g["backward_checker_log"],
        "forward": g["forward_rup_only_checker_log"],
    } for x, g in guards.items()},
}, indent=2))
