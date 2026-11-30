# Catalogue audit (30 November 2026; corrected after the $K_{15}$ retraction)

## Corrections

An earlier version of this report claimed that the $K_{15}$ catalogue was incomplete and called the
1,120 shape-555 orbit count exact. **Both claims are withdrawn.** The proof of $K_{16}$ completeness is
unaffected, and the separate $K_{14}$ counterexample remains valid.

The cause was twofold in the audit code used to interpret the placement data:

1. The `canonical=True` twin-pruning path discards valid placements before orbit counting. For case
   64985, `canonical=True` returns one key, while the complete direct search has twelve.
2. The earlier non-isomorphism comparison used direct placement colours $\{0,2,3\}$ against catalogue
   colours $\{0,1,2\}$ without normalising the palette, so it manufactured non-isomorphisms.

A corrected 60-case audit finds:

- **60/60** cases have exactly equal raw catalogue and direct placement sets;
- **0** corrected counterexamples to either supplied $K_{15}$ entry after applying
  $\{0,2,3\}\mapsto\{0,1,2\}$.

For the explicit case 64985, the raw catalogue enumerator and independent DFS both give the same 12
placements. All 11 placements omitted by the canonical census are isomorphic to supplied template 1.
The original acceptance of the $K_{15}$ incompleteness claim was therefore an error I made during
review. It must not be used for proof work.

Current status: **$K_{15}$ completeness is undetermined**, not proved either way. The placement census
records valid representatives but is not an exact count until the raw catalogue sets are re-orbited.
The log is `k15-retraction.log`.

## What remains proved: $K_{16}$ is complete

Every colour class of a good 3-colouring of $K_{16}$ is triangle-free and 5-regular: its vertices
have at most five neighbours in any one colour by $R(3,3)=6$, and the three degrees sum to 15.

`nauty-geng -t -d5 -D5 16` regenerated exactly **388** such graphs in 3.50 seconds. The resulting
`g16.g6` is byte-identical to the audited input, with sha256
`21cb5c2916433be760c44f12b5eb7397634f01595d68fc4ce0d1fa2f70a068fe`.

Rerunning the exhaustive two-colouring search on each graph's complement with triangle propagation
and no truncation gave:

- exactly **1** graph admitting such a split;
- exactly **72** splits;
- exactly **2** vertex+colour permutation isomorphism classes;
- both supplied catalogue entries found, and no other class.

This proves `r333_16.mc` complete. See `catalogue_check.log`.

## Placement representatives: lower bounds, not an exact census

`verify_census.py --sample 12` checked all **8,128 records with 0 failures** for representative
validity: case identities, pins, every representative's triangles, unit hashes, record hashes, and
pairwise orbit distinctness. That establishes that the recorded representatives are genuine and
distinct, not that no representative is missing.

The currently recorded numbers are therefore **lower bounds**:

- 1,120 valid orbit representatives for the 1,024 shape-555 cases;
- 11,440 valid orbit representatives for the other hard shapes;
- 12,560 representatives in total.

The actual orbit totals require recomputation from the complete raw placement sets. Exact $K_{15}$
counts are likewise open. No UNSAT result or cross-placement proof transport follows.

## $K_{14}$: the short deletion proof survives

Deleting every vertex of the two $K_{15}$ templates gives 30 good 3-colourings of $K_{14}$. I
recomputed each sorted degree profile, listing for every vertex the multiset
$\{(c,d_c)\ :\ c\in\{0,1,2\}\}$:

- **10** profiles occur among the 115 supplied entries;
- **20** profiles occur in no supplied entry.

For example, delete vertex **1** from template **0**. In the resulting 14-vertex colouring there are
**two** vertices with incident colour degrees

$$
(d_0,d_1,d_2)=(3,5,5).
$$

The complete sorted profile is stored in [k14_witness.json](results/k58-placement-census-2026-11-30/k14_witness.json)
and occurs in **none** of the 115 supplied entries. A degree profile is invariant under vertex
re-labelling and colour permutation, so this single deletion is already an explicit counterexample to
the claimed completeness of $r333_14.mc$. The remaining 20 deletions are not needed for that
conclusion.

## Consequences for case 1100 and subsequent work

The [case-1100 closure](results/case1100-audit-2026-11-29/README.md) remains valid. Its strongest
closure needs no catalogue at all: it uses two complementary formulas. The earlier 144-placement
route is additionally supported by the independently proved $K_{16}$ completeness theorem above.

The [row-level closure audit](results/k58-row-level-closures-2026-11-30/README.md) is also unaffected.

By contrast, **do not use the retracted $K_{15}$ incompleteness assertion, the exact 1,120-orbit claim,
or exact $n=15$ orbit totals**. A fresh exact census and an independent decision on $K_{15}$
completeness are still needed.
