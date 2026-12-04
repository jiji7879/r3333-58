"""Reusable verifier for the m5 lemmas (Lemma T, Theorem A/B, inequality (G)).

Usage:
    python3 transfer_check.py                # runs on the Z29 x 2 control graph
    python3 transfer_check.py graph.txt      # one line per vertex: space separated neighbours

It reports, for the given 58-vertex 15-regular triangle-free graph G:
  * the codegree histogram n_t, mean q, Q = q_max;
  * violations of Lemma T's partition sizes |H|=t, |A|=|B|=15-t, |P|=26+t;
  * violations of the per-pair convexity bound B(26+t,13t) <= sum_p C(s_p,2) <= (Q-2)C(t,2);
  * violations of s_p <= 4 for the exterior of every seven-pair (Theorem B(1));
  * violations of sum_{h<h'} q(h,h') >= 125 for every seven-pair (Theorem B(2));
  * the value of the summed inequality (G): sum_t c_t n_t (must be <= 0).
A graph satisfying all of these is *not* refuted by these lemmas; any violation means the
lemma statement or the graph is wrong.
"""
import sys
from itertools import combinations
from collections import Counter

def B(m, s):
    p, r = divmod(s, m)
    return (m-r)*(p*(p-1)//2) + r*((p+1)*p//2)

C = lambda t: t*(t-1)//2

def control_graph():
    P = 29
    QR = {(i*i) % P for i in range(1, P)}
    S = QR | {0}
    V = [(a, i) for i in range(2) for a in range(P)]
    adj = {v: set() for v in V}
    for (a, i) in V:
        for s in S:
            b = (a + s) % P if i == 0 else (a - s) % P
            adj[(a, i)].add((b, 1-i))
    return adj

def read_graph(path):
    adj = {}
    for i, line in enumerate(open(path)):
        adj[i] = set(int(x) for x in line.split())
    return adj

def check(adj, verbose=True):
    n = len(adj)
    deg = {v: len(adj[v]) for v in adj}
    assert all(d == 15 for d in deg.values()), f"not 15-regular: {set(deg.values())}"
    assert n == 58, f"n = {n}"
    # triangle-free
    tris = sum(1 for x in adj for y in adj[x] if y > x and (adj[x] & adj[y]))
    assert tris == 0, f"{tris} triangles"
    q = {}
    for x, y in combinations(adj, 2):
        q[(x, y)] = len(adj[x] & adj[y])
        if y in adj[x]:
            assert q[(x, y)] == 0
    nont = [k for k in q if k[1] not in adj[k[0]]]
    nt = Counter(q[k] for k in nont)
    Q = max(nt)
    print(f"n={n} 15-regular triangle-free;  nonadj pairs={len(nont)}  sum q={sum(q[k] for k in nont)}"
          f"  mean={sum(q[k] for k in nont)/len(nont)}  Q={Q}")
    print("  n_t:", dict(sorted(nt.items())))
    bad = Counter()
    sev = []
    for (u, v) in nont:
        t = q[(u, v)]
        H = adj[u] & adj[v]
        A = adj[u] - H; Bb = adj[v] - H
        P = set(adj) - {u, v} - H - A - Bb
        if not (len(H) == t and len(A) == 15-t and len(Bb) == 15-t and len(P) == 26+t):
            bad['partition'] += 1
        s = [len(adj[p] & H) for p in P]
        val = sum(a*(a-1)//2 for a in s)
        if val < B(26+t, 13*t):
            bad['convexity_lower'] += 1
        if val > (Q-2)*C(t):
            bad['markpair_upper'] += 1
        if t == 7:
            sev.append((u, v, val, max(s) if s else 0, 2 + val - sum(1 for x in s if x == 0)*0))
    print("  Lemma T violations:", dict(bad) if bad else "none")
    c = {t: B(26+t, 13*t) - (t-2)*C(t) for t in range(0, max(nt)+1)}
    G = sum(c.get(t, 0)*nt[t] for t in nt)
    print("  (G) value (must be <= 0):", G, " coeffs used:", {t: c[t] for t in sorted(nt)})
    if sev:
        if Q <= 7:
            print(f"  seven-pairs: {len(sev)};  check s_p<=4 (Theorem B(1), needs cap 7):",
                  "none violated" if all(mx <= 4 for (_, _, _, mx, _) in sev) else "VIOLATED")
        else:
            print(f"  seven-pairs: {len(sev)}; s_p<=4 not required (Q={Q}>7, triple bound is weaker)")
        print("  check sum_{{h<h'}} q >= 125 (i.e. sum C(s_p,2)+42 >= 125):",
              "none violated" if all(val + 42 >= 125 for (_, _, val, _, _) in sev)
              else "VIOLATED")
        print("  min/max over seven-pairs of sum C(s_p,2)+42:",
              min(val+42 for (_,_,val,_,_) in sev), max(val+42 for (_,_,val,_,_) in sev))
    return nt, Q

if __name__ == "__main__":
    adj = read_graph(sys.argv[1]) if len(sys.argv) > 1 else control_graph()
    check(adj)
