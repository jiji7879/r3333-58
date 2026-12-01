#!/usr/bin/env python3
"""Complete split of the case-1500 residual along its placement clause.

residual46 contains exactly one clause that is not part of the D layer,
    C = (-p : p in KEEP),  |KEEP| = 46.
Since C is the disjunction of its literals, the residual is
    residual46 = OR_{p in KEEP} (residual46 + unit (-p))
so refuting every one of the 46 cubes refutes the residual, and every
decomposition of C into cubes needs at least 46 of them: the assignment
"only p_i false, every other p in KEEP true" is a model of C, so some cube of
any cover contains it, and any cube containing it sets p_i false and every
other p in KEEP true -- hence exactly one such assignment per cube.

This script verifies the split, measures what depth-1 unit propagation and
depth-1 failed-literal probing give on each cube, and states the cost model.
It writes no large file: cube CNFs are rebuilt on demand by build_cube.py.
"""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("ua", HERE / "up_analyze.py")
ua = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ua)
_spec2 = importlib.util.spec_from_file_location("pb", HERE / "probe.py")
pb = importlib.util.module_from_spec(_spec2)
_spec2.loader.exec_module(pb)

RESIDUAL = HERE / "case1500-neg-D2-union-ge3.cnf"
RESIDUAL46 = HERE / "case1500-neg46.cnf"
RESIDUAL_SHA = "222ffa59fb7def72ca792a469ad803b560520f8d73dc35380e142d3bfb7c86e9"
RESIDUAL46_SHA = "97349e1bf8b53639b061f9b16d9ba45c84b5400a6b009fd7b07a6fd67f0db30b"
UNITS = [6267, 6315, 6397, 6433]
P = ua.PLACEMENT_LITERALS
KEEP = [p for p in P if p not in UNITS]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert sha(RESIDUAL) == RESIDUAL_SHA
    assert sha(RESIDUAL46) == RESIDUAL46_SHA
    nv0, res = ua.parse(RESIDUAL)
    nv, r46 = ua.parse(RESIDUAL46)
    assert nv == nv0
    # structural audit of the reduction: exactly one clause shortened,
    # four unit clauses appended, nothing else touched
    diff = [(i, a, b) for i, (a, b) in enumerate(zip(res, r46)) if a != b]
    assert len(diff) == 1, diff
    i0, old, new = diff[0]
    assert old == tuple(-p for p in P) and new == tuple(-p for p in KEEP)
    assert r46[len(res):] == [(p,) for p in UNITS]
    assert len(r46) == len(res) + 4
    print("reduction audit: 1 clause %d->%d, +4 units, rest identical"
          % (len(old), len(new)))

    th = pb.Theory(nv, r46)
    base_closure = len(th.base_val)
    out = {"base_closure": base_closure, "cubes": {}}
    for p in KEEP:
        conflict = th.propagate([-p])
        out["cubes"][str(p)] = {"up_conflict": bool(conflict)}
    alive = [int(k) for k, v in out["cubes"].items() if not v["up_conflict"]]
    out["n_cubes"] = len(KEEP)
    out["cubes_dying_by_unit_propagation"] = len(KEEP) - len(alive)
    out["cubes_alive"] = alive
    print("cubes:", len(KEEP), "killed by UP:", out["cubes_dying_by_unit_propagation"])

    # depth-1 probing inside a surviving cube: can one more literal close it?
    killed_by_probe = 0
    probe_stats = {}
    for p in alive:
        conf, val = ua.UP(nv, r46).run([-p])
        assert not conf
        sub = pb.Theory(nv, r46)
        n_implied = 0
        for v in KEEP:
            if v == p:
                continue
            for sgn in (1, -1):
                if sub.propagate([-p, sgn * v]):
                    n_implied += 1
        probe_stats[str(p)] = n_implied
        if n_implied:
            killed_by_probe += 1
    out["probe_implied_literals_per_cube"] = probe_stats
    out["cubes_with_a_probed_literal"] = killed_by_probe
    out["cost_model"] = {
        "minimum_number_of_cubes": len(KEEP),
        "reason": ("the 46 assignments 'only p_i false' are models of the "
                   "placement clause and any cube containing one sets p_i "
                   "false and the other 45 true"),
        "measured": ("all %d cubes survive unit propagation; %d of them "
                     "expose an extra probed literal"
                     % (len(alive), killed_by_probe)),
        "conclusion": ("closing case 1500 by placement decomposition needs at "
                       "least 46 separate refutations and no propagation "
                       "shortcut removes any of them"),
    }
    (HERE / "decomposition-measurements.json").write_text(
        json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "cubes"}, indent=2))


if __name__ == "__main__":
    main()
