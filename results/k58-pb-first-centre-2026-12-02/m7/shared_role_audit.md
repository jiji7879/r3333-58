# Independent semantic audit of m2's shared-role witness

Source read: `../m2/root_shared.py`, SHA256 `87e9a6d0400009780654388ded4f92d8c4928331769f1e56aea1022580579898`. This note proves the construction at the auxiliary-model level. It is not a solver result. Full-case byte identity and independent explicit-valuation controls are separate acceptance gates.

## 1. Local normalization

The twelve normalized states are

- U with root roles `{0,1,2}`;
- T with root roles `{0,1,2,4,5,6,7,9,12}`.

For any old witness of kind `k`, palette `pi` and placement `P`, choose an extended isomorphism `q` with

`T_k[q(i),q(j)] = pi(T_k[i,j])`,

then a colour-preserving automorphism `h` sending `q(root)` to its root-orbit representative. Set `N[h(q(i))] = P[i]`. The root host remains 0, the image/red support and every physical host edge are unchanged, and `N` is an identity-palette embedding at a normalized root role. This is a fresh auxiliary placement, not a global vertex move or colour permutation. Inverting the role permutation reconstructs `P`.

## 2. Shared variables and incidence

The new variables are twelve one-hot state selectors, one U-kind flag, and `42*15` shared `y[v,i]` variables for outside hosts only. The selected state's kind implies the U/T flag. Host 0 has no `y` variable: selected root role `R` represents its placement. Root-occupancy clauses forbid `y[v,R]` when `(k,R)` is selected. Position coverage includes all selectors having that root role, so exactly the other fourteen positions require outside hosts.

The old red incidence equivalence is retained literally on the 42 outside hosts: every `y[v,i]` implies red `(a,v)`, every red outside host has a role, every host has at most one role, and every nonroot position has exactly one host. Together with host 0 and root coverage, the decoded placement has 15 distinct hosts and is exactly the red candidate support.

The root-support clauses say that under state `(k,R)`, every red outside host `v` has a role `j != R` with

`T_k[R,j] + 1 = col(0,v)`.

Since mapped implies red, these roles describe every mapped outside host. No physical root edge is changed: these clauses use its already pinned colour.

## 3. Why union gluing is exact

For each position pair `(i,j)`, the encoder collects every root-cell domain pair admitted by any normalized state. For a satisfying valuation under selected state `(k,R)`, root support proves that the actual host-cell pair of any two mapped roles is admitted by that selected state. If `R` is one of the two roles, root occupancy makes the corresponding outside `y` false. Otherwise the selected state itself supplies a required gluing consequence.

For a domain admitting both kinds with different required colours, the U-kind flag guards the two clauses. If only one kind admits the domain, an unguarded clause is harmless: a selected state of the other kind cannot produce those two mapped host-cell roles, by root support. If both kinds require the same colour, no guard is needed. Including domains from states whose root equals `i` or `j` only enlarges the finite clause bank; it cannot remove an old model, and new models are still protected by root occupancy and root support. Thus the union introduces no physical strengthening.

Old-to-new: decode the normalized placement above and set only its shared role variables and selected state. Every union-gluing clause either has a false antecedent or asks for a colour already present on the corresponding physical template edge.

New-to-old: select the true normalized state, place host 0 at its root role, and decode the other roles from `y`. Root support proves all root-star template edges; the selected state's union-gluing subset proves all other template edges. Choose the old identity palette selector. This is an explicit satisfying valuation of the attached witness. The inverse reconstruction uses the same role placement and selector data.

## 4. Exact counts (checked on an actual generated block)

- Auxiliary variables: `12 + 1 + 42*15 = 643`.
- Selector/kind clauses: `1 + C(12,2) + 12 = 79`.
- Outside red incidence and host injectivity: `42*15 + 42 + 42*C(15,2) = 5,082`.
- Position coverage: 15.
- Position at-most-one: `15*C(42,2) = 12,915`.
- Root occupancy and root support: `504 + 504`.
- Union gluing: **141,834** clauses (computed directly from all U/T/root-role domains; no estimate).

Total per witness:

`79 + 5,082 + 15 + 12,915 + 504 + 504 + 141,834 = 160,933` clauses.

The preliminary m2 projection's 160,948 was an arithmetic overcount of 15. The actual generated block has the following widths: binary 18,537; ternary 134,442; four-literal 7,392; widths 6/7: 168/336; widths 12/16: 1/42; widths 42/43/44: 6/6/3.

Because the attached nwit=0 base has 445,646 clauses and is unchanged, six shared-role witnesses give

`445,646 + 6*160,933 = 1,411,244` clauses,

not 1,411,334. This is a 64.55% reduction from the attached 3,981,416 clauses while retaining the same six physical witness requirements and all physical pins/caps.
