#!/usr/bin/env python3
"""Certified RUP fixpoint on the case-1500 residual, with chain certificates.

Chain: case1500-neg-D2-union-ge3.cnf  --(4 RUP units + clause shortening)-->
       case1500-neg46.cnf  --(round 0)-->  ...  -->  case1500-neg40.cnf

Every lemma added in round r is RUP with respect to F_r, the formula at the
start of round r (a weaker premise than the formula it is finally used in, so
the chain is valid).  For each lemma we write the ground formula
        G = F_r + (negation of the lemma, as units)
and check that the single empty clause is RUP against G, i.e.
        drat-trim G "0" -U -W -I   reports  s VERIFIED.
For a unit lemma l that means G = F_r + (-l); for the clause shortening it
means G = F_r + (killed units) + (p for every p still in the clause).

Nothing here is an exclusion unless a formula is actually refuted.
"""
import hashlib
import importlib.util
import json
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN = HERE.parent / "bin"
LOGS = HERE.parent / "logs"
_spec = importlib.util.spec_from_file_location("ua", HERE / "up_analyze.py")
ua = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ua)
_spec2 = importlib.util.spec_from_file_location("pb", HERE / "probe.py")
pb = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(pb)

RESIDUAL = HERE / "case1500-neg-D2-union-ge3.cnf"
RESIDUAL_SHA = "222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9"
START = HERE / "case1500-neg46.cnf"
START_SHA = "97349e1bf8b53639b061f9b16d9ba45c84b5400a6b009fd7b07a6fd67f0db30b"
UNITS4 = [6267, 6315, 6397, 6433]
P = ua.PLACEMENT_LITERALS
KEEP0 = [p for p in P if p not in UNITS4]
MAXROUNDS = 8


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_cnf(path, nv, clauses):
    with open(path, "w") as fh:
        fh.write(f"p cnf {nv} {len(clauses)}\n")
        for c in clauses:
            fh.write(" ".join(map(str, c)) + " 0\n")


def certify(nv, formula, test_units, tag):
    """True iff formula + test_units is unit-refuted (checked two ways)."""
    g = list(formula) + [(u,) for u in test_units]
    cnf_path = HERE / "chain-checks" / f"{tag}.cnf"
    cnf_path.parent.mkdir(exist_ok=True)
    write_cnf(cnf_path, nv, g)
    proof = HERE / "chain-checks" / f"{tag}.proof"
    proof.write_text("0\n")
    conf, _ = ua.UP(nv, g).run()
    proc = subprocess.run(
        [str(BIN / "drat-trim"), str(cnf_path), str(proof), "-U", "-W", "-I"],
        capture_output=True, text=True)
    (LOGS / f"drat-trim-chain-{tag}.log").write_text(proc.stdout + proc.stderr)
    ok = conf and ("s VERIFIED" in proc.stdout)
    cnf_path.unlink()
    proof.unlink()
    return ok


def main():
    assert sha(RESIDUAL) == RESIDUAL_SHA
    assert sha(START) == START_SHA
    nv, clauses = ua.parse(START)
    keep = list(KEEP0)
    rounds = []
    t0 = time.time()
    for rnd in range(MAXROUNDS):
        th = pb.Theory(nv, clauses)
        closure = set(th.base_val)
        killed = [p for p in keep if p in closure]
        keep_after = [p for p in keep if p not in closure]
        fixed = set(abs(l) for l in closure)
        probed = []
        for v in range(1, nv + 1):
            if v in fixed:
                continue
            for sgn in (1, -1):
                if th.propagate([sgn * v]):
                    probed.append(-sgn * v)
                    break
        probed = [l for l in probed if abs(l) not in fixed]
        rec = {"round": rnd, "closure": len(closure),
               "keep_before": len(keep), "killed": killed,
               "probed": probed, "keep_after": len(keep_after),
               "clauses_before": len(clauses),
               "formula_sha_before": sha_of(nv, clauses)}
        rounds.append(rec)
        print(json.dumps({k: (len(v) if isinstance(v, list) else v)
                          for k, v in rec.items()}))
        if not killed and not probed:
            break
        # ---- rebuild the formula for round r+1 -------------------------------
        old = tuple(-p for p in keep)
        newclauses = [tuple(-p for p in keep_after) if c == old else c
                      for c in clauses]
        changed = sum(1 for a, b in zip(clauses, newclauses) if a != b)
        assert changed <= 1, changed
        newclauses += [(l,) for l in killed] + [(l,) for l in probed]
        # ---- chain certification against F_r --------------------------------
        rec["certified_units"] = 0
        for l in killed + probed:
            tag = f"r{rnd}-u{abs(l)}{'p' if l > 0 else 'n'}"
            assert certify(nv, clauses, [-l], tag), tag
            rec["certified_units"] += 1
        if changed == 1:
            tag = f"r{rnd}-shorten"
            assert certify(nv, clauses, killed + keep_after, tag), tag
            rec["shortening_certified"] = True
        print("  certified:", rec["certified_units"], "units",
              "shortening:", rec.get("shortening_certified"))
        clauses = newclauses
        keep = keep_after
        if not keep:
            break
    final_conf, _ = ua.UP(nv, clauses).run()
    out40 = HERE / "case1500-neg40.cnf"
    write_cnf(out40, nv, clauses)
    nv2, back = ua.parse(out40)
    assert nv2 == nv and back == clauses
    out = {
        "start": {"path": START.name, "sha256": START_SHA},
        "residual": {"path": RESIDUAL.name, "sha256": RESIDUAL_SHA,
                     "certificate": "rup-certificates.json (all RUP, drat-trim s VERIFIED)"},
        "rounds": rounds,
        "final": {"path": out40.name, "sha256": sha(out40),
                  "variables": nv, "clauses": len(clauses),
                  "placement_clause_width": len(keep),
                  "placement_keep": keep,
                  "refuted_by_propagation": bool(final_conf)},
        "start_placement_width": len(KEEP0),
        "placement_literals_eliminated": len(KEEP0) - len(keep),
        "max_proof_size": "each certificate is the empty clause against a "
                          "ground formula; no search involved",
        "seconds": round(time.time() - t0, 1),
        "scope": "no exclusion claimed unless refuted_by_propagation",
    }
    (HERE / "neg40-record.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rounds"}, indent=2))


def sha_of(nv, clauses):
    h = hashlib.sha256()
    h.update(f"p cnf {nv} {len(clauses)}\n".encode())
    for c in clauses:
        h.update((" ".join(map(str, c)) + " 0\n").encode())
    return h.hexdigest()


if __name__ == "__main__":
    main()
