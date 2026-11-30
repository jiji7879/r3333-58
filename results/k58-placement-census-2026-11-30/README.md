# Catalogue audit (30 November 2026; corrected after the $K_{14}$ and $K_{15}$ retractions)

## Current conclusions

- **$K_{16}$ is proved complete** by exhaustive graph and complement enumeration.
- **$K_{16}$ was proved complete here; $K_{14}$ and $K_{15}$ are now also proved complete** by a separate
  independent graph enumeration. Both earlier incompleteness claims remain withdrawn after the defects
  described below. See [the complete-catalogue audit](results/k58-catalogue-completeness-2026-11-30/README.md).
- The legacy placement pipeline alone did **not establish an exact orbit census**. A later independent count now proves the shape-555 total exact; see the update below.
- The 18 direct row-level case closures and the direct case-1100 closure are unaffected.

## What went wrong, and what replaces it

The $K_{15}$ analysis had two defects: an unsound `canonical=True` pruning path discarded valid
placements, and an isomorphism comparison failed to normalise palettes $\{0,2,3\}\leftrightarrow\{0,1,2\}$.
A corrected audit over 60 cases found equal raw catalogue/direct placement sets in all 60 and no
corrected non-isomorphism to the supplied $K_{15}$ entries. `k15-retraction.log` records that check.

I also accepted a $K_{14}$ degree-profile "counterexample" too quickly. A supplied explicit map then
showed that deleting vertex 1 from template 0 is isomorphic to catalogue entry 23: all 91 edge pairs
agree with its vertex and colour maps. The profile routine's raw prefilter ran before its palette search,
so it wrongly rejected that isomorphism. A new direct edge-by-edge search with palette permutations
finds isomorphisms for **all 30** template deletions. The supplied witness is now stored as a
**counterexample to my earlier claim**, not to the catalogue; see
[k14_witness.json](results/k58-placement-census-2026-11-30/k14_witness.json) and
[verify_k14.py](results/k58-placement-census-2026-11-30/verify_k14.py).

These deletion-consistency checks were not completeness proofs. Completeness is supplied separately by
[the exhaustive independent enumeration](results/k58-catalogue-completeness-2026-11-30/README.md).
I should not have accepted the earlier incompleteness claims.

## The $K_{16}$ completeness theorem survives

Every colour class of a good 3-colouring of $K_{16}$ is triangle-free and 5-regular: each vertex has at
most five neighbours in any one colour by $R(3,3)=6$, and the three degrees sum to 15.

`nauty-geng -t -d5 -D5 16` regenerated exactly **388** such graphs; the input `g16.g6` is byte-identical
with sha256 `21cb5c2916433be760c44f12b5eb7397634f01595d68fc4ce0d1fa2f70a068fe`.

The exhaustive complement split search gave exactly **1** graph with **72** splits. A fresh isomorphism
implementation that tries every colour permutation during the backtracking, with no raw profile
prefilter, gives exactly **2** vertex+colour permutation classes. Both supplied entries occur, no other
class occurs, and the two supplied entries are non-isomorphic. The corrected recheck is
[k16_proper_iso.json](results/k58-placement-census-2026-11-30/k16_proper_iso.json).

This independently establishes that `r333_16.mc` is complete, rather than relying on an assumption or
on the defective prefilter.

## Legacy placement representatives, and the later shape-555 repair

`verify_census.py --sample 12` checked all **8,128 records with 0 failures** for representative
validity: case identities, pins, every representative's triangles, unit hashes, record hashes, and
pairwise orbit distinctness. That did not prove that the parent set contained no omitted placements.

The legacy records therefore supplied only:

- 1,120 valid orbit representatives for shape 555;
- 11,440 valid orbit representatives for the other hard shapes;
- 12,560 representatives in total.

**Update:** a later independent counting identity based on the certified complete $K_{16}$ catalogue,
with an exhaustive automorphism-support proof that the twin action is free, establishes the shape-555
figures exactly: **251,444 placements and 1,120 orbits**. The full replay and corrected artifacts are in
the [exact shape-555 audit](results/k58-shape555-placement-census-2026-11-30/README.md).
The other shapes' 11,440 representatives remain lower bounds here. This census establishes no UNSAT
result or cross-placement proof transport.

## Consequences for other work

The [case-1100 audit](results/case1100-audit-2026-11-29/README.md) stands: its strongest proof uses
two complementary formulas and requires no catalogue. Its earlier 144-placement approach is also
supported by the independently proved $K_{16}$ catalogue.

The [18-case direct row-level audit](results/k58-row-level-closures-2026-11-30/README.md) is likewise
independent of the retracted claims.

Do not cite either of the withdrawn assertions that $K_{14}$ or $K_{15}$ was incomplete. The shape-555
1,120-orbit count is now exact through the separate audit above; the other legacy orbit totals still
require fresh complete enumerations.
