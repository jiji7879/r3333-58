#!/usr/bin/env python3
"""Independent strict replay of K58 cover evidence, with flag sensitivity.

Same regeneration path as tools/verify_parallel.py (bundle cover_evidence.py,
frozen ledger row + recipe) but the checker invocation is chosen by the caller
and every run records the full flag list, return code, verdict line and any
drat-trim WARNING lines.  `--mode iW` is the warning-intolerant control:
drat-trim -i -W, where -W turns the first warning into an immediate exit.

Usage:
  strict_replay.py --bundle .scratch/k58 --evidence .scratch/k58/work/evidence \
      --ids ids.txt --checker .scratch/satcheck/bin/drat-trim \
      --mode {auto,i,iW} [--limit N] [--out out.jsonl]
"""
import argparse
import gzip
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MODES = {"auto": [], "i": ["-i"], "iW": ["-i", "-W"], "w": ["-i", "-w"]}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_one(ce, cid, row, case, checker, flags, timeout):
    marker = case / "verified.json"
    rec = {"id": cid, "case": str(case), "flags": flags, "checker_sha256": sha256_file(checker)}
    try:
        ev = json.loads(marker.read_text())
    except Exception as exc:                                  # noqa: BLE001
        return dict(rec, status="FAIL unreadable verified.json", error=str(exc))
    rec["receipt_sha256"] = sha256_file(marker)
    if ev.get("id") != cid:
        return dict(rec, status="FAIL id mismatch")
    chunks = ce.formula_chunks(row, ev["recipe"])
    ident = ce.formula_id(chunks)
    rec["regenerated_input_sha256"] = ident["sha256"]
    if ident["sha256"] != ev["input"]["sha256"]:
        return dict(rec, status="FAIL regenerated CNF differs from the recorded input")
    tmp = Path(tempfile.mkdtemp(prefix="strict-replay-"))
    try:
        cnf, proof = tmp / "f.cnf", tmp / "p.drat"
        ce.write_formula(cnf, chunks)
        try:
            with gzip.open(case / "certificate.drat.gz", "rb") as src, proof.open("wb") as dst:
                shutil.copyfileobj(src, dst)
        except Exception as exc:                              # noqa: BLE001
            return dict(rec, status="FAIL certificate is not a gzip stream", error=str(exc))
        proof_sha = sha256_file(proof)
        rec["decompressed_proof_sha256"] = proof_sha
        rec["decompressed_proof_bytes"] = proof.stat().st_size
        if proof_sha != ev["drat"]["sha256"]:
            return dict(rec, status="FAIL decompressed DRAT hash mismatch")
        cmd = [str(checker), str(cnf), str(proof)] + flags
        try:
            job = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, timeout=timeout)
        except subprocess.TimeoutExpired:
            return dict(rec, status="TIMEOUT", command=cmd)
        out = job.stdout.decode("utf-8", "replace")
        lines = out.splitlines()
        rec["command"] = cmd
        rec["rc"] = job.returncode
        rec["verdict"] = next((ln.strip() for ln in reversed(lines) if ln.startswith("s ")), None)
        rec["warnings"] = [ln.strip() for ln in lines if "WARNING" in ln]
        rec["accepted"] = job.returncode == 0 and "s VERIFIED" in lines
        return dict(rec, status="ok" if rec["accepted"] else "FAIL checker rejected")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--evidence", required=True)
    p.add_argument("--ids", required=True)
    p.add_argument("--checker", required=True)
    p.add_argument("--mode", default="i", choices=sorted(MODES))
    p.add_argument("--limit", type=int)
    p.add_argument("--timeout", type=float, default=120.0)
    p.add_argument("--out")
    a = p.parse_args()
    bundle, evidence = Path(a.bundle).resolve(), Path(a.evidence).resolve()
    sys.path.insert(0, str(bundle))
    import cover_evidence as ce
    ledger = {r["id"]: r for r in ce.records(bundle / "case-ledger.jsonl.gz")}
    ids = [x.strip() for x in Path(a.ids).read_text().splitlines() if x.strip()]
    if a.limit:
        ids = ids[:a.limit]
    flags = MODES[a.mode]
    records, bad = [], 0
    for cid in ids:
        row, case = ledger.get(cid), evidence / cid[:2] / cid
        if row is None or not (case / "verified.json").is_file():
            records.append({"id": cid, "status": "SKIP no ledger row or no evidence", "flags": flags})
            bad += 1
            continue
        rec = check_one(ce, cid, row, case, Path(a.checker).resolve(), flags, a.timeout)
        records.append(rec)
        if rec["status"] != "ok":
            bad += 1
        print(f"{cid[:12]} {a.mode:4s} {rec['status']:12s} rc={rec.get('rc')} "
              f"warnings={len(rec.get('warnings', []))}", flush=True)
    summary = dict(mode=a.mode, flags=flags, cases=len(records), failed=bad,
                   accepted=sum(1 for r in records if r.get("accepted")),
                   warned=sum(1 for r in records if r.get("warnings")))
    print(json.dumps(summary))
    if a.out:
        Path(a.out).write_text(json.dumps(dict(summary=summary, records=records), indent=1) + "\n")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
