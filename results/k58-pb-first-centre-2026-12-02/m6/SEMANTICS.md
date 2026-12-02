# Candidate-12 semantics and acceptance boundary

## Scope

This concerns only each attached existential witness at centres 2--7. It does not
change a physical edge variable, a degree cap, a root/case pin, a cell marginal,
or any existing cardinality auxiliary. It is not a global colour or host quotient,
and no Ramsey case has been solved here.

The irrelevant root kind is written `rootkind`; `k` is the kind possessed by the
centre whose witness is being re-extended. External colours are red `0` and
non-red `1,2,3`.

## Original predicate, independently

For centre `a` and candidates `{0} ∪ X1 ∪ X2 ∪ X3`, let
`S = {v : E(a,v)=0}`. The attached clauses say exactly:

* `|S|=15` and there is a bijection `P` from template positions to `S`;
* for one `(k,pi)`, and all template pairs `i<j`,
  `E(P_i,P_j)=1+pi[T_k[i,j]]`.

The reverse red-to-mapped clause on every candidate and the forward position
coverage/injectivity clauses are both needed for the first assertion. Deleting
either direction is not an equivalent optimization.

Because `E(a,0)=0` is a base pin, host vertex 0 occurs as `P_r` for a unique root
position `r`. Thus the original disjunction is covered by the `2*6*15=180`
fixed `(k,pi,r)` branches, without assuming arbitrary root canonicalization.

## Normalization to 12 representatives

For each `k,pi`, `controls.py` explicitly constructs a vertex permutation `q`
such that

```
T_k[q[i],q[j]] = pi[T_k[i,j]].
```

All 12 kind/palette pairs have such a `q`. Independently enumerated
colour-preserving automorphism groups have orders 10 (U) and 2 (T). Their root
orbit representatives are

```
U: [0,1,2]
T: [0,1,2,4,5,6,7,9,12].
```

For an original placement `P`, palette `pi`, and root `r`, choose a
colour-preserving automorphism `h` sending `q[r]` to its orbit representative
`R`. Define the new placement by

```
N[h[q[i]]] = P[i].
```

Then `N[R]=0`, and the same physical edges satisfy the identity-palette copy
`E(N_i,N_j)=1+T_k[i,j]`. This produces exactly 12 possible `(k,R)` targets.
Critically, `P` and `N` use the same host support: **no host vertex, physical
edge colour, cell membership, centre-1 layout, or other witness is changed**.
The construction applies independently at all six centres.

Conversely, identity palette is already one of the original six palettes. Hence
the original and 12-branch predicates have identical projections onto physical
edge variables.

## Fixed bank, both directions

For fixed `(k,R)`, the compact bank allocates `y[v,i]` only for `i≠R` and for
`v` in the physical cell `1+T_k[R,i]`. It retains mapped-to-red, red-to-mapped,
host injectivity, position coverage/injectivity, and all non-root template-edge
implications.

Old fixed embedding to bank: the root-star equality puts every `N_i` in exactly
the allowed cell. Set precisely its 14 non-root `y` variables true.

Bank to old fixed embedding: position coverage supplies 14 distinct hosts;
mapped-to-red makes them red. Red-to-mapped and host injectivity imply there
can be no further outer red host. Together with pinned red host 0, this gives
exactly the required 15-vertex support. Root edge colours follow from the cell
pins and domains; all other colours follow from the retained gluing clauses.
Thus the bank decodes to an original `(k,pi=0,R)` placement. No count-only
relaxation is involved.

The unbranched candidate has one exactly-one selector for each of the 12 banks
and guards **every clause** in bank `b` by `-s_b`. For old-to-new, select the
normalized target, set its 14 true `y` values, and set all other branch `y`
variables false. Every unselected bank clause is discharged by its selector.
For new-to-old, decode the unique selected bank and reconstruct the original
selector, template-colour variables, and full `43*15` mapping variables as in
`attached_reconstruction.py`. Existing base/cardinality auxiliaries retain
their values in both directions.

## Finite checks actually run

* Small placements: exhaustive permutations and an independent MRV enumerator
  agree on positive, wrong-colour, and extra-red-support controls.
* Full K15: explicit U and T embeddings respect host 0 under both root kinds;
  wrong internal colours, swapped root-arm incidence, and impossible forced
  root positions have zero semantic embeddings in the stated controls.
* `bank_acceptance.py`: all 180 fixed source branches get explicit compact
  valuations; a second generator matches 12 representative bank CNFs
  clause-for-clause; all 180 normalize into exactly 12 reached targets.
* `candidate12_acceptance.py`: all 180 old fixed branches produce explicit
  satisfying valuations of the unbranched formula, and all 12 selected compact
  banks reconstruct into explicit satisfying valuations of the original
  589,295-clause witness.
* `full_case_build.py`: attached sources and the frozen bank component are
  checked by SHA-256; the `nwit=0` prefix remains byte-identical.

These are semantic and explicit-valuation checks, not SAT solver results and
not DRAT certificates.

## Actual formulas on root U / centre (U,0,0)

| formula | variables | clauses | canonical DIMACS SHA-256 |
| --- | ---: | ---: | --- |
| supplied `nwit=6` identity rebuild | 164,277 | 3,981,416 | `0981092e7cc9cd7204b5ac437138b6b247ce326ce7a51070dc80520683812a96` |
| candidate-12, six witnesses | 172,629 | 1,840,112 | `4d3e2864e67a10e1b7649230c4edd4b4ede1c089dfbf24d9a927ec7fa8678a9e` |

The unchanged base is 158,445 variables / 445,646 clauses, SHA
`d67c7f23cc081ddfb6e1eb8f2d1f4a118a7d05058c37b27e9ee5b37d6edcfee1`.
The clause reduction is 2,141,304 (53.78%); witness auxiliaries increase by
8,352. Build times were 4.123 process-CPU s for the old identity rebuild and
2.376 process-CPU s for the new build. These are generation timings, **not
solver speedups**. No solver verdict, production UNSAT, or case closure is
claimed without a separate fresh proof-producing run and complete DRAT replay.

## Commands

From this directory:

```sh
python3 controls.py
python3 bank_acceptance.py
python3 candidate12_acceptance.py
python3 full_case_build.py
```

The default paths read other members' files but write only `receipts/` here.
`fixed_bank_component.py` is the byte-frozen component whose SHA-256 is
`313a058e2fcbae33a922e0111cd6a099d8baf69de996931ec6c5a262a5a99882`.
