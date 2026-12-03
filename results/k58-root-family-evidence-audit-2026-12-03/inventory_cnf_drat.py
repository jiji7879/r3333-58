#!/usr/bin/env python3
"""Machine-generated inventory of in-tree CNF + DRAT, and whether it is bound to a
frozen cover row.

Walks `results/` and `research/` of the repository, records every `.drat`, every
`.cnf`/`.cnf.gz`, the co-located pairs (same basename), and for each top-level
package that contains a pair, scans the package's text manifests for a 64-hex
token that is an id of the frozen 113,179-row ledger.  Writes `inventory.json`.

    python3 inventory_cnf_drat.py /path/to/repo
"""

import gzip
import hashlib
import json
import os
import re
import sys
import zipfile

LEDGER = ("dist/k58-solver.zip", "k58-solver/k58/case-ledger.jsonl.gz")
HEX64 = re.compile(r"\b[0-9a-f]{64}\b")
TEXT_EXT = (".json", ".md", ".txt", ".tsv", ".log", ".jsonl", ".sha256", ".sums",
            ".sha")


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    with zipfile.ZipFile(os.path.join(root, LEDGER[0])) as z:
        ids = {json.loads(l)["id"] for l
               in gzip.decompress(z.read(LEDGER[1])).decode().splitlines()
               if l.strip()}

    drat, cnf, pairs = [], [], []
    for base in ("results", "research"):
        for dirpath, _dn, fns in os.walk(os.path.join(root, base)):
            for fn in fns:
                p = os.path.join(dirpath, fn)
                rel = os.path.relpath(p, root)
                if fn.endswith(".drat"):
                    drat.append(rel)
                    stem = p[:-5]
                    for ext in (".cnf", ".cnf.gz"):
                        if os.path.exists(stem + ext):
                            pairs.append((os.path.relpath(stem + ext, root), rel))
                elif fn.endswith(".cnf") or fn.endswith(".cnf.gz"):
                    cnf.append(rel)

    # group co-located pairs by top-level package directory
    groups = {}
    for c, d in pairs:
        key = "/".join(c.split("/")[:2])
        groups.setdefault(key, {"pairs": 0, "ledger_rows": set()})["pairs"] += 1
    # which package manifests name a frozen cover row?
    for key, g in groups.items():
        gdir = os.path.join(root, key)
        found = set()
        for dirpath, _dn, fns in os.walk(gdir):
            for fn in fns:
                if not fn.endswith(TEXT_EXT):
                    continue
                try:
                    txt = open(os.path.join(dirpath, fn), "r", errors="ignore").read()
                except OSError:
                    continue
                for tok in HEX64.findall(txt):
                    if tok in ids:
                        found.add(tok)
        g["ledger_rows"] = sorted(found)

    # second pass: packages whose proofs live beside a *derived* query CNF
    derived = {}
    for base in ("results", "research"):
        for dirpath, _dn, fns in os.walk(os.path.join(root, base)):
            if os.path.basename(dirpath) != "pairs":
                continue
            mf = os.path.join(os.path.dirname(dirpath), "local-manifest.json")
            if not os.path.exists(mf):
                continue
            man = json.load(open(mf))
            nd = sum(1 for r in man["records"] if r["kind"] == "pair")
            nproof = sum(1 for r in man["records"]
                         if r["kind"] == "pair" and "proof" in r)
            key = "/".join(os.path.relpath(dirpath, root).split("/")[:2])
            rowids = set()
            for dp, _d, fs in os.walk(os.path.join(root, key)):
                for f2 in fs:
                    if not f2.endswith(TEXT_EXT):
                        continue
                    try:
                        txt = open(os.path.join(dp, f2), "r",
                                   errors="ignore").read()
                    except OSError:
                        continue
                    rowids |= {t for t in HEX64.findall(txt) if t in ids}
            rowids = sorted(rowids)
            derived[key] = {"pair_records": nd, "with_proof": nproof,
                            "manifest": os.path.relpath(mf, root),
                            "manifest_sha256": hashlib.sha256(
                                open(mf, "rb").read()).hexdigest(),
                            "ledger_rows": rowids}

    out = {
        "drat_files": len(drat), "cnf_files": len(cnf),
        "colocated_pairs": len(pairs),
        "packages_with_colocated_pairs": {k: {"pairs": v["pairs"],
                                              "ledger_rows": v["ledger_rows"]}
                                          for k, v in sorted(groups.items())},
        "packages_with_derived_query_cnf": derived,
        "derived_pairs_total": sum(v["with_proof"] for v in derived.values()),
        "ledger_rows_bound_by_derived_packages":
            sorted({r for v in derived.values() for r in v["ledger_rows"]}),
    }
    dest = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "inventory.json")
    with open(dest, "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print(json.dumps({k: v for k, v in out.items()
                      if k != "packages_with_colocated_pairs"}, indent=1))
    print("colocated packages:", len(groups))
    for k, v in sorted(groups.items()):
        print("  %-60s pairs=%3d ledger_rows=%d"
              % (k, v["pairs"], len(v["ledger_rows"])))
    print("wrote", dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
