#!/usr/bin/env python3
"""Check fresh artifacts against original hashes and completed proof receipts.

No theorem follows from the bookkeeping alone. The mathematical checks live in
verify.sh and the separately invoked member scripts. A proof is accepted only
from a logged full checker result; UNKNOWN or a partial file is never accepted.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path

ROW_SHA = "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
RECORD_SHA = "b11e0ebfd9a402aa7e37e735a7e41ab20310d27f00fa96cbabe3d9c5e0bb9e31"
NEAR_SHA = "648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e"
FAR_SHA = "b6db08dcaee42e44a05b579e9ea2907f5a9170ba8684f71e302605f6bb142a7e"
PROOF_GZ_SHA = "544bf4081bffd7808e158a3a13e1b48e98dfc3fdab75e0342fa5b1e9cd8785f6"
RAW_SHA = "c401e3735333266bac7b24e140c4e99b9b660354f8a19e73752f4c59bd66277a"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verified_log(path: Path, expected_seconds: float | None = None) -> str:
    raw = path.read_bytes()
    text = raw.decode("utf-8").replace("\r", "\n")
    assert len(re.findall(r"^s VERIFIED\s*$", text, re.M)) == 1, path
    assert "s NOT VERIFIED" not in text and "s UNKNOWN" not in text, path
    assert re.search(r"^c finished parsing, read 3653949791 bytes from proof file\s*$", text, re.M), path
    assert re.search(r"^c 15544 of 169794 clauses in core\s*$", text, re.M), path
    assert re.search(r"^c 3910284 of 34941195 lemmas in core using 242717151 resolution steps\s*$", text, re.M), path
    assert re.search(r"^c 0 RAT lemmas in core;", text, re.M), path
    assert not re.search(r"^c (?:ERROR|verifier error|MEMOUT)", text, re.M), path
    if expected_seconds is not None:
        assert f"verification time: {expected_seconds:.3f} seconds" in text, path
    return text


def parse_axiom_log(path: Path, expected: dict[str, set[str]]) -> None:
    lines = [line for line in path.read_text().splitlines() if line.strip()]
    assert len(lines) == len(expected), (path, lines)
    permitted = {"propext", "Classical.choice", "Quot.sound"}
    for line in lines:
        match = re.fullmatch(r"'([^']+)' depends on axioms: \[([^]]*)\]", line)
        assert match, (path, line)
        name = match.group(1)
        axioms = {x.strip() for x in match.group(2).split(",")}
        assert axioms == expected[name], (path, name, axioms)
        assert axioms <= permitted and "sorryAx" not in axioms, path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pkg", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--row", type=Path, required=True)
    parser.add_argument("--records", type=Path, required=True)
    parser.add_argument("--replay-log", type=Path)
    args = parser.parse_args()
    pkg, work = args.pkg.resolve(), args.work.resolve()
    assert sha(args.row) == ROW_SHA
    assert sha(args.records) == RECORD_SHA

    provenance = json.loads((pkg / "source-provenance.json").read_text())
    original_hashes = {(pkg / r["exported"]).relative_to(pkg).as_posix(): r["original_sha256"]
                       for r in provenance["original_files"]}
    assert original_hashes["code/m2/near_1500_x18_199_62.cnf"] == NEAR_SHA
    assert original_hashes["code/m3/far-0.0.cnf"] == FAR_SHA
    for rel in (
        "m1/evidence/1500_x18_case199.62.cnf",
        "m1/evidence/1500_x18_case0.0.cnf",
        "m2/near_1500_x18_199_62.cnf",
        "m3/far-0.0.cnf",
        "m5/1500_x18_parent.cnf",
        "m5/1500_x19_parent.cnf",
        "m5/1500_x20_parent.cnf",
        "m6/near199_62_fixed00_U.cnf",
        "m6/near199_62_o12_U.cnf",
    ):
        source_rel = "code/" + rel
        expected = original_hashes[source_rel]
        actual = sha(work / "members" / rel)
        assert actual == expected, (rel, expected, actual)
        if source_rel in {p["file"] for p in provenance["path_only_exports"]}:
            raise AssertionError("only semantic scripts may have path edits")

    # Recheck every non-CNF original file hash; only documented path adapters
    # are allowed to differ from the source swarm copy.
    for r in provenance["original_files"]:
        rel = r["exported"]
        if rel.endswith(".cnf"):
            continue
        if any(rel == "code/" + p["file"] for p in provenance["path_only_exports"]):
            assert sha(pkg / rel) != r["original_sha256"], "path adaptation was not applied: " + rel
        else:
            assert sha(pkg / rel) == r["original_sha256"], rel
    expected_adapters = {p["file"] for p in provenance["path_only_exports"]}
    assert expected_adapters == {
        "m1/audit_encoding.py", "m3/build_far.py", "m4/semantic_checks.py",
        "m4/guard_semantics.py", "m5/symmetry_audit.py", "m6/forced_core.py",
        "m7/verify_branch_identities.py",
        "palette-m1/palette_audit.py", "palette-m2/guard_gadget_audit.py",
        "palette-m3/semantic_obstruction.py", "palette-m4/obstruction_gate.py",
    }
    for p in provenance["path_only_exports"]:
        expected_changes = 3 if p["file"] == "palette-m3/semantic_obstruction.py" else 2
        assert len(p["changes"]) == expected_changes, p

    # The two completed original proof checks are separate from the default
    # package verification. Their identities must not be omitted.
    for name, seconds in (("far-0.0.drat-trim.log", 441.322),
                          ("far-0.0.drat-trim-local.log", 433.927)):
        text = verified_log(pkg / "code/m3" / name, seconds)
        assert "WARNING" not in text
    raw = json.loads((pkg / "code/m3/far-0.0.raw-proof.json").read_text())
    assert raw["compressed_sha256"] == PROOF_GZ_SHA
    assert raw["raw_proof_bytes"] == 3653949791 and raw["raw_proof_sha256"] == RAW_SHA
    outcome = json.loads((pkg / "code/m3/far-0.0.run-finished.json").read_text())
    assert outcome["formula_sha256"] == FAR_SHA
    assert outcome["exit_code"] == 20 and outcome["result"] == "UNSAT"
    assert outcome["compressed_proof_bytes"] == 2368126596
    for name in ("far-0.0.replay.receipt", "far-0.0.replay-local.receipt"):
        receipt = (pkg / "code/m3" / name).read_text()
        assert "gzip_exit=0" in receipt and "checker_exit=0" in receipt
        assert " -U -i " in receipt and " -W" not in receipt and " -w" not in receipt

    # Forced near record: no proof was found, not SAT or UNSAT.
    near = json.loads((pkg / "code/m2/near_1500_x18_199_62.result.json").read_text())
    assert near["verdict"] == "BOUNDED_UNKNOWN_SOLVER_TIME_LIMIT"
    assert near["formula_sha256"] == NEAR_SHA
    assert near["proof_is_evidence"] is False
    assert near["non_evidence_deleted_partial_proof"]["deleted"] is True
    assert not list((work / "members/m2").glob("*.drat-trim.log"))
    # Smoke proofs may be present; no claimed near proof is retained.
    assert not list((pkg / "code/m2").glob("near*proof*"))

    parse_axiom_log(work / "members/m6/forced_core_lean.rebuilt.log", {
        "K58.ForcedCore.fifteen_of_union_twenty": {"propext", "Classical.choice", "Quot.sound"},
        "K58.ForcedCore.pinnedArm_of_union_twenty": {"propext", "Classical.choice", "Quot.sound"},
        "K58.ForcedCore.critical_disjunction_of_equal_colours": {"propext", "Classical.choice", "Quot.sound"},
        "K58.ForcedCore.pinnedArm_disjunction_of_equal_colours": {"propext", "Classical.choice", "Quot.sound"},
    })
    parse_axiom_log(work / "members/m8/slack_arithmetic.rebuilt.log", {
        "K58Update7M8.distinct_sender_profiles": {"propext", "Classical.choice", "Quot.sound"},
        "K58Update7M8.same_sender_has_critical_class": {"propext", "Quot.sound"},
        "K58Update7M8.critical16_internal_degrees": {"propext", "Classical.choice", "Quot.sound"},
        "K58Update7M8.critical15_internal_degrees": {"propext", "Classical.choice", "Quot.sound"},
    })

    parse_axiom_log(work / "palette-m2/PaletteAudit.rebuilt.log", {
        "K58.ColourGuardGadgetAudit.palette_15_rechecked": {"propext", "Classical.choice", "Quot.sound"},
        "K58.palette_15": {"propext", "Classical.choice", "Quot.sound"},
        "R4333.k15PaletteVertexMap_bijective": {"propext", "Classical.choice", "Quot.sound"},
        "R4333.k15PaletteVertexMap_preserves": {"propext", "Classical.choice", "Quot.sound"},
        "R4333.k15Template_fullPaletteSymmetry": {"propext", "Classical.choice", "Quot.sound"},
    })
    parse_axiom_log(work / "palette-m3/PaletteObstruction.rebuilt.log", {
        "PaletteObstruction.moved_colour_breaks_pin": {"Quot.sound"},
        "PaletteObstruction.swap02_colour": {"propext", "Classical.choice", "Quot.sound"},
        "PaletteObstruction.swap02_breaks_root_pin": {"propext", "Classical.choice", "Quot.sound"},
    })
    palette = json.loads((pkg / "code/palette-m1/palette_receipt.json").read_text())
    assert [r["whole_near_base_residual_against_whole_near_base"] for r in palette["permutations"]] == [158, 5289, 5368, 5368, 5289]
    assert palette["residual_ledger"]["rows"] == 21472
    gadget = json.loads((pkg / "code/palette-m2/audit_results.json").read_text())
    assert gadget["orbits_and_transfers"]["successful_full_artifact_transfers"] == 24
    assert gadget["validated_S3_reduced_near_cover"] is None
    assert gadget["solver_calls"] == 0
    if args.replay_log:
        text = verified_log(args.replay_log)
        assert "WARNING" not in text
    print(json.dumps({
        "status": "PASS_EXACT_ARTIFACT_AND_RECEIPT_IDENTITIES",
        "near_199_62_sha256": NEAR_SHA,
        "far_0_0_sha256": FAR_SHA,
        "original_far_replays_reviewed": [441.322, 433.927],
        "optional_fresh_far_replay": bool(args.replay_log),
        "lean_axiom_reports_checked": 16,
        "palette_quotient": "conditional gadget transfer established; whole-near reduction rejected on root pins",
        "scope": "one far cube certified by prior full replays; no near/parent/cover/Ramsey closure",
    }, indent=2))


if __name__ == "__main__":
    main()
