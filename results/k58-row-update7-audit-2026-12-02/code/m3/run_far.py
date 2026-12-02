#!/usr/bin/env python3
"""Exactly one guarded, proof-producing far-0.0 Kissat run.

The 3300 s solver cap fits within the shell tool's 3600 s foreground limit,
leaving time for orderly process/proof finalization.  This is a single run,
not resumable and not a retry loop.
"""
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

TIME_LIMIT = 3300
MEMORY_LIMIT = 3 * 2**30
MIN_FREE_DISK = 22 * 2**30
MIN_AVAILABLE_RAM = 2**30
FORMULA_SHA256 = "b6db08dcaee42e44a05b579e9ea2907f5a9170ba8684f71e302605f6bb142a7e"
ROOT = Path(__file__).resolve().parents[3]
KISSAT = ROOT / "results/k58-case1500-counter-portfolio-2026-12-01/bin/kissat"
FORMULA = Path("far-0.0.cnf").resolve()
PROOF = Path("far-0.0.drat.gz").resolve()
COMMAND = ["prlimit", f"--as={MEMORY_LIMIT}", "--", str(KISSAT),
           "--unsat", "--factor=false", f"--time={TIME_LIMIT}",
           str(FORMULA), str(PROOF)]


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 2**20), b""):
            h.update(block)
    return h.hexdigest()


def mem_available():
    with open("/proc/meminfo") as f:
        fields = dict((line.split(":", 1)[0], line.split(":", 1)[1]) for line in f)
    return int(fields["MemAvailable"].split()[0]) * 1024


def rss(pid):
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) * 1024
    except FileNotFoundError:
        pass
    return 0


def active_solvers():
    found = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            comm = (entry / "comm").read_text().strip()
            if comm in {"kissat", "cadical", "drat-trim"}:
                found.append((int(entry.name), comm))
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            pass
    return found


def write_json(path, value):
    tmp = Path(str(path) + ".new")
    tmp.write_text(json.dumps(value, indent=2) + "\n")
    os.replace(tmp, path)


def main():
    marker = Path("far-0.0.run-started.json")
    if marker.exists():
        raise SystemExit("Refusing a second run: far-0.0.run-started.json already exists")
    if PROOF.exists() or Path("far-0.0.kissat.log").exists():
        raise SystemExit("Refusing to overwrite pre-existing proof/log")
    assert sha256(FORMULA) == FORMULA_SHA256
    active = active_solvers()
    if len(active) >= 2:
        raise SystemExit(f"Refusing a third concurrent solver: {active}")
    free = shutil.disk_usage(".").free
    available = mem_available()
    if free < 30 * 2**30 or available < 4 * 2**30:
        raise SystemExit(f"Insufficient resources: free={free}, MemAvailable={available}")
    receipt = {
        "schema": "one-bounded-far-run-v1", "started_utc": utc(),
        "formula": str(FORMULA), "formula_sha256": FORMULA_SHA256,
        "kissat": str(KISSAT), "kissat_sha256": sha256(KISSAT),
        "kissat_version": "4.0.4", "command": COMMAND,
        "solver_time_cap_seconds": TIME_LIMIT,
        "address_space_cap_bytes": MEMORY_LIMIT,
        "minimum_free_disk_guard_bytes": MIN_FREE_DISK,
        "minimum_available_ram_guard_bytes": MIN_AVAILABLE_RAM,
        "precheck": {"free_disk_bytes": free, "mem_available_bytes": available,
                     "active_solvers": active},
        "state": "launching",
    }
    write_json(marker, receipt)
    start = time.monotonic()
    peak_rss = 0
    stop_reason = None
    next_report = 0
    with open("far-0.0.kissat.log", "wb") as log:
        proc = subprocess.Popen(COMMAND, stdout=log, stderr=subprocess.STDOUT)
        receipt.update(state="running", pid=proc.pid, started_monotonic=start)
        write_json(marker, receipt)
        while True:
            try:
                code = proc.wait(timeout=15)
                break
            except subprocess.TimeoutExpired:
                pass
            elapsed = time.monotonic() - start
            peak_rss = max(peak_rss, rss(proc.pid))
            free = shutil.disk_usage(".").free
            available = mem_available()
            status = {
                "updated_utc": utc(), "pid": proc.pid, "state": "running",
                "elapsed_seconds": round(elapsed, 3), "solver_cap_seconds": TIME_LIMIT,
                "rss_bytes": rss(proc.pid), "peak_rss_bytes": peak_rss,
                "compressed_proof_bytes_so_far": PROOF.stat().st_size if PROOF.exists() else 0,
                "free_disk_bytes": free, "mem_available_bytes": available,
                "stop_reason": stop_reason,
            }
            write_json("far-0.0.status.json", status)
            if elapsed >= next_report:
                print(json.dumps(status), flush=True)
                next_report = int(elapsed // 60 + 1) * 60
            if stop_reason is None:
                if free < MIN_FREE_DISK:
                    stop_reason = "free_disk_guard"
                elif available < MIN_AVAILABLE_RAM:
                    stop_reason = "available_ram_guard"
                if stop_reason is not None:
                    receipt["stop_reason"] = stop_reason
                    write_json(marker, receipt)
                    proc.send_signal(signal.SIGINT)
        elapsed = time.monotonic() - start
        peak_rss = max(peak_rss, rss(proc.pid))
    result = {10: "SAT", 20: "UNSAT"}.get(code, "BOUNDED_UNKNOWN")
    proof_size = PROOF.stat().st_size if PROOF.exists() else 0
    # A gzip integrity check is only container integrity.  In particular, an
    # UNKNOWN run's complete gzip stream remains an incomplete/non-evidence DRAT.
    gzip_integrity = None
    if PROOF.exists():
        gzip_integrity = subprocess.run(["gzip", "-t", str(PROOF)]).returncode == 0
    receipt.update({
        "state": "solver_finished", "finished_utc": utc(), "exit_code": code,
        "result": result, "elapsed_seconds": round(elapsed, 3),
        "peak_solver_rss_bytes": peak_rss, "stop_reason": stop_reason,
        "compressed_proof_bytes": proof_size, "gzip_integrity": gzip_integrity,
        "proof_status": "candidate complete proof; strict independent replay still required"
                        if result == "UNSAT" else "NON-EVIDENCE: no UNSAT exit",
        "free_disk_bytes_after": shutil.disk_usage(".").free,
        "mem_available_bytes_after": mem_available(),
    })
    write_json("far-0.0.run-finished.json", receipt)
    write_json("far-0.0.status.json", receipt)
    print(json.dumps(receipt, indent=2), flush=True)
    # Preserve Kissat's conventional code, but do not let UNSAT (20) be
    # mistaken by `bash -e` for an unhandled wrapper failure.
    raise SystemExit(0)


if __name__ == "__main__":
    main()
