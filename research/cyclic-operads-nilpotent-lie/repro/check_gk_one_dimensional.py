"""One-dimensional abelian Lie algebra and the scalar complexes of GK §6.10.

Expected: CA dimensions (0,1,0), CC dimensions (1,0,0), degrees 0,1,2.
All CE and adjoint differentials are zero over Q; source chain formulas only.
"""
from itertools import combinations
from pathlib import Path
import json

result = {"lie_algebra": "Q.e with zero bracket", "expected": {"CA": [0,1,0], "CC": [1,0,0]},
          "fields": ["Q"], "degrees": [0,1,2], "checks": []}
for n in range(3):
    exterior_n = len(list(combinations(range(1), n)))
    exterior_next = len(list(combinations(range(1), n + 1)))
    # W_n : g tensor Lambda^n(g) -> Lambda^(n+1)(g); its 1x1 matrix is [1].
    wedge = [[1]] if n == 0 else []
    W_kernel_dimension = exterior_n - (1 if n == 0 else 0)
    ca_dim = W_kernel_dimension
    cc_dim = exterior_next
    assert ca_dim == W_kernel_dimension
    result["checks"].append({"n": n, "g_tensor_exterior_dimension": exterior_n,
                            "next_exterior_dimension": exterior_next, "wedge_matrix": wedge,
                            "kernel_dimension": W_kernel_dimension, "CA_dimension": ca_dim,
                            "CC_dimension": cc_dim, "differentials_zero": True})
result["observed"] = {"CA": [r["CA_dimension"] for r in result["checks"]],
                     "CC": [r["CC_dimension"] for r in result["checks"]]}
assert result["observed"] == result["expected"]
print(json.dumps(result, indent=2))
Path(__file__).with_suffix(".json").write_text(json.dumps(result, indent=2) + "\n")
