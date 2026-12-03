#!/usr/bin/env python3
"""Reproducible coverage accounting for the reported "39 of 41 excluded root families".

Read-only audit.  Nothing here asserts a new mathematical result: the script
recomputes, from four independent artifacts in the repository, what the tree can
and cannot support for the claim that 39 of 41 root families of the K58
perfect-balance branch are excluded.

Inputs (hash-bound; sha256 printed and compared where the artifact records one):

  1. dist/k58-solver.zip :: k58-solver/k58/case-ledger.jsonl.gz
     the frozen 113,179-row ledger.  Its sha256 must equal the
     `ledger_sha256` recorded in release/2026-11-21-checkpoint/manifest.json.
  2. release/2026-11-21-checkpoint/cases.jsonl.gz
     per-row status at the 2026-11-21 checkpoint.
  3. results/k58-release-2026-11-28/README.md
     per-profile CERTIFIED / OPEN table of the current release.
  4. lean/K58/Plans.lean
     the 41 (profile, root-kinds) strata as machine-checked data.

Output: coverage.json and the table printed on stdout.  Run from anywhere:

    python3 audit39.py /path/to/repo
"""

import gzip
import hashlib
import json
import os
import re
import sys
import zipfile

ZIP_MEMBER = "k58-solver/k58/case-ledger.jsonl.gz"
REL = "release/2026-11-21-checkpoint"
STATUS_DOC = "results/k58-release-2026-11-28/README.md"
PLANS = "lean/K58/Plans.lean"
TICKETPIN = "results/pb-balance-2026-11-24/ticketpin29.tsv"

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print("FAIL " + msg)
    return cond


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def read_bytes(root, rel):
    with open(os.path.join(root, rel), "rb") as f:
        return f.read()


def parse_plans(text):
    """The 41 `Plan` records of lean/K58/Plans.lean."""
    out = []
    pat = re.compile(
        r"\{ prof := \[([0-9, ]+)\], kinds := \"([^\"]+)\", t := \[([0-9, ]+)\] \}")
    for m in pat.finditer(text):
        prof = tuple(int(x) for x in m.group(1).split(","))
        t = tuple(int(x) for x in m.group(3).split(","))
        out.append((prof, m.group(2), t))
    return out


def parse_status_doc(text):
    """The per-profile CERTIFIED / OPEN table of the 2026-11-28 release."""
    tab = {}
    pat = re.compile(r"^\| ([\d,]+) \| \*{0,2}([\d,]+)\*{0,2} \| \*{0,2}([\d,]+)\*{0,2} \|$")
    for line in text.splitlines():
        m = pat.match(line.strip())
        if m:
            prof = tuple(int(x) for x in m.group(1).split(","))
            tab[prof] = (int(m.group(2).replace(",", "")), int(m.group(3).replace(",", "")))
    return tab


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    out = {"inputs": {}, "checks": {}, "strata": [], "in_tree_proofs": {}}

    # ---- 1. ledger out of the shipped solver zip -------------------------
    zpath = os.path.join(root, "dist/k58-solver.zip")
    with open(zpath, "rb") as f:
        zbytes = f.read()
    with zipfile.ZipFile(zpath) as z:
        ledger_bytes = z.read(ZIP_MEMBER)
    out["inputs"]["dist/k58-solver.zip"] = sha256(zbytes)
    out["inputs"][ZIP_MEMBER] = sha256(ledger_bytes)
    manifest = json.loads(read_bytes(root, REL + "/manifest.json"))
    out["inputs"][REL + "/manifest.json"] = sha256(
        read_bytes(root, REL + "/manifest.json"))
    check(manifest["ledger_sha256"] == sha256(ledger_bytes),
          "ledger sha256 != manifest ledger_sha256")

    rows = [json.loads(l) for l
            in gzip.decompress(ledger_bytes).decode().splitlines() if l.strip()]
    check(len(rows) == 113179, "ledger row count %d != 113179" % len(rows))

    # ---- 2. 2026-11-21 checkpoint statuses, keyed by row id --------------
    cases_bytes = read_bytes(root, REL + "/cases.jsonl.gz")
    out["inputs"][REL + "/cases.jsonl.gz"] = sha256(cases_bytes)
    cases = {}
    for line in gzip.decompress(cases_bytes).decode().splitlines():
        if line.strip():
            c = json.loads(line)
            cases[c["id"]] = c
    cov = json.loads(read_bytes(root, REL + "/coverage.json"))
    check(len(cases) == len(rows), "checkpoint cases %d != ledger rows %d"
          % (len(cases), len(rows)))
    count_1121 = {}
    for c in cases.values():
        count_1121[c["status"]] = count_1121.get(c["status"], 0) + 1
    check(count_1121 == cov["counts"],
          "checkpoint counts %s != coverage.json %s" % (count_1121, cov["counts"]))
    bad = [r["id"] for r in rows if cases[r["id"]].get("prior_status") != r["status"]]
    check(not bad, "ledger status != checkpoint prior_status for %d rows"
          % len(bad))

    # ---- 3. current per-profile status ----------------------------------
    doc_bytes = read_bytes(root, STATUS_DOC)
    out["inputs"][STATUS_DOC] = sha256(doc_bytes)
    prof_status = parse_status_doc(doc_bytes.decode())
    check(len(prof_status) == 11, "status table has %d profiles" % len(prof_status))
    check(re.search(r"d34e8b27689d", doc_bytes.decode()) is not None,
          "release note does not cite ledger d34e8b27689d")
    check(sum(v[0] + v[1] for v in prof_status.values()) == 113179,
          "status table does not sum to 113179")

    # ---- 4. the 41 plans ------------------------------------------------
    plans_bytes = read_bytes(root, PLANS)
    out["inputs"][PLANS] = sha256(plans_bytes)
    plans = parse_plans(plans_bytes.decode())
    check(len(plans) == 41, "Plans.lean parsed %d plans" % len(plans))
    check(len({(p, k) for p, k, _ in plans}) == 41, "plans not distinct")

    # ---- stratum table --------------------------------------------------
    st = {}
    for r in rows:
        f = r["family"]
        key = (tuple(f["profile"]), "".join(f["root_kinds"]))
        e = st.setdefault(key, {"rows": 0, "ledger": {}, "checkpoint": {}})
        e["rows"] += 1
        e["ledger"][r["status"]] = e["ledger"].get(r["status"], 0) + 1
        s = cases[r["id"]]["status"]
        e["checkpoint"][s] = e["checkpoint"].get(s, 0) + 1

    check(len(st) == 41, "ledger has %d strata, not 41" % len(st))
    check(set(st) == {(p, k) for p, k, _ in plans},
          "ledger stratum set != Plans.lean stratum set")
    check(sum(e["rows"] for e in st.values()) == 113179, "strata rows do not sum")

    # per-profile reconciliation against the release table
    per_prof = {}
    for (prof, _k), e in st.items():
        per_prof[prof] = per_prof.get(prof, 0) + e["rows"]
    for prof, n in per_prof.items():
        cert, op = prof_status[prof]
        check(cert + op == n, "profile %s: table %d+%d != ledger %d"
              % (prof, cert, op, n))

    EXCL = ("PROFILE_EXCLUSION", "TEMPLATE_EXCLUSION")
    for prof, kinds, t in plans:
        e = st[(prof, kinds)]
        op = prof_status[prof][1]
        excl = sum(e["ledger"].get(s, 0) for s in EXCL)
        if op > 0:
            kind, cur_open = "OPEN", e["rows"]
        elif excl == e["rows"]:
            kind, cur_open = "CLOSED-ledger-exclusion", 0
        else:
            kind, cur_open = "CLOSED-replay", 0
        out["strata"].append({
            "profile": list(prof), "kinds": kinds, "t": list(t),
            "rows": e["rows"], "ledger_status": e["ledger"],
            "checkpoint_1121": e["checkpoint"], "open_1128": cur_open,
            "class": kind,
        })

    # for wall profiles the open count must equal the profile row total
    for prof, n in per_prof.items():
        if prof_status[prof][1] > 0:
            check(prof_status[prof][1] == n,
                  "wall profile %s: open %d != rows %d"
                  % (prof, prof_status[prof][1], n))

    closed = [s for s in out["strata"] if s["class"].startswith("CLOSED")]
    opened = [s for s in out["strata"] if s["class"] == "OPEN"]
    out["checks"]["strata_total"] = len(out["strata"])
    out["checks"]["closed"] = len(closed)
    out["checks"]["closed_replay"] = sum(
        1 for s in closed if s["class"] == "CLOSED-replay")
    out["checks"]["closed_ledger_exclusion"] = sum(
        1 for s in closed if s["class"] == "CLOSED-ledger-exclusion")
    out["checks"]["open"] = len(opened)
    out["checks"]["open_rows"] = sum(s["rows"] for s in opened)

    # ---- the two residual families --------------------------------------
    residual = [s for s in out["strata"] if s["profile"] == [15, 14, 14, 14]]
    check(len(residual) == 2, "residual (15,14,14,14) strata: %d" % len(residual))
    check(sum(s["rows"] for s in residual) == 381,
          "residual rows %d != 381" % sum(s["rows"] for s in residual))
    check(prof_status[(15, 14, 14, 14)][1] == 381,
          "release OPEN for (15,14,14,14) != 381")
    out["checks"]["residual"] = [
        {"kinds": s["kinds"], "t": s["t"], "rows": s["rows"]} for s in residual]
    non_residual_open = [s for s in opened
                         if s["profile"] != [15, 14, 14, 14]]
    out["checks"]["non_residual_open_strata"] = len(non_residual_open)
    out["checks"]["non_residual_open_rows"] = sum(s["rows"] for s in non_residual_open)
    check(len(closed) + len(residual) + len(non_residual_open) == 41,
          "stratum partition does not close")
    check(39 - len(closed) == len(non_residual_open),
          "39-claim gap %d != non-residual open strata %d"
          % (39 - len(closed), len(non_residual_open)))

    # ---- in-tree certificate inventory ----------------------------------
    named = {}
    for r in rows:
        ev = r.get("evidence")
        if ev and ev.endswith(".drat"):
            named.setdefault(ev.split("/")[0], []).append(r["id"])
    present = {}
    for d, ids in sorted(named.items()):
        present[d] = {"ledger_rows": len(ids),
                      "directory_in_tree": os.path.isdir(os.path.join(root, d))}
    out["in_tree_proofs"]["ledger_named_dirs"] = present
    check(all(not v["directory_in_tree"] for v in present.values()),
          "a ledger evidence directory exists in the tree")
    out["in_tree_proofs"]["ledger_named_rows"] = sum(len(v) for v in named.values())

    # (b) the 29 ticket-pin rows: hash receipts, and where they sit
    tp = []
    raw = read_bytes(root, TICKETPIN)
    out["inputs"][TICKETPIN] = sha256(raw)
    lines = raw.decode().splitlines()
    hdr = lines[0].split("\t")
    for line in lines[1:]:
        if line.strip():
            tp.append(dict(zip(hdr, line.split("\t"))))
    check(len(tp) == 29, "ticketpin29 has %d rows" % len(tp))
    by_id = {r["id"]: r for r in rows}
    tp_prof = {}
    for r in tp:
        f = by_id[r["id"]]["family"]
        tp_prof[tuple(f["profile"])] = tp_prof.get(tuple(f["profile"]), 0) + 1
    check(set(tp_prof) == {(15, 14, 14, 14)},
          "ticket-pin rows outside the (15,14,14,14) profiles: %s" % tp_prof)
    check(all(r["checker"] == "s VERIFIED" for r in tp),
          "a ticket-pin row is not recorded as s VERIFIED")
    hit = 0
    want = {r["proof_sha256"]: r["id"] for r in tp}
    sizes = {int(r["proof_bytes"]) for r in tp}
    for dirpath, _dirnames, filenames in os.walk(os.path.join(root, "results")):
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(p) not in sizes:
                    continue
            except OSError:
                continue
            if sha256(open(p, "rb").read()) in want:
                hit += 1
    out["in_tree_proofs"]["ticketpin"] = {
        "rows": len(tp), "profiles": {str(k): v for k, v in tp_prof.items()},
        "proof_bytes_present_under_results": hit}
    check(hit == 0, "%d ticket-pin proof files were found under results/" % hit)

    # ---- summary --------------------------------------------------------
    print()
    print("strata: %d  closed: %d (= %d replay + %d ledger-exclusion)  open: %d (%d rows)"
          % (len(out["strata"]), len(closed), out["checks"]["closed_replay"],
             out["checks"]["closed_ledger_exclusion"], len(opened),
             out["checks"]["open_rows"]))
    print("residual (15,14,14,14): " + ", ".join(
        "%s t=%s rows=%d" % (s["kinds"], s["t"], s["rows"]) for s in residual))
    print("39-claim gap: %d strata / %d rows of the open set are not the two residual families"
          % (len(non_residual_open), out["checks"]["non_residual_open_rows"]))
    print("ledger-named proof files present in tree: 0 of %d"
          % out["in_tree_proofs"]["ledger_named_rows"])
    print("ticket-pin proof bytes under results/: %d of 29"
          % out["in_tree_proofs"]["ticketpin"]["proof_bytes_present_under_results"])
    print()
    print("%-16s %-6s %8s %10s %10s  %s"
          % ("profile", "kinds", "rows", "cert1121", "open1128", "class"))
    for s in out["strata"]:
        print("%-16s %-6s %8d %10d %10d  %s"
              % (",".join(map(str, s["profile"])), s["kinds"], s["rows"],
                 s["checkpoint_1121"].get("CERTIFIED", 0), s["open_1128"],
                 s["class"]))
    print()
    if fails:
        print("AUDIT FAILED: %d check(s)" % len(fails))
        return 1
    print("AUDIT PASSED: all structural checks hold")
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "coverage.json"), "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print("wrote coverage.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
