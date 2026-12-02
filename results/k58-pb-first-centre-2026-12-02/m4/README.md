# m4 — exact global constraints for the attached K58 PB split

## Outcome

The attached one-colour-per-edge clauses and upper caps already force the exact
profile `(15,14,14,14)` at **every** vertex.  Instantiating the repository's
endpoint, refined-rainbow and mixture theorems in that profile yields a sharper
codegree table and a finite root-relative incidence bank.  It also shows that
many suggested Lemma-D/GlobalDegreeSum overlap-14/15 gadgets are redundant or
vacuous here.  No K58 case solve was run and no case is closed; the only solver
use is an exhaustive 14-input semantic counter control described below.

The proof receipt is `lean-check.log`: all ten exported Lean theorems compile
with only `propext`, `Classical.choice`, and `Quot.sound`.

## 1. Attached numbering and exact degrees

In `pb58c.py`, colour 0 is red, vertex 0 is the root, and the root cells are

```
A = 1..15       (root colour 0, size 15)
B = 16..29      (root colour 1, size 14)
C = 30..43      (root colour 2, size 14)
D = 44..57      (root colour 3, size 14).
```

The caps are red `<=15` and each other colour `<=14`.  Since each vertex has 57
incident edges and exactly one colour per edge, the four degrees sum to 57.
Consequently red degree is 15 and all other degrees are 14; there is no remaining
one-sided/two-sided gap and no degree-16 branch.  This is kernel-checked as
`attachedDegrees_of_caps` in `BalancedGlobal.lean`.

## 2. Endpoint incidences and the sharper codegree table

For an edge `xp` of colour `d != c`, define the two physical sets

```
C(x,p;c) = N_d(x) intersection N_c(p)       (refined endpoint part)
I(x,p;c) = N_c(x) intersection N_c(p)       (common c-neighbourhood).
```

The repository proves `deg_d(x) <= 11 + |C|` and the mixture theorem proves
`|C| <= 5`.  Under the attached exact profile this gives

| edge colour `d` | lower bound on `|C|` | upper bound |
|---|---:|---:|
| red 0 | 4 | 5 |
| non-red 1/2/3 | 3 | 5 |

The single-sender inequality, even after discarding its nonnegative residual,
is

```
|I| + deg_d(x) <= 11 + deg_c(p).
```

Thus the correct codegree table for `d != c` is

| edge colour `d` | base colour `c` | maximum `|I|` |
|---|---|---:|
| red | non-red | 10 |
| non-red | red | 12 |
| non-red | a different non-red colour | 11 |

See `common_codegree_bound`, `red_edge_nonred_codegree_le_ten`,
`nonred_edge_red_codegree_le_twelve`, and
`nonred_edge_nonred_codegree_le_eleven`.

This is stronger than the proposed “no exactly 14 common red neighbours on a
non-red edge” corollary: every non-red edge has red codegree at most 12.  The
latter exclusion is formally recovered as
`nonred_edge_red_codegree_ne_fourteen`, but should not be emitted as the main
constraint.

### Application to the second-level support split

Centres 1 and 2 belong to A.  Their connecting edge is non-red because every
internal root-template edge uses colours 1/2/3.  If `q_e` is the intersection of
their red supports in outer root cell `e`, then host 0 is their only other common
red neighbour, so

```
red_codegree(1,2) = 1 + q_1 + q_2 + q_3 <= 12.
```

Hence `q_1+q_2+q_3 <= 11`.  Filtering only total 13 (the old codegree-14 rule)
is incomplete.  The raw 480 physical support-overlap vectors per parent become
462, versus 475 with the old filter.  The corresponding full counts are 27,720,
28,500, and 28,800 respectively.  The exact receipt is
`pair_overlap_bound.json`.  A branch with `q=(4,4,4)` has red codegree 13 and is
an impossible negative control, not a representative live branch.

There is also a much cheaper physical encoding than case subdivision.  Centre
1's outer red link `L` is a pinned 14-set.  For each other centre `a=2..15`,

```
red_codegree(1,a) = 1 + |{w in L : E(a,w,0)}|.
```

`centre_link_codegree.py` therefore adds just `atmost(11)` on those 14 existing
physical literals, for each of the 14 other centres.  This excludes every
`sum(q)>=12`, with no selector, placement, or intersection variables.  On the
representative layout the whole family uses only 462 auxiliaries and 812 clauses
(33 and 58 per centre); all 144 layouts passed its structural checks.  It composes
with any witness encoding and with any `nwit`, since it depends only on the
physical case pins.  The separate `counter_semantics.py` control exhaustively
enumerated all 16,384 physical inputs of one such counter in 5.112 wall seconds:
16,278 projected models exactly match `sum_{i=0}^{11} binom(14,i)`, and the 106
forbidden inputs have no completion.  This is not a case verdict.

## 3. Root-relative extension bank

`root_support_bank.py` independently enumerates physical counters of the form

```
|{z in root_cell(e) \ {p} : colour(p,z) = f}|,     f != e.
```

Every such count is at most five by mixture.  It also enumerates both
orientations of `C` for every root edge:

* `x=root`, partner `p`: the lower-bound set lies in the root cell containing
  `p`, and uses the base colour at `p`;
* `x=p`, partner `root`: the lower-bound set lies in the root cell of the base
  colour, and uses the edge colour at `p`.

The second orientation matters; omitting it loses half the red-edge and
non-red-edge instances.

The audit finds:

| object | total | already explicit in root template/red marginals | exported as missing |
|---|---:|---:|---:|
| mixture cap sets | 684 | 216 | 468 |
| endpoint lower bounds | 342 | 132 | 210 |

The 468 exported records split into 210 lower-and-upper endpoint sets and 258
additional upper-only mixture sets.  “Already explicit” means exactly the root
pins and the red marginal/support loops in the attachment; it is not a claim
that case-specific template clauses fail to entail some constraints by a longer
proof.

`root_support_bank.json` records the physical vertices and bounds for every new
counter.  `extend_attached(f, tier)` adds them using the attachment's own
projection-preserving `f.card` sequential counters:

| tier | records | new auxiliaries | new clauses |
|---|---:|---:|---:|
| `endpoint` | 210 | 16,044 | 31,248 |
| `cap-only` | 258 | 12,030 | 25,176 |
| `all` | 468 | 28,074 | 56,424 |

These are extension sizes only, not a rebuilt full-case SHA or runtime claim.
The bank changes no root/case pin and no witness clause.  It is compatible with,
and orthogonal to, a compact witness replacement.

`audit_case_pins.py` checked all 144 attached case layouts: 67,392 record
instances, 19,008 touched by at least one existing pin, and no bound
contradiction.  No instance was fully decided or completed a unit by pins alone.
This finite check is not a satisfiability test or speed measurement.

## 4. What not to export again

The following delimiting results follow directly from the exact degrees and the
single-edge inequalities above.

* `GlobalDegreeSum.nonc_degree_sum_fourteen` is automatic (the two degrees sum
  to 28 or 30).  `nonc_union_fourteen` is automatic because one neighbourhood
  already has size 14 or 15.  The degree-sum-14 equality hypothesis is never
  attained.  `card_nonc_add_deg_58` merely restates the exact degree partition.
* `nonc_intersection_add_fourteen_le_degree_sum` gives only overlap at most 16
  for red and 14 for non-red, weaker than 12 and 10/11 above.  Its aggregate
  neighbourhood sums are consequently weaker than summing the single-edge
  bounds; global overlap counters are not justified as a new optimization.
* `lemmaD_refined_overlap` for two partners is exactly the sum of the two
  single-sender bounds after using `deg_d+deg_e=57-deg_c-deg_f`.  The coarse
  `OverlapAggregate` forms are weaker still.  Adding both aggregate and
  per-edge budgets duplicates arithmetic.
* Every overlap-14/15 exclusion for a non-base-colour edge is subsumed by the
  codegree table.  This includes the low-base pair exclusions, rainbow triple
  overlap-14, full-copy overlap-15, and Theorem-C-style high-overlap guards.
  Degree-16 forcing conclusions are also outside this exact profile.  Do not
  import host+row units or the standalone two-colour fragment to approximate a
  near-copy exclusion.
* `tools/pb/encode.py` concerns a different, separately pinned codegree-14
  child.  Its `(L4)` and 20-vertex pins are not assumptions of `pb58c.py`.
  The codegree table above is instead a proved consequence of the attached base.

This is a delimiting result for generic overlap counters, not a proof that the
physical full formulas are easy.

## 5. Non-vacuous Lemma-D residue

For partners `p,q` at `x` in two distinct colours `d,e`, both different from
`c`, let `f` be the fourth colour and

```
O = (N_c(p) \ N_c(x)) union (N_c(q) \ N_c(x)).
```

`lemmaD_refined_pair_slack_58` gives
`35 <= |N_c(x)| + deg_f(x) + |O|`.  Under the attached profile:

* `|O| >= 6` universally for such a rainbow pair;
* `|O| >= 7` when both `c` and `f` are non-red.

These are `pair_outside_ge_six_attached` and
`pair_outside_ge_seven_of_two_nonred`.  Unlike aggregate overlap sums, these
union bounds are not obtained by adding the two single-edge codegree bounds:
the two outside additions can overlap.  They are therefore the next legitimate
candidate clause family, but this member did not materialize a large selector
bank for them.

For a same-colour pair at `x`, use the pairwise non-`c` triple theorem rather
than the rainbow theorem.  It yields outside union at least 4 for red base and
5 for non-red base, guarded by all three pairwise edges being non-`c`.  A full
rainbow triple gives at least 9/10 respectively.  These must not be conflated
with the distinct-colour 6/7 hypotheses.

## 6. Support-shape and classification boundary

`template_support_shape` and `pinned_support_shape` apply to an actual classified
and pinned red arm, with named-palette colours transported correctly.  They do
not follow merely from a 4/5 support counter.  Conversely, when the attached
injective K15 witness already supplies that pinned chart, adding its support
shape alone is not a new global mathematical constraint.  The repository's
112-mask `SupportCatalogue` is T16-coordinate-specific and is not a universal
U/T bank.  No support-shape or 112-mask clause was exported here.

The packing theorem `Codegree.nine_le_codegree` additionally requires a shared
six-point set, seven packed triples, injective slots, and its geometric triangle
premise.  The attached split supplies none of these as a simultaneous physical
witness.  Likewise `NoSingleton.codegree_le_ten_of_cross` requires precise
multiplicity classes and opposite 4/5 weights, not merely support sizes 4/5.
Neither result was instantiated or exported as a case constraint.

## Reproduce

From this directory:

```
bash verify.sh
```

It compiles only `BalancedGlobal.lean`, regenerates the bank and size/pin
receipts, parses the JSON, and hashes the artifacts.  It builds no full case.
Its only solver use is the deliberately tiny `counter_semantics.py` control,
which exhausts all 16,384 physical inputs in about 5.1 seconds.  Every one of
the 16,278 projected models obeys `atmost(11)`, and the 106 violating inputs
are excluded; this checks both directions of auxiliary projection, not any K58
case.  Existing source/result files outside this directory are read-only inputs.

## Evidence status

Validated: exact Lean instantiations, finite enumeration/counts, physical
literal map, extension sizes, the static case-pin audit, and exhaustive
projection of the tiny 14-input counter.  Not established: any CaDiCaL result
on a K58 case, runtime improvement, production UNSAT, DRAT certificate, or
closure of the 352 live rows/144 cases.  This task does not change the actual
`R(3,3,3,3)` status.
