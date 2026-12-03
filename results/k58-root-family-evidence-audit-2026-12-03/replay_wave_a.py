#!/usr/bin/env python3
"""Hash-bound replay of the only in-tree CNF+DRAT set that is bound to a frozen
K58 cover row.

The set: results/wave-a-joint-case0-2026-11-27/package -- two base CNFs
(`base/local-branch-<c>.cnf`) and 400 binary DRAT proofs over the derived query
CNFs (base plus the recorded physical unit literals).  The package's own manifest
records, per query, `query_sha256` and, per proof, `proof_sha256`.

This script re-derives every query CNF from the base plus the recorded units,
checks both hashes, replays each proof with the trusted drat-trim and requires
`s VERIFIED`.  It also looks the package's cover row up in the frozen 113,179-row
ledger, so that the coverage statement is stated on the row and stratum the
certificates actually belong to.

    python3 replay_wave_a.py /path/to/repo [--limit N]
"""

import gzip
import hashlib
import json
import os
import subprocess
import sys
import zipfile

PKG = "results/wave-a-joint-case0-2026-11-27/package"
DRAT = ".ultramath/smx2ohdb1/m6/bin/drat-trim"
LEDGER = ("dist/k58-solver.zip", "k58-solver/k58/case-ledger.jsonl.gz")


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def file_sha256(p):
    with open(p, "rb") as f:
        return sha256(f.read())


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    limit = None
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    pkg = os.path.join(root, PKG)
    scratch = os.path.join(os.path.dirname(os.path.abspath(__file__)), "w")
    os.makedirs(scratch, exist_ok=True)
    man_path = os.path.join(pkg, "local-manifest.json")
    with open(man_path) as f:
        man = json.load(f)

    # base CNFs, keyed by local colour
    base = {}
    for c in (1, 2):
        p = os.path.join(pkg, "base", "local-branch-%d.cnf" % c)
        with open(p, "rb") as f:
            base[c] = f.read()

    recs = man["records"]
    by_colour = {1: {"pair": 0, "base": 0}, 2: {"pair": 0, "base": 0}}
    for r in recs:
        by_colour[r["local_color"]][r["kind"]] += 1

    results = []
    bad = []
    n = 0
    for r in recs:
        if r["kind"] != "pair" or "proof" not in r:
            continue
        n += 1
        if limit is not None and n > limit:
            break
        raw = base[r["local_color"]]
        body = raw.split(b"\n", 1)[1]
        nv, ncl = raw.split(b"\n", 1)[0].split()[2:4]
        units = r["units"]
        q = (b"p cnf %s %d\n" % (nv, int(ncl) + len(units)) + body
             + b"".join(b"%d 0\n" % x for x in units))
        qsha = sha256(q)
        qpath = os.path.join(scratch, "_query.cnf")
        with open(qpath, "wb") as f:
            f.write(q)
        ppath = os.path.join(pkg, r["proof"])
        psha = file_sha256(ppath)
        ok_hash = (qsha == r["query_sha256"] and psha == r["proof_sha256"])
        proc = subprocess.run([os.path.join(root, DRAT), qpath, ppath, "-i"],
                              capture_output=True, text=True)
        lines = [l.strip() for l in proc.stdout.splitlines()
                 if l.strip().startswith("s ")]
        verdict = lines[-1] if lines else "s NONE"
        ok = ok_hash and verdict == "s VERIFIED" and proc.returncode == 0
        results.append({"tag": r["tag"], "local_color": r["local_color"],
                        "units": units, "query_sha256": qsha,
                        "proof_sha256": psha, "hash_match": ok_hash,
                        "verdict": verdict, "exit": proc.returncode})
        if not ok:
            bad.append(r["tag"])
    os.remove(os.path.join(scratch, "_query.cnf"))

    # which cover row and stratum does this package belong to?
    with zipfile.ZipFile(os.path.join(root, LEDGER[0])) as z:
        rows = [json.loads(l) for l
                in gzip.decompress(z.read(LEDGER[1])).decode().splitlines()
                if l.strip()]
    row_id = "00032f347903758c89e2187f30f0e1c07aecb21bd27c149fb43aef0ccdb60f0d"
    row = next((x for x in rows if x["id"] == row_id), None)
    stratum = None
    if row is not None:
        f = row["family"]
        stratum = {"profile": f["profile"], "kinds": "".join(f["root_kinds"]),
                   "arm": f["arm"], "mark_position": f["mark_position"],
                   "marked_size": f["marked_size"], "marked_kind": f["marked_kind"],
                   "root_position": f["root_position"],
                   "ledger_status": row["status"]}

    out = {
        "package": PKG,
        "manifest_sha256": sha256(open(man_path, "rb").read()),
        "checker": DRAT,
        "checker_sha256": file_sha256(os.path.join(root, DRAT)),
        "base_sha256": {str(c): sha256(b) for c, b in base.items()},
        "records": {str(c): v for c, v in by_colour.items()},
        "replayed": len(results),
        "verified": len(results) - len(bad),
        "failures": bad,
        "cover_row": row_id,
        "cover_row_found": row is not None,
        "cover_row_stratum": stratum,
        "per_proof": results,
    }
    dest = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "wave_a_replay.json")
    with open(dest, "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print("manifest sha256      ", out["manifest_sha256"])
    print("checker sha256       ", out["checker_sha256"])
    print("base CNF sha256      ", out["base_sha256"])
    print("records              ", {c: v for c, v in by_colour.items()})
    print("replayed / verified  %d / %d" % (out["replayed"], out["verified"]))
    print("failures             ", bad)
    print("cover row            ", row_id,
          "found" if row is not None else "NOT FOUND")
    print("cover row stratum    ", stratum)
    print("wrote", dest)
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
