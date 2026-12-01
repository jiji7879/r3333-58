"""D2 reproducer: cached non-terminal receipt promoted to terminal answer.

Runs the *shipped* controller module `conquer.py` from the K58_wall_campaign
bundle unmodified, on the live-0 parent, with a pre-seeded
`parent/receipt.json` whose status is the unrecognised string
`VERIFIED_UNSAT_BY_COVER` and which names no proof and no model.

Only two globals are rebound: `campaign_solver.HERE` / `cover_proofs.HERE`,
because the extracted bundle's compiled helper binaries (`tools/relabel`,
`tools/drat-trim`) ship without the executable bit set.  The bytes are the
identity: see sha256sum in the driver log.

usage: python3 d2_repro.py <bundle-dir> <work-dir> <tools-parent-dir> <seconds> [controller-dir]
"""
import json
import sys
from pathlib import Path

bundle, work, tools_parent, seconds = (Path(sys.argv[1]), Path(sys.argv[2]),
                                       Path(sys.argv[3]), float(sys.argv[4]))
controller = Path(sys.argv[5]) if len(sys.argv) > 5 else bundle
sys.path.insert(0, str(controller))
sys.path.insert(1, str(bundle))

import campaign_solver                                        # noqa: E402
import cover_proofs                                           # noqa: E402

campaign_solver.HERE = tools_parent
cover_proofs.HERE = tools_parent

import conquer                                                # noqa: E402

# Optional: seed the receipt with the real per-branch identity fields so that a
# guarded controller's identity checks pass and the only remaining check is the
# status whitelist.  Without this flag the fixture is byte-for-byte the audit's.
if len(sys.argv) > 6 and sys.argv[6] == "seedmeta":
    from campaign_solver import live_at, strengthened
    rid, pair = live_at(0)
    _, meta = strengthened(rid, pair)
    receipt = json.loads((work / "parent" / "receipt.json").read_bytes())
    receipt.update(base_sha=meta["base_sha"], color=meta["color"])
    (work / "parent" / "receipt.json").write_text(json.dumps(receipt, sort_keys=True) + "\n")
    print("seeded receipt (with real identity):", (work / "parent" / "receipt.json").read_text().strip())

print("controller:", conquer.__file__)
print("seeded receipt:", (work / "parent" / "receipt.json").read_text().strip())
answer = conquer.conquer(0, seconds, work, "parent")
print("returned status:", answer["status"])
print("children:", answer["children"])
print("root keys:", sorted(answer["root"]))
print("answer.json:", (work / "answer.json").read_text().strip())
print("ANSWER_STATUS", json.dumps({"status": answer["status"]}))
