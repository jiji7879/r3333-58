# Placement census and catalogue-completeness audit (30 November 2026)

## Outcome

The supplied **$K_{16}$ catalogue is complete**. The supplied **$K_{15}$ and $K_{14}$ catalogues are
not complete**. Consequently the shape-(5,5,5) placement census is exact, but the counts for the
other three hard shapes are lower bounds only.

No UNSAT result, proof transport between placements, row/profile/cover/Lemma L conclusion, or Ramsey
bound is established by this census.

## $K_{16}$: independent completeness proof

Every colour class of a good 3-colouring of $K_{16}$ is triangle-free and 5-regular: its vertices
have at most five neighbours in any one colour by $R(3,3)=6$, and the three degrees sum to 15.

`nauty-geng -t -d5 -D5 16` regenerated exactly **388** such graphs in 3.50 seconds. The resulting
`g16.g6` is byte-identical to the member's input, with sha256
`21cb5c2916433be760c44f12b5eb7397634f01595d68fc4ce0d1fa2f70a068fe`.

I then reran the exhaustive two-colouring search on each graph's complement with triangle propagation
and no truncation:

- exactly **1** graph admits such a split;
- it has exactly **72** splits;
- those splits form exactly **2** vertex+colour permutation isomorphism classes;
- both supplied catalogue entries occur, and no other class occurs.

This proves `r333_16.mc` complete, rather than importing the cover's assumption. The log is
`catalogue_check.log`.

## Exact shape-555 placement census

`verify_census.py --sample 12` checked every one of the **8,128 records with 0 failures**: case and
neighbourhood identities, twin groups, pins, every representative's triangles, placement-unit hashes,
record hashes, and pairwise orbit distinctness. It also did a separate catalogue-free enumeration on
the 12 highest-pin cases, including the fully pinned clone 2047.

For the 1,024 shape-(5,5,5) cases there are exactly **1,120 twin orbits**:

| orbits in a case | number of cases |
|---|---:|
| 1 | 960 |
| 2 | 41 |
| 3 | 16 |
| 4 | 6 |
| 6 | 1 |

The placement enumerator searches every catalogue/palette/bijection embedding, and its orbit
canonicalisation is exact. The census itself is at `.ultramath/smx2h1nhy/m5/work/census.jsonl`
(sha256 `e957cde09660bb22f49a2c0f3637bc1a426617b79b53091f5182cd8f1882cbf4`); the large record is
not duplicated in this results directory. `verify_census.log` contains this audit.

This does **not** mean 1,120 proofs are available or that one proof per orbit transports to the whole
case. The auxiliary-counter projection/semantic transport remains a separate obligation.

## $K_{15}$: independent counterexamples

I reran the catalogue-free enumeration on the same random sample of 60 n=15 cases with at least 40
inside-edge pins (seed 11):

- **59 of 60** sampled cases have more orbits than the catalogue-based census;
- it finds **1,269 extra orbit representatives**;
- every one is isomorphic to no supplied $K_{15}$ entry **and** to no vertex deletion of either
  supplied $K_{16}$ entry.

Examples include 1→48, 3→36, 1→12, 4→48, and 6→72 orbits. See `gap_quantify.log`.

Therefore `r333_15.mc` is not a complete catalogue. The reported 11,440 orbits outside shape 555 are
lower bounds only; exact $K_{15}$ placement counts remain open. A full catalogue-free search over
1,021,416 candidate colour-0 graphs was not completed and is not needed for these counterexamples.

## $K_{14}$: separate degree-profile defect

Deleting every vertex of the two $K_{15}$ templates gives 30 good 3-colourings of $K_{14}$. I
independently recomputed the sorted colour-degree profile of each:

- **10** profiles occur among the 115 supplied entries;
- **20** profiles occur in no supplied entry, including deletion of vertex 1 from template 0.

A degree profile is invariant under vertex relabelling and colour permutation, so these are direct
counterexamples to $K_{14}$ catalogue completeness.

## Interaction with case 1100

The [case-1100 audit](results/case1100-audit-2026-11-29/README.md) stands unchanged. Its strongest
closure was always independent of catalogue completeness (two complementary formulas). The earlier
144-placement route is now additionally justified by the independently proved $K_{16}$ catalogue.

The new defect affects general $n=15$ placement estimates and any third-sender obligation counts
built from the supplied $K_{15}$ catalogue; it must not be imported into case-refutation work.
