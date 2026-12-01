#!/usr/bin/env python3
"""Coordinator's complete independent replay of all 954 cross-case exclusions.
Rebuilds each target from the frozen edge-colouring row and case encoder,
checks every input hash and case identity, then reads the whole checker output.
Only strict addition-only RUP certificates count: no status text is recycled.
"""
import collections
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
SOURCE = REPO / "results/k58-pin-node-closures-2026-11-30"
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def load_encoder():
    spec = importlib.util.spec_from_file_location("frozen_encoder", SOURCE / "code/k58m7.py")
    encoder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(encoder)
    return encoder


def old_ids():
    result = set()
    for name in ("rup58754.json", "ac40425.json", "direct18.json",
                 "bare-core-222.json", "new-cases.json"):
        result.update(json.loads((SOURCE / name).read_text()))
    result.update(json.loads((REPO / "results/k58-new-hard-parents-2026-11-30/new-cases.json").read_text()))
    result.update((13319, 63495, 1634, 1166, 1825, 1828,
                   1044, 1047, 1189, 1198, 1281, 1285))
    assert len(result) == 65796
    return result


def main():
    encoder = load_encoder()
    nv, row = encoder.parse_cnf(ROW)
    assert digest(ROW) == "9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71"
    assert digest(ROOT / "bin/drat-trim") == "4716575ea135cd3c52a8e3cdd2a60f5d0c994f5757fb14b6217f7ebf657a656b"
    cases = encoder.case_list(row)
    assert len(cases) == 125248
    records = json.loads((ROOT / "exclusions-954.json").read_text())
    ids = sorted(map(int, records))
    old = old_ids()
    # The A-support definition used by the second-sender hard-parent census.
    # These are supports of 14/15 colour-1 edges; nothing about their later
    # auxiliary variables enters this tested partition.
    a455 = [{1, 3, 6, 7}, {1, 3, 6, 12}, {1, 3, 7, 12},
            {1, 6, 7, 12}, {3, 6, 7, 12}]
    hard = {i for i, case in enumerate(cases)
            if (case[0] == "455" and set(case[1]) in a455)
            or (case[0] in {"545", "554", "555"} and set(case[1]) == {1, 3, 6, 7, 12})}
    assert len(hard) == 8128
    assert len(old & hard) == 73 and len(hard - old) == 8055
    assert len(ids) == 954 and not old.intersection(ids) and not set(ids).intersection(hard)
    row_lines = ROW.read_text().splitlines()
    start = next(i for i, line in enumerate(row_lines) if line.startswith("p "))
    body = "\n".join(line.strip() for line in row_lines[start + 1:] if line.strip()) + "\n"
    scratch = ROOT / "replaying.cnf"
    receipts = ROOT / "logs"
    receipts.mkdir(exist_ok=True)
    (ROOT / "full-replay.jsonl").write_text("")
    start_time = time.time()
    counts = collections.Counter()
    failed = []
    with (ROOT / "full-replay.jsonl").open("a") as out:
        for number, target in enumerate(ids, 1):
            rec = records[str(target)]
            case = cases[target]
            assert target == rec["target"]
            assert [case[0], *map(list, case[1:])] == [rec["shape"], rec["A"], rec["C"], rec["D"]]
            units = list(encoder.case_pins(case))
            assert len(units) == 47 == len(set(units))
            assert all(1 <= abs(unit) <= nv for unit in units)
            positive = {y for y in case[1] + case[2] + case[3]}
            assert set(rec["node_pins"]).issubset(positive)
            scratch.write_text(f"p cnf {nv} {len(row)+47}\n" + body +
                               "".join(f"{unit} 0\n" for unit in units))
            cnf_hash = digest(scratch)
            assert cnf_hash == rec["target_cnf_sha256"], (target, "target hash")
            proof = ROOT / "nodes" / f"node{rec['source_donor']}.drat"
            proof_hash = digest(proof)
            assert proof_hash == rec["node_proof_sha256"], (target, "proof hash")
            lines = [line.split() for line in proof.read_text().splitlines() if line.strip()]
            assert len(lines) == rec["node_additions"]
            assert all(line[-1] == "0" and line[0] != "d" for line in lines)
            t0 = time.time()
            run = subprocess.run([str(ROOT / "bin/drat-trim"), str(scratch), str(proof),
                                  "-p", "-U", "-W", "-I", "-t", "300"],
                                 capture_output=True, text=True, timeout=330)
            log = run.stdout + run.stderr
            log_path = receipts / f"case{target}.log"
            log_path.write_text(log)
            text = log.upper()
            ok = (run.returncode == 0 and log.count("s VERIFIED") == 1
                  and "0 RAT lemmas in core" in log
                  and "s NOT VERIFIED" not in log
                  and "WARNING" not in text and "ERROR" not in text)
            item = {"target": target, "verdict": "s VERIFIED" if ok else "REJECTED",
                    "returncode": run.returncode, "source_donor": rec["source_donor"],
                    "target_cnf_sha256": cnf_hash, "node_proof_sha256": proof_hash,
                    "seconds": round(time.time() - t0, 3)}
            out.write(json.dumps(item, sort_keys=True) + "\n")
            out.flush()
            counts[case[0]] += 1 if ok else 0
            if not ok:
                failed.append(target)
                print("REJECTED", item, log[-1000:], flush=True)
            if number % 100 == 0 or not ok:
                print(f"{number}/954; {time.time()-start_time:.1f} s; rejected={failed}", flush=True)
    scratch.unlink(missing_ok=True)
    summary = {"checked": len(ids), "verified": sum(counts.values()),
               "by_shape_verified": dict(sorted(counts.items())),
               "rejected": failed, "base_union": 65796,
               "combined_exclusions": len(ids) + 65796 if not failed else None,
               "seconds": round(time.time() - start_time, 3)}
    (ROOT / "full-replay-summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1), flush=True)
    assert not failed


if __name__ == "__main__":
    main()
