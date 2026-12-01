#!/usr/bin/env python3
"""Per-shape base size |Z17| and the Lemma-D thresholds it implies.

|Z17| = 1 + |A| + |C| + |D| because vertex 0 is a row unit at colour 1 for 17.
The k = 2 form `no_two_near_copy` gives |outside union| >= 19 - |Z17|;
the k = 3 form `lemmaD_three_58` gives >= 24 - |Z17| in a rainbow branch.
"""
import importlib.util
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
K_PATH = REPO / "results/k58-pin-node-closures-2026-11-30/code/k58m7.py"
ROW = REPO / "research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf"
spec = importlib.util.spec_from_file_location("k", K_PATH)
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)

nv, row = K.parse_cnf(ROW)
cases = K.case_list(row)
stats = Counter()
for shape, a, c, d in cases:
    stats[(shape, 1 + len(a) + len(c) + len(d))] += 1
out = []
for (shape, z), count in sorted(stats.items()):
    out.append({"shape": shape, "Z17_size": z, "cases": count,
                "k2_bound": 19 - z, "k3_bound": 24 - z,
                "candidates_k2": 58 - z - 3, "candidates_k3": 58 - z - 4})
print(json.dumps(out, indent=1))
(HERE / "shape-thresholds.json").write_text(json.dumps(out, indent=2) + "\n")
print("total cases", sum(stats.values()))
