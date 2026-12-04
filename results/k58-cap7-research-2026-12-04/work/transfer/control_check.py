"""Check Lemma T(c) and the summed inequality (G) on the Z29 x 2 control graph.
Also verify the identity  sum_{u~v nonadj} sum_{h<h' in R(u)cap R(v)} (q(h,h')-2)
                       = sum_{pairs h<h'} (q(h,h')-2)*C(q(h,h'),2).
"""
from itertools import combinations
from collections import Counter

P = 29
QR = {(i*i) % P for i in range(1, P)}
S = QR | {0}
print("|S| =", len(S), "(S symmetric:", all((-s) % P in S for s in S), ")")

V = [(a, i) for i in range(2) for a in range(P)]
idx = {v: k for k, v in enumerate(V)}
n = len(V)
adj = [set() for _ in range(n)]
for (a, i) in V:
    for s in S:
        b = (a + s) % P if i == 0 else (a - s) % P
        adj[idx[(a, i)]].add(idx[(b, 1 - i)])
print("n =", n, "degrees:", set(len(a) for a in adj))

# triangle free?
tri = sum(1 for x, y in combinations(range(n), 2) if y in adj[x] and (adj[x] & adj[y]))
print("triangles:", tri)

q = {}
for x, y in combinations(range(n), 2):
    q[(x, y)] = len(adj[x] & adj[y])
nont = [k for k, v in q.items() if k[1] not in adj[k[0]]]
print("nonadjacent pairs:", len(nont), " sum q =", sum(q[k] for k in nont),
      " mean =", sum(q[k] for k in nont)/len(nont))
nt = Counter(q[k] for k in nont)
print("codegree distribution n_t:", dict(sorted(nt.items())))
print("max codegree over nonadjacent pairs:", max(nt))

def B(m, s):
    p, r = divmod(s, m)
    return (m-r)*(p*(p-1)//2) + r*((p+1)*p//2)

# identity check
lhs = 0
for k in nont:
    u, v = k
    H = adj[u] & adj[v]
    for h, hp in combinations(sorted(H), 2):
        lhs += q[(h, hp)] - 2
rhs = sum((t-2)*t*(t-1)//2*nt[t] for t in nt)
print("identity: sum over pairs of sum_{h<h' in H}(q-2) =", lhs, " vs sum_t (t-2)C(t,2)n_t =", rhs,
      "OK" if lhs == rhs else "MISMATCH")

# Lemma T(c) per pair and the summed inequality (G)
print("\nper-pair check of B(26+t,13t) <= sum C(s_p,2) (=LHS per pair):")
bad = 0
for k in nont:
    u, v = k
    H = adj[u] & adj[v]
    t = len(H)
    if t == 0: continue
    A = adj[u] - H; Bb = adj[v] - H
    Pset = set(range(n)) - {u, v} - H - A - Bb
    s = [len(adj[p] & H) for p in Pset]
    assert len(H) == t and len(A) == 15-t and len(Bb) == 15-t and len(Pset) == 26+t, (t, len(Pset))
    val = sum(a*(a-1)//2 for a in s)
    if val < B(26+t, 13*t): bad += 1
print("  violations of the per-pair convexity bound:", bad, "(must be 0)")

G = sum(B(26+t, 13*t)*nt[t] for t in nt) - sum((t-2)*t*(t-1)//2*nt[t] for t in nt)
print("\n(G): sum_t B(26+t,13t)n_t - sum_t (t-2)C(t,2)n_t =", G, " (<=0 required)")
for t in sorted(nt):
    print(f"   t={t}: n_t={nt[t]:5d}  B(26+t,13t)={B(26+t,13*t):4d}  (t-2)C(t,2)={(t-2)*t*(t-1)//2:4d}"
          f"  coeff c_t={B(26+t,13*t)-(t-2)*t*(t-1)//2}")
print("  G =", sum((B(26+t,13*t)-(t-2)*t*(t-1)//2)*nt[t] for t in nt))
