"""Finite, solver-free controls for compact_support.py (all 180 branch keys).

The positive controls construct an explicit physical placement and its unique
compact auxiliary valuation, then evaluate every generated clause.  Negative
controls are deliberately described as falsified valuations, not UNSAT claims.
Independent solver/brute-force acceptance remains m6's job.
"""
import collections
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ATTACH = os.environ.get("K58_PB_ATTACHMENTS", os.path.join(ROOT, "attachments", "see-what-you-can-qcx4"))
sys.path.insert(0, ATTACH)
sys.path.insert(0, HERE)
# Do not create bytecode in the read-only supplied-source directory.
sys.dont_write_bytecode = True
import pb58w
import compact_support as cs


def valid_valuation(f, meta):
    """Construct one canonical placement directly from cell candidate lists."""
    groups = {}
    for i, vs in meta["candidates"].items():
        groups.setdefault(vs, []).append(i)
    place = {meta["root"]: 0}
    for vs, positions in groups.items():
        for host, i in zip(vs, positions):
            place[i] = host
    assert len(place) == 15 and len(set(place.values())) == 15

    positive = set()
    a = meta["centre"]
    for v in place.values():
        positive.add(f.e(a, v, 0))
    M = cs.T15[meta["kind"]]
    pi = cs.PERMS[meta["palette"]]
    for i, j in ((i, j) for i in range(15) for j in range(i + 1, 15)):
        v, w = place[i], place[j]
        positive.add(f.e(v, w, pi[M[i][j]] + 1))
    for (v, i), lit in meta["y"].items():
        if place[i] == v:
            positive.add(lit)
    # The external cell pins used to prove the root-star half of equivalence.
    for ci, X in enumerate(meta["cells"]):
        for x in X:
            positive.add(f.e(0, x, ci))
    return place, positive


def falsified(clauses, positive):
    def true(lit):
        return (lit in positive) if lit > 0 else (-lit not in positive)
    return [i for i, clause in enumerate(clauses) if not any(map(true, clause))]


def main():
    start = time.monotonic()
    assert {k: tuple(map(tuple, m)) for k, m in pb58w.T15.items()} == cs.T15
    assert tuple(pb58w.PERMS) == cs.PERMS
    A = list(range(1, 16))
    cells = [A, list(range(16, 30)), list(range(30, 44)), list(range(44, 58))]
    receipts = []
    one = None
    for kind in "UT":
        for palette in range(6):
            for root in range(15):
                f = pb58w.F(58)
                meta = cs.add_fixed_witness(f, 2, cells, kind, palette, root)
                assert f.top - 4 * len(f.pairs) == 196
                assert len(f.cl) == 19362 == sum(cs.expected_counts()[k] for k in (
                    "mapped_to_red", "red_to_mapped", "host_at_most_one",
                    "position_at_least_one", "position_at_most_one",
                    "same_cell_gluing", "cross_cell_gluing"))
                place, positive = valid_valuation(f, meta)
                assert len({v for v in place.values()
                            if f.e(2, v, 0) in positive}) == 15
                assert cs.decode(meta, positive) == tuple(place[i] for i in range(15))
                bad = falsified(f.cl, positive)
                assert not bad, (kind, palette, root, bad[:5])
                if one is None:
                    one = (f, meta, place, positive)
                receipts.append((kind, palette, root, len(f.cl), len(place)))

    f, meta, place, positive = one
    M = cs.T15[meta["kind"]]
    pi = cs.PERMS[meta["palette"]]
    # Change one physical internal colour: the correct literal is now false and
    # its gluing clause is falsified.  This is not a claim about other aux values.
    i, j = next((i, j) for i in range(15) for j in range(i + 1, 15)
                if meta["root"] not in (i, j))
    v, w = place[i], place[j]
    right = pi[M[i][j]] + 1
    wrong_colour = set(positive)
    wrong_colour.discard(f.e(v, w, right))
    bad_colour = falsified(f.cl, wrong_colour)
    assert bad_colour
    # Map one position to a second, already used host.  Keep its old y true as a
    # deliberate extra mapping so a host-at-most-one binary clause must fail.
    used_hosts = set(place.values())
    same_group = [(v0, i0) for (v0, i0) in meta["y"]
                  if place[i0] != v0 and v0 in used_hosts]
    assert same_group
    v0, i0 = same_group[0]
    duplicate = set(positive)
    duplicate.add(meta["y"][v0, i0])
    bad_duplicate = falsified(f.cl, duplicate)
    assert bad_duplicate
    # Delete the centre's red edge at one mapped host without changing y.
    missing_red = set(positive)
    missing_red.discard(f.e(2, place[next(i for i in place if i != meta["root"])], 0))
    bad_red = falsified(f.cl, missing_red)
    assert bad_red

    widths = collections.Counter(map(len, f.cl))
    assert widths == {2: 1834, 3: 17472, 5: 14, 6: 28, 14: 14}
    out = {
        "status": "PASS",
        "template_identity": "U/T matrices and six palettes byte-equal to pb58w in memory",
        "positive_branch_keys": len(receipts),
        "positive_keys_exact_cover": {"kinds": 2, "palettes": 6, "roots": 15},
        "aux_vars_per_branch": 196,
        "clauses_per_branch": 19362,
        "clause_widths": dict(sorted(widths.items())),
        "arithmetic": cs.expected_counts(),
        "falsified_valuation_controls": {
            "wrong_internal_colour_clauses": len(bad_colour),
            "duplicate_host_clauses": len(bad_duplicate),
            "missing_red_edge_clauses": len(bad_red),
        },
        "not_a_solver_verdict": True,
        "wall_seconds": round(time.monotonic() - start, 3),
    }
    path = os.path.join(HERE, "controls-receipt.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
