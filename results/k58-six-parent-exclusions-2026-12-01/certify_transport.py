#!/usr/bin/env python3
"""Construct and/or independently replay six normalized target DRAT certificates.

Default: extract each donor's core lemmas, strip ONLY deletion records, verify
addition-only RUP proofs against six freshly rebuilt exact target CNFs, then
retain the normalized proof archives. --replay-final-only ignores the donor
core-extraction step and independently replays the retained final certificates
against targets rebuilt again from the frozen row. No ledger is modified.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OLD = REPO / ".ultramath/smx2ohdb1/m6"
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
CHECKER = OLD / "bin/drat-trim"
TARGETS = HERE / "certified-targets"
PROOFS = HERE / "certified-proofs"
LOGS = HERE / "certification-logs"
for d in (TARGETS, PROOFS, LOGS):
    d.mkdir(exist_ok=True)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


K = module("frozen_case_encoder", REPO / "results/k58-pin-node-closures-2026-11-30/code/k58m7.py")


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def read_clauses(path):
    ans = []
    for line in path.read_text().splitlines():
        z = line.split()
        if len(z) >= 2 and z[-1] == "0" and z[0].lstrip("-").isdigit():
            ans.append(tuple(map(int, z[:-1])))
    return ans


def accepted_union():
    ans = set()
    folder = REPO / "results/k58-pin-node-closures-2026-11-30"
    for name in ("rup58754.json", "ac40425.json", "direct18.json",
                 "bare-core-222.json", "new-cases.json"):
        ans.update(json.loads((folder / name).read_text()))
    ans.update(json.loads((REPO / "results/k58-new-hard-parents-2026-11-30/new-cases.json").read_text()))
    ans.update((13319, 63495, 1634, 1166, 1825, 1828))
    assert len(ans) == 65790
    return ans


def decompress(src_gz, dst):
    with gzip.open(src_gz, "rb") as src, dst.open("wb") as out:
        while block := src.read(1 << 20):
            out.write(block)


def strict_verified(run):
    return (run.returncode == 0 and "s VERIFIED" in run.stdout.splitlines()
            and "0 RAT lemmas in core" in run.stdout
            and "WARNING" not in run.stdout.upper() and "WARNING" not in run.stderr.upper()
            and "ERROR" not in run.stdout.upper() and "ERROR" not in run.stderr.upper())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replay-final-only", action="store_true")
    args = parser.parse_args()
    nv, row = K.parse_cnf(ROW)
    assert (nv, len(row)) == (17847, 169339)
    assert sha(ROW) == "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
    cases = K.case_list(row)
    assert len(cases) == 125248
    raw_lines = ROW.read_text().splitlines()
    h = next(i for i, l in enumerate(raw_lines) if l.startswith("p "))
    body = "\n".join(l.strip() for l in raw_lines[h+1:] if l.strip()) + "\n"
    assert body.count("\n") == len(row)
    accepted = accepted_union()
    pairs = {1044: 14356, 1047: 14359, 1189: 14501, 1198: 14510, 1281: 14593, 1285: 14597}

    def build(case_id):
        units = list(K.case_pins(cases[case_id]))
        assert len(units) == 47
        text = f"p cnf {nv} {len(row)+47}\n" + body + "".join(f"{u} 0\n" for u in units)
        path = TARGETS / f"case{case_id}.cnf"
        path.write_text(text)
        pnv, parsed = K.parse_cnf(path)
        assert pnv == nv and len(parsed) == len(row) + 47
        assert parsed[:len(row)] == row and [c[0] for c in parsed[len(row):]] == units
        return path, units

    if args.replay_final_only:
        records = [json.loads(l) for l in (HERE / "certification-records.jsonl").read_text().splitlines()]
        assert len(records) == 6 and {r["target"] for r in records} == set(pairs)
        replayed = []
        for r in records:
            target = r["target"]
            cnf, units = build(target)
            assert sha(cnf) == r["target_cnf_sha256"]
            proof_gz = HERE / r["normalized_proof_gzip"]
            assert sha(proof_gz) == r["normalized_proof_gzip_sha256"]
            start = time.monotonic()
            with tempfile.TemporaryDirectory(dir=HERE) as td0:
                raw = Path(td0) / "proof.drat"
                decompress(proof_gz, raw)
                raw_sha = sha(raw)
                assert raw_sha == r["normalized_raw_proof_sha256"]
                assert raw.stat().st_size == r["normalized_raw_proof_bytes"]
                addition_lines = 0
                with raw.open() as proof_text:
                    for line in proof_text:
                        fields = line.split()
                        assert fields and fields[-1] == "0" and fields[0] != "d"
                        addition_lines += 1
                assert addition_lines == r["normalized_additions"]
                run = subprocess.run([str(CHECKER), str(cnf), str(raw), "-p", "-U", "-W", "-I", "-t", "1200"],
                                     capture_output=True, text=True)
            elapsed = time.monotonic() - start
            log = (f"FINAL INDEPENDENT REPLAY target={target}\ncnf_sha256={sha(cnf)}\n"
                   f"proof_gzip_sha256={sha(proof_gz)}\nraw_proof_sha256={raw_sha}\n"
                   f"command={CHECKER} rebuilt-target raw -p -U -W -I -t 1200\n"
                   f"returncode={run.returncode}\nwall_seconds={elapsed:.3f}\n"
                   f"--- stdout ---\n{run.stdout}\n--- stderr ---\n{run.stderr}\n")
            (LOGS / f"case{target}-final-replay.log").write_text(log)
            if not strict_verified(run):
                raise RuntimeError(f"final replay failed for {target}; see {LOGS/f'case{target}-final-replay.log'}")
            replayed.append({"target": target, "verdict": "s VERIFIED", "seconds": elapsed})
            print(f"FINAL REPLAY {target}: s VERIFIED, strict RUP-only, zero warnings/errors/RAT core; {elapsed:.2f}s", flush=True)
        receipt = {"status": "ALL SIX FINAL CERTIFICATES INDEPENDENTLY REPLAYED", "results": replayed,
                   "checker_options": ["-p", "-U", "-W", "-I", "-t", "1200"]}
        (HERE / "final-replay-summary.json").write_text(json.dumps(receipt, indent=2) + "\n")
        return

    core_records = {}
    for line in (HERE / "core-scan/records.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["open_extensions"]:
            assert len(r["open_extensions"]) == 1
            core_records[r["open_extensions"][0]] = r
    assert set(core_records) == set(pairs)
    donor_records = {}
    for line in (OLD / "data/records.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r.get("kind") == "units" and r.get("result") == "UNSAT" and r.get("verified"):
            donor_records[r["case"]] = r

    results = []
    for target in sorted(pairs):
        donor = pairs[target]
        assert target not in accepted and donor in accepted
        core_rec = core_records[target]
        used = core_rec["used"]
        cnf, units_t = build(target)
        donor_cnf, units_d = build(donor)
        set_t, set_d = set(units_t), set(units_d)
        assert len(used) == 14 and set(used) <= set_t & set_d
        assert cases[target][0] == "555" and cases[donor][0] == "455"
        source_gz = OLD / f"data/proofs/units{donor}_v1.drat.gz"
        retained_source = PROOFS / f"source-donor{donor}-for-target{target}.drat.gz"
        if not retained_source.exists():
            shutil.copyfile(source_gz, retained_source)
        assert sha(retained_source) == sha(source_gz)
        start = time.monotonic()
        final_gz = PROOFS / f"case{target}.normalized.drat.gz"
        with tempfile.TemporaryDirectory(dir=HERE) as td0:
            td = Path(td0)
            raw = td / "donor.drat"
            lemmas = td / "core-lemmas.drat"
            normalized = td / "normalized.drat"
            target_core = td / "target-core.cnf"
            decompress(retained_source, raw)
            assert sha(raw) == donor_records[donor]["proof_sha256"] == core_rec["proof_sha256"]
            source_run = subprocess.run([str(CHECKER), str(donor_cnf), str(raw), "-t", "1200", "-l", str(lemmas)],
                                        capture_output=True, text=True)
            if not (source_run.returncode == 0 and "s VERIFIED" in source_run.stdout.splitlines()
                    and "0 RAT lemmas in core" in source_run.stdout):
                raise RuntimeError(f"donor {donor} core extraction failed")
            additions = deletions = 0
            with lemmas.open() as src, normalized.open("w") as dst:
                for line in src:
                    s = line.strip()
                    if not s:
                        continue
                    fields = s.split()
                    if fields[0] == "d":
                        deletions += 1
                        continue
                    assert fields[-1] == "0"
                    dst.write(s + "\n")
                    additions += 1
            assert additions > 0
            target_run = subprocess.run([str(CHECKER), str(cnf), str(normalized), "-p", "-U", "-W", "-I", "-t", "1200", "-c", str(target_core)],
                                        capture_output=True, text=True)
            core_set = set(read_clauses(target_core)) if target_core.exists() else set()
            normalized_sha = sha(normalized)
            normalized_bytes = normalized.stat().st_size
            with normalized.open("rb") as src, gzip.open(final_gz, "wb", compresslevel=6) as dst:
                shutil.copyfileobj(src, dst, length=1 << 20)
        elapsed = time.monotonic() - start
        source_log = (f"donor={donor} target={target}\ndonor_cnf_sha256={sha(donor_cnf)}\n"
                      f"donor_raw_proof_sha256={donor_records[donor]['proof_sha256']}\n"
                      f"returncode={source_run.returncode}\n--- stdout ---\n{source_run.stdout}\n--- stderr ---\n{source_run.stderr}\n")
        (LOGS / f"case{target}-donor-extraction.log").write_text(source_log)
        target_log = (f"target={target} donor={donor}\ncommand={CHECKER} exact-target normalized -p -U -W -I -t 1200 -c target-core\n"
                      f"target_cnf_sha256={sha(cnf)}\nnormalized_additions={additions}\ndeletion_records_stripped={deletions}\n"
                      f"returncode={target_run.returncode}\nwall_seconds_including_extraction={elapsed:.3f}\n"
                      f"--- stdout ---\n{target_run.stdout}\n--- stderr ---\n{target_run.stderr}\n")
        (LOGS / f"case{target}-certification.log").write_text(target_log)
        if not strict_verified(target_run):
            final_gz.unlink(missing_ok=True)
            raise RuntimeError(f"target {target} strict normalized replay failed; see {LOGS/f'case{target}-certification.log'}")
        core_used = [u for u in units_t if (u,) in core_set]
        rec = {"target": target, "donor": donor, "target_tuple": cases[target], "donor_tuple": cases[donor],
               "target_cnf": str(cnf.relative_to(HERE)), "target_cnf_sha256": sha(cnf),
               "target_variables": nv, "target_clauses": len(row)+47,
               "source_donor_proof_gzip": str(retained_source.relative_to(HERE)),
               "source_donor_proof_gzip_sha256": sha(retained_source),
               "source_donor_raw_proof_sha256": donor_records[donor]["proof_sha256"],
               "normalized_proof_gzip": str(final_gz.relative_to(HERE)),
               "normalized_proof_gzip_sha256": sha(final_gz),
               "normalized_raw_proof_sha256": normalized_sha, "normalized_raw_proof_bytes": normalized_bytes,
               "normalized_additions": additions, "deletion_records_stripped": deletions,
               "target_verdict": "s VERIFIED", "target_checker_options": ["-p", "-U", "-W", "-I", "-t", "1200"],
               "target_core_used_units": core_used,
               "target_units_minus_donor": sorted(set_t-set_d), "donor_units_minus_target": sorted(set_d-set_t),
               "shared_donor_core_positive_units": used,
               "target_absent_from_65790_union": True,
               "certification_seconds_including_donor_extraction": elapsed,
               "log": str((LOGS / f"case{target}-certification.log").relative_to(HERE))}
        results.append(rec)
        (HERE / "certification-records.jsonl").write_text("".join(json.dumps(r)+"\n" for r in results))
        # core unit-use is retained in the record; the final replay emits a fresh core if requested.
        print(f"CERTIFIED {target} from {donor}: exact target s VERIFIED; RUP-only, zero warnings/errors/RAT core; additions={additions}; {elapsed:.2f}s; CNF={rec['target_cnf_sha256']}", flush=True)
    assert len(results) == 6
    summary = {"status": "ALL SIX EXACT TARGET CNFS HAVE NORMALIZED DRAT CERTIFICATES",
               "new_exclusions": sorted(pairs), "count": 6,
               "donors": {str(t): pairs[t] for t in sorted(pairs)},
               "preexisting_union_size": 65790, "projected_exclusions_if_accepted": 65796,
               "projected_effective_cases_remaining": 94528-65796, "projected_open_hard_parents": 8061-6,
               "global_frozen_cover": "UNCHANGED 101594 CERTIFIED / 11585 OPEN",
               "scope": "Only six labelled parents in the second-sender split. No production ledger, wall row, profile, Lemma L, or Ramsey-bound change.",
               "reproduce": "python3 certify_transport.py --replay-final-only"}
    (HERE / "certification-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
