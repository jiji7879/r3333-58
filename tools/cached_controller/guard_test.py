"""Guard test: a cached receipt must never fabricate a terminal verdict.

The invariant under test (D2, wall-983774 finding 1):

    A cache hit may only be returned when its status is one of the direct
    solver statuses {OPEN, VERIFIED_SAT, VERIFIED_UNSAT}, and a terminal
    status must be re-validated (proof replay / model check) on every reuse.
    An unrecognised status must be a refusal, never a result.

Only imports are adapted to the caller's bundle path; no test touches the
repo, the bundle, or any evidence directory.  Synthetic CNF, synthetic
receipt, no solver needed for the two cache-hit cases.

usage:
  python3 guard_test.py --bundle <K58_wall_campaign> --controller <dir with conquer.py>
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

CNF = b"p cnf 3 2\n1 2 0\n-1 3 0\n"     # trivially SAT, 3 vars
META = {"cube": [], "base_sha": "0" * 64, "color": 0}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load(controller, bundle, tools_parent):
    sys.path.insert(0, str(controller))
    sys.path.insert(1, str(bundle))
    import campaign_solver
    import cover_proofs
    campaign_solver.HERE = tools_parent      # bundle tools ship mode 0644
    cover_proofs.HERE = tools_parent
    import conquer
    assert Path(conquer.__file__).resolve().parent == Path(controller).resolve(), \
        f"imported {conquer.__file__}, not the controller under test"
    return conquer


def seed(work, **fields):
    work.mkdir(parents=True, exist_ok=True)
    receipt = dict(query=sha(CNF), base_sha=META["base_sha"], color=META["color"],
                   backend="cadical", **fields)
    (work / "receipt.json").write_text(json.dumps(receipt, sort_keys=True) + "\n")
    return receipt


def run_case(conquer, name, receipt_fields, seconds, expect):
    work = Path("work") / name
    seed(work, **receipt_fields)
    try:
        got = conquer.run(CNF, dict(META), seconds, work, "cadical")
        outcome = ("returned", got.get("status"), sorted(got))
    except Exception as exc:                      # refusal is the safe branch
        outcome = ("raised", type(exc).__name__, str(exc)[:120])
    ok = (outcome[0] == "returned" and outcome[1] == expect) if expect != "REFUSED" \
        else (outcome[0] == "raised")
    print(f"{'PASS' if ok else 'FAIL'}  {name:34s} expect={expect!r:26s} got={outcome}")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", type=Path, required=True)
    ap.add_argument("--controller", type=Path, required=True)
    ap.add_argument("--tools-parent", type=Path, default=Path(__file__).resolve().parent)
    a = ap.parse_args()
    conquer = load(a.controller, a.bundle, a.tools_parent)
    print("controller under test:", conquer.__file__,
          sha(Path(conquer.__file__).read_bytes())[:16])
    results = [
        # The defect: unrecognised status, sufficient cached seconds, no proof.
        run_case(conquer, "unrecognised-status-cache-hit",
                 dict(status="VERIFIED_UNSAT_BY_COVER", seconds=5.0), 1.0, "REFUSED"),
        # A non-terminal cache hit stays non-terminal.
        run_case(conquer, "open-cache-hit",
                 dict(status="OPEN", seconds=5.0), 1.0, "OPEN"),
        # Insufficient cached budget: no reuse; a real (tiny) solve happens.
        run_case(conquer, "open-under-budget",
                 dict(status="OPEN", seconds=0.5), 1.0, "VERIFIED_SAT"),
        # A terminal claim whose proof blob is absent must refuse.
        run_case(conquer, "terminal-without-proof",
                 dict(status="VERIFIED_UNSAT", seconds=5.0,
                      proof={"query": sha(CNF), "proof": "0" * 64, "bytes": 1}),
                 1.0, "REFUSED"),
    ]
    print(f"\n{sum(results)}/{len(results)} cases behaved as required")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
