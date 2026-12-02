#!/usr/bin/env python3
"""Read-only inventory for the six UPDATE_6 near-copy parent closures.

Searches ordinary paths and ZIP central directories under the repository. It does
not infer a certificate from a numeric match: every candidate is emitted for review.
"""
from pathlib import Path
import json
import re
import zipfile

REPO = Path(__file__).resolve().parents[3]
PARENTS = [1166, 10786, 18692, 18927, 63671, 111686]
TOKEN = re.compile(r"(?<!\d)(?:" + "|".join(map(str, PARENTS)) + r")(?!\d)")
NEAR = re.compile(r"(?:near_row|near-row|near-run|near_run|nearcopy|k58-near-copy|near_copy\.py)", re.I)
PROOF_SUFFIX = re.compile(r"(?:\.cnf|\.drat|\.lrat|\.rup|\.gz|\.xz|\.jsonl?|\.log|\.md)$", re.I)

paths = []
archives = []
unreadable = []
near_hits = []
zip_near_hits = []
parent_hits = []
zip_parent_hits = []
for p in REPO.rglob("*"):
    if ".git" in p.relative_to(REPO).parts:
        continue
    rel = p.relative_to(REPO).as_posix()
    if NEAR.search(rel):
        near_hits.append(rel)
    if p.is_file():
        paths.append(rel)
        if TOKEN.search(p.name) and PROOF_SUFFIX.search(p.name):
            parent_hits.append(rel)
        if p.suffix.lower() == ".zip":
            archives.append(rel)
            try:
                with zipfile.ZipFile(p) as z:
                    for name in z.namelist():
                        if NEAR.search(name):
                            zip_near_hits.append({"archive": rel, "member": name})
                        if TOKEN.search(Path(name).name) and PROOF_SUFFIX.search(name):
                            zip_parent_hits.append({"archive": rel, "member": name})
            except Exception as e:
                unreadable.append({"archive": rel, "error": f"{type(e).__name__}: {e}"})

out = {
    "scope": "all non-.git ordinary paths and ZIP central directories below repository root",
    "ordinary_files_scanned": len(paths),
    "zip_archives_scanned": len(archives),
    "zip_archives_unreadable": unreadable,
    "near_path_hits": near_hits,
    "near_zip_member_hits": zip_near_hits,
    "parent_numbered_proof_or_metadata_path_hits": parent_hits,
    "parent_numbered_proof_or_metadata_zip_member_hits": zip_parent_hits,
    "warning": "These are lexical candidates only. A numeric basename is not an F_x formula/proof identity.",
}
print(json.dumps(out, indent=2, sort_keys=True))
