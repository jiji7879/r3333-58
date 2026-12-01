#!/usr/bin/env python3
"""Extract actual unit usage of the recent 45 small bare-parent DRAT proofs.

All temporary files and receipts are written below this member's directory.
No closure is inferred without a later replay on the target's own exact CNF.
"""
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OLD = REPO / ".ultramath/smx2ohdb1/m6"
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
CHECKER = OLD / "bin/drat-trim"
OUT = HERE / "core-scan"
OUT.mkdir(exist_ok=True)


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


def clauses(path):
    ans = []
    for line in path.read_text().splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[-1] == "0" and fields[0].lstrip("-").isdigit():
            ans.append(tuple(map(int, fields[:-1])))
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


def main():
    nv, row = K.parse_cnf(ROW)
    assert (nv, len(row)) == (17847, 169339)
    cases = K.case_list(row)
    case_units = [tuple(K.case_pins(c)) for c in cases]
    for_units = lambda i : case_units[i]
    raw_lines = ROW.read_text().splitlines()
    h = next(i for i, l in enumerate(raw_lines) if l.startswith("p "))
    body = "\n".join(l.strip() for l in raw_lines[h+1:] if l.strip()) + "\n"
    assert body.count("\n") == len(row)
    new45 = set(json.loads((REPO / "results/k58-new-hard-parents-2026-11-30/new-cases.json").read_text()))
    records = {}
    for line in (OLD / "data/records.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r.get("case") in new45 and r.get("kind") == "units" and r.get("result") == "UNSAT" and r.get("verified"):
            records[r["case"]] = r
    assert set(records) == new45
    accepted = accepted_union()
    receipt_path = OUT / "records.jsonl"
    completed = {}
    if receipt_path.exists():
        for line in receipt_path.read_text().splitlines():
            r = json.loads(line)
            if r.get("verified"):
                completed[r["case"]] = r
    for num, case_id in enumerate(sorted(new45), 1):
        if case_id in completed:
            r = completed[case_id]
            print(f"{num:2}/45 case {case_id} cached used={r['used_count']} opens={len(r['open_extensions'])}", flush=True)
            continue
        r0 = records[case_id]
        units = list(for_units(case_id))
        assert len(units) == 47
        text = (f"p cnf {nv} {len(row)+47}\n" + body + "".join(f"{u} 0\n" for u in units))
        start = time.monotonic()
        with tempfile.TemporaryDirectory(dir=OUT) as td0:
            td = Path(td0)
            cnf = td / "target.cnf"
            proof = td / "proof.drat"
            core = td / "core.cnf"
            cnf.write_text(text)
            assert sha(cnf) == r0["cnf_sha256"], case_id
            with gzip.open(OLD / f"data/proofs/units{case_id}_v1.drat.gz", "rb") as src, proof.open("wb") as dst:
                while block := src.read(1 << 20):
                    dst.write(block)
            assert sha(proof) == r0["proof_sha256"], case_id
            run = subprocess.run([str(CHECKER), str(cnf), str(proof), "-t", "1200", "-c", str(core)],
                                 capture_output=True, text=True)
            log = (f"case={case_id}\ncnf_sha256={sha(cnf)}\nproof_sha256={sha(proof)}\n"
                   f"returncode={run.returncode}\n--- stdout ---\n{run.stdout}\n--- stderr ---\n{run.stderr}\n")
            (OUT / f"case{case_id}.log").write_text(log)
            if not (run.returncode == 0 and "s VERIFIED" in run.stdout.splitlines()):
                raise RuntimeError(f"case {case_id} replay failed; see {OUT/f'case{case_id}.log'}")
            core_set = set(clauses(core))
            used = [u for u in units if (u,) in core_set]
            unused = [u for u in units if (u,) not in core_set]
            used_set = set(used)
            extensions = [i for i, us in enumerate(case_units) if used_set <= set(us)]
            open_extensions = [i for i in extensions if i not in accepted]
            positive_members = [u for u in units if u > 0 and u not in K.GUARDS] if hasattr(K, "GUARDS") else [u for u in units if u > 0 and u not in (11598,12076,12554,13032)]
            positive_used = [u for u in used if u in positive_members]
            rec = {"case": case_id, "verified": True, "cnf_sha256": sha(cnf),
                   "proof_sha256": sha(proof), "core_clauses": len(core_set),
                   "used": used, "unused": unused, "used_count": len(used),
                   "positive_memberships": len(positive_members), "positive_memberships_used": len(positive_used),
                   "extensions": extensions, "open_extensions": open_extensions,
                   "checker_seconds": time.monotonic()-start}
        with receipt_path.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"{num:2}/45 case {case_id} VERIFIED used={len(used)} positive={len(positive_used)}/{len(positive_members)} extensions={len(extensions)} OPEN={len(open_extensions)} seconds={rec['checker_seconds']:.2f}", flush=True)
        if open_extensions:
            print("  OPEN CANDIDATES", open_extensions, flush=True)
    summary = [json.loads(l) for l in receipt_path.read_text().splitlines()]
    assert len({r["case"] for r in summary}) == 45
    result = {"verified": len(summary), "cases_with_open_extension_candidates": [r["case"] for r in summary if r["open_extensions"]],
              "open_extension_union": sorted({i for r in summary for i in r["open_extensions"]}),
              "scope": "Core extraction and source-formula replay only. An open extension is merely a candidate until its own target CNF is rebuilt and the proof replayed against it."}
    (OUT / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
