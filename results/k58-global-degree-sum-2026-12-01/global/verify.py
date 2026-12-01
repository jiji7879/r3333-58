#!/usr/bin/env python3
"""Independent finite regressions and source/axiom audit for GlobalDegreeSum.

The colourings are finite support checks, not K58 models and not part of the
Lean proof. No parent formula or case ledger is used.
"""
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MODELS = ROOT / "results/k58-five-copies-2026-11-30/work"
EXPECTED_DECLARATIONS = [
    "lemmaD_degree_sum", "lemmaD_degree_sum_58",
    "nonc_degree_sum_fourteen", "nonc_union_fourteen",
    "nonc_intersection_add_card_le_degree_sum",
    "nonc_intersection_add_fourteen_le_degree_sum",
    "nonc_disjoint_of_degree_sum_eq_fourteen",
    "card_nonc_add_deg_58", "nonc_neighbour_degree_sum_58",
    "nonc_neighbour_intersection_degree_sum_58",
]

source = (HERE / "GlobalDegreeSum.lean").read_text()
assert "sorry" not in source and "native_decide" not in source
build = (HERE / "build.log").read_text()
assert "sorryAx" not in build and "error:" not in build
for name in EXPECTED_DECLARATIONS:
    pattern = (rf"'K58\.{name}' depends on axioms: "
               rf"\[propext, Classical\.choice, Quot\.sound\]")
    assert re.search(pattern, build), name
for name in re.findall(r"'K58\.([A-Za-z0-9_]+)' depends on axioms", build):
    assert name in EXPECTED_DECLARATIONS, name

summary = {"source_axiom_audit": "PASS: 10 declarations, permitted axioms only",
           "models": {}}
for filename, expected_n in (("model_40p.json", 40), ("model_41d.json", 41)):
    raw = (MODELS / filename).read_bytes()
    doc = json.loads(raw)
    n = doc["n"]
    assert n == expected_n
    edges = {tuple(sorted(edge)): colour for edge, colour in doc["colouring"]}
    assert len(edges) == n * (n - 1) // 2
    assert set(edges) == set(combinations(range(n), 2))
    assert set(edges.values()) <= set(range(4))
    for tri in combinations(range(n), 3):
        a, b, c = tri
        assert len({edges[a, b], edges[a, c], edges[b, c]}) > 1
    neighbours = {(v, colour): frozenset(
        w for w in range(n) if w != v and edges[tuple(sorted((v, w)))] == colour)
        for v in range(n) for colour in range(4)}

    pair_count = 0
    pair_min_slack = None
    for x, p in combinations(range(n), 2):
        for c in range(4):
            if edges[x, p] == c:
                continue
            lhs = len(neighbours[x, c] & neighbours[p, c]) + n
            rhs = 44 + len(neighbours[x, c]) + len(neighbours[p, c])
            assert lhs <= rhs, (filename, x, p, c, lhs, rhs)
            slack = rhs - lhs
            pair_min_slack = slack if pair_min_slack is None else min(pair_min_slack, slack)
            pair_count += 1
    assert pair_count == 3 * n * (n - 1) // 2

    family_count = 0
    family_min_slack = {k: None for k in (1, 2, 3)}
    for x in range(n):
        for c in range(4):
            for k in (1, 2, 3):
                for colours in combinations(tuple(d for d in range(4) if d != c), k):
                    for partners in product(*(sorted(neighbours[x, d]) for d in colours)):
                        lhs = n + 5 * k
                        rhs = 49 + len(neighbours[x, c]) + sum(
                            len(neighbours[p, c]) for p in partners)
                        assert lhs <= rhs, (filename, x, c, colours, partners, lhs, rhs)
                        slack = rhs - lhs
                        old = family_min_slack[k]
                        family_min_slack[k] = slack if old is None else min(old, slack)
                        family_count += 1
    summary["models"][filename] = {
        "n": n, "sha256": hashlib.sha256(raw).hexdigest(),
        "triangle_free_check": "PASS on every unordered triple",
        "nonc_intersection_pairs_checked": pair_count,
        "nonc_intersection_minimum_rhs_minus_lhs": pair_min_slack,
        "rainbow_family_degree_sums_checked": family_count,
        "family_minimum_rhs_minus_lhs_by_k": family_min_slack,
    }
    print(filename, json.dumps(summary["models"][filename], indent=2))

total = sum(entry["rainbow_family_degree_sums_checked"]
            for entry in summary["models"].values())
assert total == 400100, total
summary["total_rainbow_family_degree_sums_checked"] = total
summary["scope"] = "Finite regressions only; no K58 model, Lemma-L proof or parent exclusion."
(HERE / "small-models.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
print(f"PASS: {total} rainbow family inequalities and 4800 non-c intersection pairs")
print(summary["source_axiom_audit"])
