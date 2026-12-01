#!/usr/bin/env python3
"""Collect the measured pilots in logs/ into experiments.json (no typing)."""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGS = HERE / "logs"


def field(text, key):
    m = re.search(rf"^{key}=(.*)$", text, re.M)
    return m.group(1).strip() if m else None


def cpu_seconds(path):
    if not path.exists():
        return None
    t = path.read_text()
    out = {}
    for key, pat in (("wall_s", r"Elapsed \(wall clock\) time.*?: (.*)$"),
                     ("user_s", r"User time \(seconds\): (.*)$"),
                     ("cpu_percent", r"Percent of CPU this job got: (.*)$"),
                     ("max_rss_kb", r"Maximum resident set size \(kbytes\): (.*)$")):
        m = re.search(pat, t, re.M)
        out[key] = m.group(1).strip() if m else None
    return out


rows = []
for rec in sorted(LOGS.glob("*.receipt")):
    name = rec.name[:-len(".receipt")]
    text = rec.read_text()
    log = LOGS / f"{name}.log"
    stats = {}
    if log.exists():
        lt = log.read_text()
        for key in ("conflicts:", "decisions:", "propagations:"):
            m = re.search(rf"^c {re.escape(key)}\s+(\d+)", lt, re.M)
            if m:
                stats[key.rstrip(":")] = int(m.group(1))
        m = re.search(r"^s (\w+)", lt, re.M)
        stats["verdict"] = m.group(1) if m else None
    row = {
        "run": name,
        "cnf": field(text, "cnf"),
        "cnf_sha256": field(text, "cnf_sha256"),
        "solver_sha256": field(text, "solver_sha256"),
        "flags": field(text, "flags"),
        "returncode": field(text, "returncode"),
        "proof_bytes": field(text, "proof_bytes"),
        "proof_sha256": field(text, "proof_sha256"),
        "checker": field(text, "checker"),
        "checker_sha256": field(text, "checker_sha256"),
        "checker_returncode": field(text, "checker_returncode"),
        "timing": cpu_seconds(LOGS / f"{name}.time"),
        **stats,
    }
    if (LOGS / f"{name}.drat-trim.log").exists():
        dt = (LOGS / f"{name}.drat-trim.log").read_text()
        row["checker_log"] = {
            "verified": "s VERIFIED" in dt,
            "core_clauses": (re.search(r"c (\d+) of (\d+) clauses in core", dt) or [None, None])[1],
            "core_lemmas": (re.search(r"c (\d+) of (\d+) lemmas in core", dt) or [None, None])[1],
            "lemmas": (re.search(r"c (\d+) of (\d+) lemmas in core", dt) or [None, None, None])[2],
            "resolution_steps": (re.search(r"using (\d+) resolution steps", dt) or [None, None])[1],
            "verification_time_s": (re.search(r"verification time: ([\d.]+) seconds", dt) or [None, None])[1],
        }
    rows.append(row)

NOTES = {
    "compact-pos": {"proof_bytes_measured_before_deletion": 813190964,
                    "note": "run finished UNSAT under a 45% CPU share; the DRAT was "
                            "measured and then deleted, not replayed"},
    "fullD-pos-baseline": {"note": "byte-identical to the certified DRAT "
                                   "445500bd...aac2dd (845474009 bytes) and to the "
                                   "recorded drat-trim core (3245821 of 10022721 lemmas)"},
    "portfolio-pos": {"note": "certificate retained as proofs/case1500-pos-portfolio-ge3.drat.gz"},
    "portfolio-pos.strict-replay": {"note": "addition-only-RUP flag set (-p -U -W -I / -U -W -I): "
                                           "checker process OOM-killed after 17.68 s CPU on the shared VM; "
                                           "resource limit, not a verification failure and not a verdict; "
                                           "see the plain replay in portfolio-pos.drat-trim.log"},
}
for r in rows:
    if r["run"] in NOTES:
        r["notes"] = NOTES[r["run"]]
json.dump({"runs": rows}, open(HERE / "experiments.json", "w"), indent=2)
for r in rows:
    print(f"{r['run']:26s} {str(r.get('verdict')):9s} conf={r.get('conflicts')} "
          f"proof={r['proof_bytes']} user_s={r['timing']['user_s'] if r['timing'] else None} "
          f"cpu={r['timing']['cpu_percent'] if r['timing'] else None}")
