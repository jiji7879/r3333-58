#!/usr/bin/env python3
"""Run one fixture through every relevant drat-trim flag combination.

Usage: run_matrix.py <checker> <fixture-dir> [<json-out>]

Prints a table and (optionally) writes one JSON object per (fixture, flags) pair.
"accepted" means exactly the gate every repo helper uses: returncode == 0 and a
line whose text is `s VERIFIED`.
"""
import hashlib
import json
import subprocess
import sys
from itertools import product
from pathlib import Path

FLAGSETS = [
    [],
    ["-i"],
    ["-i", "-w"],
    ["-w"],
    ["-I"],
    ["-I", "-w"],
    ["-i", "-W"],
    ["-i", "-U"],
    ["-i", "-w", "-U"],
]


def run(checker, cnf, proof, flags, timeout=6):
    cmd = [str(checker), str(cnf), str(proof)] + flags
    try:
        job = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode("utf-8", "replace")
        return dict(command=cmd, rc=None, verdict=None, warnings=[],
                    accepted=False, timed_out=True, last_lines=out.splitlines()[-3:])
    out = job.stdout.decode("utf-8", "replace")
    lines = out.splitlines()
    verdict = None
    for line in lines:
        if line.startswith("s "):
            verdict = line.strip()
    warnings = [ln.strip() for ln in lines if "WARNING" in ln]
    return dict(command=cmd, rc=job.returncode, verdict=verdict,
                warnings=warnings,
                accepted=(job.returncode == 0 and "s VERIFIED" in lines),
                last_lines=lines[-3:])


def main():
    checker = Path(sys.argv[1]).resolve()
    fixtures = Path(sys.argv[2])
    out = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    cnf = fixtures / "xor.cnf"
    pairs = [(cnf, p) for p in (sorted(fixtures.glob("*.bin")) + sorted(fixtures.glob("*.drat")))]
    if (fixtures / "xor3.cnf").exists():
        pairs.append((fixtures / "xor3.cnf", fixtures / "xor3-delnonexistent.drat"))
    if (fixtures / "xor-truncated.cnf").exists():
        pairs.append((fixtures / "xor-truncated.cnf", fixtures / "xor-valid.drat"))
        pairs.append((fixtures / "xor-truncated.cnf", fixtures / "xor-valid.bin"))
    records = []
    for cnf, proof in pairs:
        for flags in FLAGSETS:
            rec = run(checker, cnf, proof, list(flags))
            rec.update(proof=proof.name, cnf=cnf.name, flags=flags,
                       proof_sha256=hashlib.sha256(proof.read_bytes()).hexdigest())
            records.append(rec)
            print(f"{cnf.name:20s} {proof.name:26s} {' '.join(flags) or '(none)':12s} "
                  f"rc={rec['rc']} accepted={str(rec['accepted']):5s} "
                  f"verdict={rec['verdict']} warnings={len(rec['warnings'])}"
                  f"{' TIMEOUT' if rec.get('timed_out') else ''}", flush=True)
            if rec["warnings"]:
                print(f"    warning[0]: {rec['warnings'][0][:100]}")
    if out:
        out.write_text("\n".join(json.dumps(r, sort_keys=True) for r in records) + "\n")
        print(f"\nwrote {len(records)} records to {out}")


if __name__ == "__main__":
    main()
