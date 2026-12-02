#!/usr/bin/env python3
"""Recheck the retained near UNKNOWN receipt without rerunning any solver."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
EXPECTED_CNF = "648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e"
RESULT = HERE / "near_1500_x18_199_62.result.json"
LOG = HERE / "near_1500_x18_199_62.kissat.log"
CNF = HERE / "near_1500_x18_199_62.cnf"


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def one(pattern, text):
    hits = re.findall(pattern, text, re.MULTILINE)
    assert len(hits) == 1, (pattern, hits)
    return hits[0]


def main():
    r = json.loads(RESULT.read_text())
    log = LOG.read_text(errors="strict")
    assert sha(CNF) == EXPECTED_CNF == r["formula_sha256"]
    assert r["verdict"] == "BOUNDED_UNKNOWN_SOLVER_TIME_LIMIT"
    assert r["solver_returncode"] == 0
    assert r["solver_budget_seconds"] == 3300
    assert 3300 <= r["solver_elapsed_seconds"] < 3301
    assert r["guard"] is None and r["proof_is_evidence"] is False
    result_lines = [l for l in log.splitlines() if l.startswith("s ")]
    assert result_lines == ["s UNKNOWN"], result_lines
    stats = {
        "process_seconds": float(one(r"^c process-time:.*?([0-9.]+) seconds\s*$", log)),
        "maximum_rss_bytes": int(one(r"^c maximum-resident-set-size:\s+(\d+) bytes", log)),
        "conflicts": int(one(r"^c conflicts:\s+(\d+)", log)),
        "decisions": int(one(r"^c decisions:\s+(\d+)", log)),
        "restarts": int(one(r"^c restarts:\s+(\d+)", log)),
        "solver_result_lines": result_lines,
    }
    assert stats["process_seconds"] == 3212.83
    p = r["non_evidence_deleted_partial_proof"]
    assert p["label"] == "PARTIAL_PROOF_NON_EVIDENCE" and p["deleted"] is True
    assert p["gzip_validated_to_eof"] is True
    assert p["bytes"] == 4715623280 and p["raw_bytes"] == 7592024929
    assert re.fullmatch(r"[0-9a-f]{64}", p["sha256"])
    assert re.fullmatch(r"[0-9a-f]{64}", p["raw_sha256"])
    for name in ("near_1500_x18_199_62.partial.drat.gz",
                 "near_1500_x18_199_62.drat.gz",
                 "near_1500_x18_199_62.drat-trim.log"):
        assert not (HERE / name).exists(), name
    assert not r.get("checker_has_verified_marker", False)

    full_launcher = (HERE / "launch_near.sh").read_text()
    actual_launcher = (HERE / "launch_near_foreground.sh").read_text()
    assert "--budget 36000" in full_launcher
    assert "--budget 3300" in actual_launcher
    assert "--budget 36000" not in actual_launcher

    positive = json.loads((HERE / "smoke/php4b.result.json").read_text())
    negative_log = (HERE / "smoke/negative-proof-check.log").read_text()
    sat = json.loads((HERE / "smoke/sat-run.result.json").read_text())
    assert positive["verdict"] == "CERTIFIED_UNSAT" and positive["proof_is_evidence"]
    assert positive["checker_has_warning"] is False
    assert "WARNING: RAT check on proof pivot failed" in negative_log
    assert not re.search(r"^s VERIFIED", negative_log, re.MULTILINE)
    assert sat["model_audit"]["all_clauses_satisfied"] is True

    # Projections describe only observed bytes per wall second. They are not
    # lower/upper bounds on any hypothetical complete proof.
    elapsed = r["solver_elapsed_seconds"]
    gib = 1 << 30
    projection = {
        "note": "LINEAR EXTRAPOLATION ONLY; not a proof-size bound or solver verdict",
        "observed_compressed_gib": p["bytes"] / gib,
        "observed_raw_gib": p["raw_bytes"] / gib,
        "observed_compressed_bytes_per_wall_second": p["bytes"] / elapsed,
        "projected_compressed_gib_at_36000_seconds": p["bytes"] / elapsed * 36000 / gib,
        "projected_raw_gib_at_36000_seconds": p["raw_bytes"] / elapsed * 36000 / gib,
        "free_gib_above_20gib_floor_at_actual_start": (r["disk_free_bytes_at_start"] - 20*gib) / gib,
    }
    out = {
        "audit": "PASS_EXACT_BOUNDED_UNKNOWN_RECEIPT",
        "formula_sha256": EXPECTED_CNF,
        "verdict": r["verdict"],
        "no_complete_proof_or_check_exists": True,
        "partial_proof_deleted_non_evidence": {"bytes": p["bytes"], "sha256": p["sha256"],
            "raw_bytes": p["raw_bytes"], "raw_sha256": p["raw_sha256"]},
        "wall_seconds": elapsed,
        **stats,
        "controls": {"nontrivial_unsat_proof_replay": "PASS",
                     "wrong_formula_negative_control": "REJECTED",
                     "sat_model_clause_check": "PASS"},
        "growth_projection": projection,
        "scope": "Evidence only about this engine/configuration/budget on the exact 199.62 cube; no mathematical nonexistence or branch closure follows"
    }
    (HERE / "near_audit.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
