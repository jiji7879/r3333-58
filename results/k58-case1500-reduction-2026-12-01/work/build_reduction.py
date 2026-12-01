#!/usr/bin/env python3
"""Build and certify the exact case-1500 residual reduction.

Fact (unit propagation only): for p in RUP_FORCED = {6267, 6315, 6397, 6433},
    base + (-p)   propagates to a conflict,
and base is a clause subset of the residual, so the same holds there.  Hence
each p is a RUP consequence of the residual and may be added as a unit lemma.

Consequences that are certified here:
  1. the sole non-D clause of the residual, not-P = (-p_1 v ... v -p_50), is
     logically equivalent to its 46-literal shortening over the other
     literals, given the four units.  One direction (the shortening is RUP)
     is checked by drat-trim; the other direction is trivial because a
     shortened clause implies the longer one.
  2. therefore residual  and  residual46 = residual + 4 units + shortened
     not-P  are equisatisfiable, with residual46 strictly stronger.

Everything written is hash-recorded.  Nothing here is a new exclusion.
"""
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE.parent / "bin"
_spec = importlib.util.spec_from_file_location("ua", HERE / "up_analyze.py")
ua = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ua)

RESIDUAL = HERE / "case1500-neg-D2-union-ge3.cnf"
RESIDUAL_SHA = "222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9"
RUP_FORCED = [6267, 6315, 6397, 6433]
P = ua.PLACEMENT_LITERALS


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_cnf(path, nv, clauses):
    with open(path, "w") as fh:
        fh.write(f"p cnf {nv} {len(clauses)}\n")
        for c in clauses:
            fh.write(" ".join(map(str, c)) + " 0\n")


def main():
    assert sha(RESIDUAL) == RESIDUAL_SHA
    nv, clauses = ua.parse(RESIDUAL)
    old_negp = tuple(-p for p in P)
    idx = [i for i, c in enumerate(clauses) if c == old_negp]
    assert len(idx) == 1, idx
    i = idx[0]
    assert all(p not in RUP_FORCED for p in P) is False
    keep = [p for p in P if p not in RUP_FORCED]
    new_negp = tuple(-p for p in keep)
    assert len(keep) == 46

    # --- 1. independent unit-propagation certificates for the four units ----
    upcert = {}
    for p in RUP_FORCED:
        conf, val = ua.UP(nv, clauses).run([-p])
        assert conf, p
        upcert[p] = {"assigned_before_conflict": sum(1 for x in val if x != 0),
                     "rup": True}
    print("UP certificates:", json.dumps(upcert))

    # --- 2. residual46: units + shortened not-P, D layer byte-identical -----
    newclauses = list(clauses)
    newclauses[i] = new_negp
    newclauses += [(p,) for p in RUP_FORCED]
    out46 = HERE / "case1500-neg46.cnf"
    write_cnf(out46, nv, newclauses)
    nv2, back = ua.parse(out46)
    assert nv2 == nv and back == newclauses

    # --- 3. the lemma file: 4 units, then the shortened clause -------------
    lemmas = HERE / "case1500-neg46-lemmas.drat"
    with open(lemmas, "w") as fh:
        for p in RUP_FORCED:
            fh.write(f"{p} 0\n")
        fh.write(" ".join(map(str, new_negp)) + " 0\n")

    # --- 4. replay the lemma file against the ORIGINAL residual ------------
    log = HERE.parent / "logs" / "drat-trim-neg46-lemmas.log"
    proc = subprocess.run(
        [str(BIN / "drat-trim"), str(RESIDUAL), str(lemmas), "-U", "-W", "-I"],
        capture_output=True, text=True)
    log.write_text(proc.stdout + proc.stderr)
    print("drat-trim rc=", proc.returncode)
    print(proc.stdout[-3000:])
    print(proc.stderr[-2000:])

    record = {
        "residual": {"path": str(RESIDUAL.name), "sha256": RESIDUAL_SHA,
                     "variables": nv, "clauses": len(clauses)},
        "rup_forced_placement_literals": RUP_FORCED,
        "up_certificates": upcert,
        "not_p_width": {"before": len(old_negp), "after": len(new_negp)},
        "residual46": {"path": out46.name, "sha256": sha(out46),
                       "variables": nv, "clauses": len(newclauses),
                       "added_unit_clauses": 4,
                       "changed_clause_index": i},
        "lemma_file": {"path": lemmas.name, "sha256": sha(lemmas),
                       "lemmas": 5},
        "drat_trim": {"flags": "-U -W -I", "returncode": proc.returncode,
                      "log": str(log.name)},
        "equisatisfiability": (
            "residual46 implies residual because the only changed clause was "
            "shortened (a shortened clause implies the longer one) and units "
            "were added; residual implies residual46 because the four units "
            "are RUP and the shortened clause is RUP once they are present."),
        "scope": "case 1500 negative branch only; no new exclusion",
    }
    (HERE / "reduction-record.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
