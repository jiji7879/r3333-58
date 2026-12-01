#!/usr/bin/env python3
"""Strict replacement replay for m6 terminal certificates that were closed
through a `drat-trim -i -w` invocation.

Source of truth: results/wall-closeout-2026-11-26/m6-all-terminal-proofs-coordinator-replay.json
(the recorded closure) plus .ultramath/smwxbvh79/m6/frontier-c488_021-001.json
(cnf/proof identities).  Nothing is written outside this directory: the CNF and
proof are read in place, and each run's stdout is captured in memory.

Usage: m6_strict_replay.py <leaf-id> [<leaf-id> ...]
"""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
MEMBER = REPO / ".ultramath/smwxbvh79/m6"
CLOSURE = REPO / "results/wall-closeout-2026-11-26/m6-all-terminal-proofs-coordinator-replay.json"
CHECKERS = {
    "m6-recorded": MEMBER / "checker/drat-trim",
    "pinned-k58": REPO / ".scratch/satcheck/bin/drat-trim",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(ids):
    closure = {x["id"]: x for x in json.loads(CLOSURE.read_text())["leaves"]}
    frontier = {x["id"]: x for x in json.loads((MEMBER / "frontier-c488_021-001.json").read_text())["closed"]}
    out = []
    for cid in ids:
        leaf, rec = frontier[cid], closure[cid]
        cnf = MEMBER / "cnf" / f"H11p-{cid}.cnf"
        proof = MEMBER / leaf["drat_path"]
        got = {"id": cid, "cnf": str(cnf), "proof": str(proof),
               "cnf_sha256": sha256_file(cnf), "drat_sha256": sha256_file(proof),
               "recorded_cnf_sha256": rec["cnf_sha256"],
               "recorded_drat_sha256": rec["drat_sha256"],
               "recorded_flags": ["-i", "-w"], "runs": []}
        got["artifacts_match_record"] = (got["cnf_sha256"] == rec["cnf_sha256"] and
                                         got["drat_sha256"] == rec["drat_sha256"])
        for name, checker in CHECKERS.items():
            for flags in (["-i"], ["-i", "-w"], []):
                cmd = [str(checker), str(cnf), str(proof)] + flags
                t0 = time.monotonic()
                job = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, timeout=280)
                text = job.stdout.decode("utf-8", "replace")
                lines = text.splitlines()
                run = {"checker": name, "checker_sha256": sha256_file(checker),
                       "flags": flags, "rc": job.returncode,
                       "verdict": next((l.strip() for l in reversed(lines) if l.startswith("s ")), None),
                       "warnings": [l.strip() for l in lines if "WARNING" in l],
                       "accepted": job.returncode == 0 and "s VERIFIED" in lines,
                       "wall_seconds": round(time.monotonic() - t0, 3)}
                got["runs"].append(run)
                print(f"{cid:14s} {name:12s} {' '.join(flags) or '(auto)':8s} rc={run['rc']:3d} "
                      f"accepted={run['accepted']} warnings={len(run['warnings'])} "
                      f"{run['wall_seconds']}s", flush=True)
        out.append(got)
    return out


if __name__ == "__main__":
    result = main(sys.argv[1:])
    Path(__file__).resolve().parent.parent.joinpath("out/m6_strict_replay.json").write_text(
        json.dumps(result, indent=1) + "\n")
    print("artifacts_match_record:", all(r["artifacts_match_record"] for r in result))
