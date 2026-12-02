# Independent audit of the fixed-downstream witness bank

Scope: the construction currently in `../m5/compact_support.py`, read on 2026-12-02. This is a semantic audit only; no K58 solve was run.

## Exact comparison

Let the attached `F.witness(a,[0]+outer)` be specialized by a downstream branch that fixes template kind `k`, palette `pi`, and physical host `0` to template position `r`. Equivalently, add the old selector unit `sel[k,pi]` and old mapping unit `y[0,r]`. The old selector at-most-one clauses and root-host at-most-one/position-at-most-one clauses then force all competing selector and root-mapping variables false. The selector implications force `tc[i,j,c]` true precisely for `c=pi(T_k[i,j])`.

Assume exactly the attached physical preconditions:

- `E(a,0,red)` is pinned (for a centre in the root arm this is the same edge variable as the root-cell red unit `E(0,a,0)`);
- `outer` is the disjoint union of three pinned 14-vertex colour cells;
- the root/candidate set is `{0}+outer`, with 43 vertices;
- `k,pi,r` are branch data, not existentially dropped requirements.

For each nonroot template position `i`, root-star gluing and the old unit `y[0,r]` force its host into the cell with colour `1+pi(T_k[r,i])`. Conversely, a mapping variable in that cell has its old root-star gluing clause already satisfied by the cell unit. It is therefore exact to create mapping variables only for these 14 positions times 14 hosts and to omit the root-star gluing clauses as separate clauses.

## Projection and reconstruction

From an old satisfying valuation under the two branch units, restrict to the cell-compatible mapping variables. Injectivity, coverage, red incidence, and nonroot gluing are literal subclauses of the old bank after the fixed selector/`tc` simplification. This gives a satisfying valuation of the compact bank.

From a compact satisfying valuation, reconstruct the old valuation by setting the chosen selector and corresponding `tc` bits true, `y[0,r]` true, all omitted mapping variables false, and retaining the 196 compact variables. The reconstructed placement is `p_r=0` and `p_i=v` exactly when compact `y[v,i]` is true. Every position is mapped once, every host has at most one position, and the colour cells contain respectively 4,5,5 nonroot positions. Including host 0 gives 15 distinct hosts. Since mapped implies red and every red outer candidate is mapped, these are exactly the 15 red candidates including 0. Root-star edge colours follow from cell pins; every other template edge follows from the compact gluing clauses. Hence this is a satisfying valuation of the old bank under the branch units, and `decode` reconstructs its placement.

This establishes both directions of projection-equivalent satisfying valuations, not merely a clause-count heuristic.

## Independently derived counts

All 180 choices `(k,pi,r)` have the same counts because every U/T root has nonroot colour-class sizes 4,5,5:

- mapping variables: `14*14 = 196`;
- mapped-implies-red binaries: 196;
- red-implies-mapped clauses, one per outer host: 42;
- host at-most-one: `14*(C(4,2)+2*C(5,2)) = 364`;
- position coverage: 14;
- position at-most-one: `14*C(14,2) = 1,274`;
- nonroot same-cell gluing: `(C(4,2)+2*C(5,2))*14*13 = 4,732`;
- nonroot cross-cell gluing: `65*14*14 = 12,740`.

Total: **196 auxiliary variables and 19,362 clauses**. The corresponding old unbranched bank has 972 auxiliary variables and 589,295 clauses before branch-unit simplification. This is a large structural reduction for the *fixed downstream branch*, with the selector, template-colour variables, impossible mappings, and root-star clauses explicitly accounted for above.

## Scope restrictions

This does **not** canonicalize an arbitrary unbranched witness root to an arbitrary position. All required `(k,pi,r)` branches must be covered by a separately proved downstream partition. The bank for centre 2 says nothing by itself about centres 3..7. Replacing all six attached witnesses by this one bank would drop constraints and is not equivalence.

If a proposed pilot uses the base plus only this centre-2 witness, it is a **weaker monotone formula** than the same downstream case with all six attached witnesses: its UNSAT would transfer to the six-witness formula, but SAT/UNKNOWN gives no six-witness conclusion. That comparison must be stated in the pilot receipt and cannot be advertised as an encoding-equivalent six-witness speedup.
