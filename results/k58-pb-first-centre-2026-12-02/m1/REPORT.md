# Audit of the supplied K58 first-centre U/T split

## Outcome and precise scope

The production `pb58c.py` path with `nwit=6` passed the literal and mathematical
soundness audit. I found no missing case, wrong template edge, wrong palette
index, weak/strong support cardinality, wrong witness centre, or auxiliary
variable collision. The advertised counts of 144 cases and 3,981,416 clauses are
correct.

This is a delimiting result, not a closure or a measured solver improvement.
There is therefore no correctness repair whose deletion of cases or clauses I
can offer as progress. The supplied UNKNOWN results are not explained by a
malformed production case found here.

The exact scope is the **common-critical-red balanced theory**: at every vertex
its degrees are `(15,14,14,14)` in `(red,colour 1,colour 2,colour 3)` order.
Indeed, if

```
d_red <= 15,  d_c <= 14 (c=1,2,3),  d_red+d_1+d_2+d_3 = 57,
```

then equality holds in every inequality. Conversely those exact degrees satisfy
the caps. Balanced colourings whose unique degree-15 colour changes from vertex
to vertex are outside this attached model. In particular, this audit does not
claim that these 144 cases cover the whole frozen perfect-balance wall merely
because its root profile is `(15,14,14,14)`. No parent-1500 two-sided cap is used.

The 144 supplied cases are exhaustive within the stated model after the root
normalization below. This is not a minimality or pairwise-disjointness claim;
a further quotient is compatible with this audit. `pb58c.cases()` itself returns
72 centre triples: getting 144 requires the caller to use that list for **both**
root kinds U and T.

## Data and environment audited

Input SHA-256 values:

| file | SHA-256 |
|---|---|
| `pb58c.py` | `bf0b5afc47bbeac0e4eda416a987c1ca833c0113ad6e413b19331c2e71c1c56c` |
| `pb58w.py` | `410777edd1a82a380b50d597a694be3ff608fb10b99dbaae3e49d68a67b38c58` |
| `pb58w_run.py` | `7530d09ec588bb65d3b8fd9aac5d49a77528a4011e3740c2666c14350781db67` |

The repository's `tools/pb/balance.py`, current handoff/wall notes, PB notes and
pin checks, and the K58 template/classification/support modules were read before
writing audit code. The generated comparisons use Python 3.12.14 and
`python-sat 1.9.dev22`, the same `CardEnc.seqcounter` implementation as the
attachments. No solver object was constructed by the audit scripts.

## Independent template, automorphism and orbit calculation

`audit.py` constructs the matrices directly from the XOR/trade definition, tests
symmetry and all 455 triples for monochromatic triangles, and finds automorphisms
with an independent MRV backtracking search. Its matrices and six lexicographic
`PERMS` entries agree literally with the attached objects.

The colour-preserving automorphism orders and root-position orbits are:

| centre kind | order | root-position orbits |
|---|---:|---|
| U | 10 | `{0,3,5,7,14}`, `{1,6,9,10,11}`, `{2,4,8,12,13}` |
| T | 2 | `{0,3}`, `{1,11}`, `{2,8}`, `{4,13}`, `{5}`, `{6}`, `{7,14}`, `{9,10}`, `{12}` |

Thus U has representatives `0,1,2` and T has
`0,1,2,4,5,6,7,9,12`. Per root kind there are
`6 * (3 + 9) = 72` centre cases, hence 144 including U/T at the root. Before
root-position quotienting there are `2*2*6*15 = 360` cases including both root
kinds.

### Explicit coverage transfers, not just an orbit count

For every unreduced case `(root kind,k,pi,i0)`, `case_transfers.jsonl` gives:

1. a colour-preserving template automorphism `g` with `g[i0]` equal to the
   selected orbit representative;
2. a host permutation `h` defined by
   `h[old_place[j]] = new_place[g[j]]`;
3. the proof data that `h` fixes vertex 0 and all of A=`1..15` pointwise,
   preserves each of the three outer cells setwise, and maps the complete
   source unit multiset exactly to the listed target unit multiset.

All 360 comparisons passed. The base clauses and global caps are invariant under
a vertex permutation. The support-cardinality calls are invariant because A is
fixed pointwise and each outer cell is fixed setwise. Witness centres `2..7` are
fixed and their candidate set `{0} union outer cells` is unchanged, so witness
auxiliaries can be transported/re-extended. This supplies the model-transfer
step that a bare representative count omits.

The attachment implements the same colour-preserving orbit representatives.
Its `PERMS[pi][m[i0][j]]+1` indexing agrees with the independently generated
layout for every case.

## Mathematical coverage of the root and first-centre split

At the root, A is its 15-point red neighbourhood. Red cannot occur internally in
A, so its induced triangle-free three-colouring is U or T up to vertex and colour
relabeling by `K58.classified_15`. A global permutation of the three non-red
colours and a relabeling of A normalize the 57 root-cell units and 105 internal
root-template units.

Centre 1 likewise has red degree 15. Its only red neighbour in A is root 0,
because the root template uses only non-red colours internally. Its other 14 red
neighbours lie in the 42 outer vertices. The per-cell support sizes are in
`4..5`, sum to 14, and therefore are `(4,5,5)` in some order. Including root 0,
the red link is a triangle-free three-coloured K15, giving its kind, six palettes,
and the root's local position. Arbitrary permutations inside each outer cell
place that link canonically without changing the root or the support/witness
semantics. The explicit transfers above then justify quotienting the 15 local
root positions by colour-preserving template automorphisms.

For applicability of the repository results, the final Lean invocation used the
tracked modules and tracked compiled catalogue path. It reported only
`propext`, `Classical.choice`, and `Quot.sound` for `K58.classified_15`,
`K58.template_triangleFree_15`, `K58.pb_two_colour_card_le_five`, and
`K58.pb_card_le_five_of_avoids`. See `Applicability.lean` and
`Applicability.log`.

## All pins and support bounds

Every case has 295 distinct unit clauses before base, counters, and witnesses:

* 57 positive root-cell colours;
* 105 positive internal root-template colours;
* 42 centre-1/outer status pins: **14 positive red and 28 negative red**
  (non-red), not 42 negative pins;
* 91 positive internal centre-link colours.

Together with the already pinned root/centre red edge, the 14 positive outer red
pins account for exactly 15 red neighbours. Across every case there are 267
positive and 28 negative units. The 144 complete unit sets are distinct. Exact
ordered comparison with the actual attached `build()` calls passed for all 144.

The support bounds are sound for the following reason. Fix an outer cell X with
root colour q, a centre p, and a red support S in X. Every internal edge of S
avoids red, by the red triangle through p, and avoids q, by the q-coloured
triangle through the root. Thus S carries a triangle-free two-colouring and has
at most five vertices, directly instantiating
`K58.pb_card_le_five_of_avoids`.

* For p in A, exact red degree 15 gives 14 outer red neighbours. Three per-cell
  supports in `4..5` therefore sum to 14, proving both the lower and upper
  bounds and the `(4,5,5)` shape.
* For p in an outer cell X, the same argument gives red support at most five in
  its own and each other outer cell.
* Within its own 14-point cell, p has 13 internal edges in the three colours
  other than the cell's root colour. Repeating the two-forbidden-colours argument
  for **each** incident colour gives each colour degree at most five; summing 13
  then forces each to be at least three. Hence the attached own-cell red bounds
  `3..5` are sound. The repository's `Link14.lean` explicitly realizes the sharp
  `(5,5,3)` pattern.

The actual ordered streams also agree for all 403 cardinality calls: 232 global
degree caps and 171 support calls (containing 258 atomic lower/upper support
bounds). Literal lists are in the attached vertex order and own-cell lists
correctly exclude p.

## Witness equivalence and reconstruction

At production `nwit=6`, actual attached calls add witnesses at centres
`2,3,4,5,6,7`, each with 43 candidates: root 0 followed by all 42 outer vertices.
This candidate set is complete for every such centre for the same reason as at
centre 1: its root edge is its only red edge into A.

The following establishes both directions, rather than merely checking that a
compact gadget excludes some assignments.

**CNF to physical witness.** Exactly one of 12 kind/palette selectors holds.
For each local position i, the 43-literal clause and pairwise exclusions choose
exactly one host; pairwise exclusions at each host and position make the 15
chosen hosts distinct and give at most one local position per host. Every `y`
implies a red edge, and conversely every red candidate edge implies some `y`.
Therefore the image is exactly the centre's 15 red candidates. The selected
selector forces one `tc` colour on every local edge and the `tc` exclusions make
it unique. The gluing clauses then force every physical image edge to the
corresponding one of colours 1,2,3, yielding the selected U/T template under the
selected palette.

**Physical witness to CNF.** Given a red K15 link, `classified_15` supplies a
kind, palette, and vertex bijection. Choose its selector, each required `tc`, and
the corresponding `y`; set all unused selectors, colours, and `y` variables to
false. Every one of the selector, red/mapping, injectivity, and gluing families
is satisfied. Thus the original witness is projection-equivalent to the stated
physical existence property. This also describes how to reconstruct auxiliaries
after any cell-preserving host model transfer.

## Exact CNF identities and clause counts

The fixed host consists of:

* `1653 + 6*1653 = 11,571` exactly-one-colour clauses and
  `4*C(58,3) = 123,424` triangle clauses, total 134,995;
* the 295 root/case units;
* 310,356 sequential-counter clauses.

Consequently the no-witness U/U/pi0/root0 case has 158,445 variables and 445,646
clauses. Its independently recomputed canonical DIMACS hash is
`d67c7f23cc081ddfb6e1eb8f2d1f4a118a7d05058c37b27e9ee5b37d6edcfee1`.

One witness has 12 + 315 + 645 = 972 fresh variables and exactly:

| family | clauses |
|---|---:|
| selector choice and exclusions | 67 |
| selector to template colours | 1,260 |
| template-colour exclusions | 315 |
| `y -> red` | 645 |
| `red -> some y` | 43 |
| at most one position per host | 4,515 |
| one host per position | 15 |
| distinct host per position | 13,545 |
| mapped template-edge gluing | 568,890 |
| **total** | **589,295** |

Six therefore add 5,832 variables and 3,535,770 clauses, giving **164,277
variables and 3,981,416 clauses**. `cnf_identity.py` generated the complete
U/U/pi0/root0, `nwit=6` clause stream twice, once through the attached builder
and once through the independent builder. The ordered streams are identical:

```
canonical DIMACS SHA256 0981092e7cc9cd7204b5ac437138b6b247ce326ce7a51070dc80520683812a96
width 1:       295
width 2:    302238
width 3:    263536
width 4:   3414993
width 12:        6
width 16:      258
width 43:       90
```

Canonical DIMACS here means header `p cnf TOP COUNT\n` and then every generated
clause in generation order, literals separated by one space and terminated by
` 0\n`. Hashes were streamed; no large CNF file is retained. All-144 ordered
pins/cardinality/witness-input streams were compared, while the complete
multi-million-clause byte identity was computed for the representative above,
not separately for all 144.

Build-and-hash wall times were 2.315 s (independent) and 2.283 s (attached);
peak RSS was about 879 and 883 thousand KiB respectively. These are generation
wall times, not solver CPU or solve times.

## Interface caveats and the preliminary runner

`nwit` has no range check. Values 0 through 14 select the expected prefix of
`A[1:]`, and larger values silently saturate at 14. Negative values use raw
Python slice rules: for example `-1` selects none and `-2` selects 13 centres.
This is an API defect, but production `nwit=6` selects exactly `2..7`, so it does
not weaken or invalidate any supplied production case. A future caller should
validate `0 <= nwit <= 14`, the root kind, and case membership rather than rely
on slicing.

`pb58w_run.py` is a different preliminary formula and must not share an identity
with a 144-case CNF. For U,k=6 its actual build has 164,277 variables and
3,981,322 clauses (94 fewer), hash
`6ae0cf828bc4589db446832f724d21b58c74b2ca2bd6534228d1c331919996b1`.
It witnesses centres `1..6`, not `2..7`; it has only 39 partial support pins
(12 positive and 27 negative), leaves one position per outer cell unpinned, and
adds no 91 centre-link units. See `runner_audit.py` and `runner_audit.json`.

## Reproduction and unresolved status

From this member directory:

```
PYTHONDONTWRITEBYTECODE=1 python3 audit.py
PYTHONDONTWRITEBYTECODE=1 python3 cnf_identity.py independent
PYTHONDONTWRITEBYTECODE=1 python3 cnf_identity.py attached
PYTHONDONTWRITEBYTECODE=1 python3 cnf_identity.py compare
PYTHONDONTWRITEBYTECODE=1 python3 runner_audit.py
LEAN_PATH="../../../lean:../../../lean/replay/.catalogue/lib:$LEAN_PATH" \
  lean Applicability.lean
```

The full 144-case pin/cardinality audit took 0.63 s wall; the representative
formula generations and runner generation each took a few seconds wall. No
SAT/UNSAT/UNKNOWN solve, DRAT production, proof replay, or large pilot was run.
Accordingly there is no measured solving benefit and no new certified exclusion.
The 352 live frozen `(15,14,14,14)` rows remain unfinished, this audit does not
alter the `(15,14,14,14)` wall, and the repository status
`51 <= R(3,3,3,3) <= 62` is unchanged.
