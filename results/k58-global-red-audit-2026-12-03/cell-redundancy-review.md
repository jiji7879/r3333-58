# Direction 4 — gate semantics and real strength of the 2,016 pair clauses and 1,092 triple bounds

Member m4, swarm smx7fp1lm.  All numbers below were recomputed here from the
archive `attachments/session-43ss/K58_14b_global_red_certificate.zip`
(all 32 payloads pass the shipped `SHA256SUMS`) and from the shipped base
formula. Nothing is inferred from solver timeouts.

## 0. Encoding, read off the base CNF itself

`14b_111_global_continuation.cnf.gz` decompresses to 377,437 variables /
938,442 clauses with

    sha256 = 84c7d6cd824d486fc68486b5cd70e86368ba1089ef1ebd9d8e6518ace7325481

which is simultaneously the `round3solve.json` `input_sha256`, the
`pair-build.json` `input_sha256` and the `triple-build.json` `base_sha256`.
So the "new base continuation SHA" claim is verified.

Pair `{a<b}` owns variables `1+4i .. 4+4i` with `i = a(115-a)/2 + b-a-1`; slot
0 is **red** (the critical colour at vertex 0) and slots 1,2,3 are the T0
colours 1,2,3.  Verified from the unit clauses, which pin

* `(0,h)` to slot 0 for the fifteen marks `h = 1..15`;
* `(0,v)` to slot c for the cell `X_c` = 16-29 (c=1), 30-43 (c=2), 44-57 (c=3);
* the cell's own slot to **false** on all `3 * 91` cell-internal pairs
  (cell 16: slot 1, cell 30: slot 2, cell 44: slot 3).

Hence inside cell `X_c` every pair may take only the three colours
`{red, u_c, v_c}` — exactly the T0 cell semantics.  No cell-internal pair has
its red value pinned: `red` is free on 91 pairs per cell, so the pair/triple
clauses are not saturated by units.

## 1. The two gate lemmas

Throughout, a *good colouring* is a 4-edge-colouring of `K_58` with no
monochromatic triangle; then every colour class, red included, is
triangle-free.

**Lemma A (two anchors).**  Let `a,b` be two vertices of one cell `X_c` with
`ab` non-red, and let `L` be any subgraph of the graph of non-red edges on
vertices of `X_c \ {a,b}` that are non-red to both `a` and `b`.  If `K_2 ∨ L`
admits no edge 2-colouring with a monochromatic triangle, then in every good
colouring at least one edge of `K_2 ∨ L` is red.

*Proof.*  Suppose not.  Then all `|E(L)| + 2|V(L)| + 1` pairs of `K_2 ∨ L` are
non-red, so each carries one of the two remaining cell colours, say blue/green,
and `ab` is blue or green; interchange names so `ab` is green.  Classify
`x ∈ V(L)` by the ordered pair of colours `(ax, bx)`:
`A = (blue,blue)`, `B = (blue,green)`, `C = (green,blue)`.
There is no `(green,green)` vertex, because `ab` is green.  Then
(i) two vertices of `B` are not adjacent in `L`: `ax=ay=blue` and
`bx=by=green` force `xy` to be neither blue (triangle `a x y`) nor green
(triangle `b x y`); the same for `C`; so `B`, `C` are independent in `L`.
(ii) if `x,y ∈ A` are adjacent, triangle `a x y` (two blue spokes) forces
`xy` green; and if that edge lies in a triangle `xyz` of `L`, then `z ∈ A`
gives three green edges, `z ∈ B` forces `xz` green (triangle `a x z`, both
spokes blue) and `yz` green (triangle `a y z`), and `z ∈ C` forces `xz` green
(triangle `b x z`, both spokes blue) and `yz` green (triangle `b y z`) — in
every case a green triangle.  So `A` is independent in `L_△`, the graph of
edges of `L` that lie in a triangle of `L`.
Conversely, given a partition `V(L) = A ⊔ B ⊔ C` with those two independence
conditions, colour every edge incident with `A` green, every `B`–`C` edge blue
(no other edges of `L` exist, since `B` and `C` are independent), and give
`x ∈ A, B, C` the spokes `(blue,blue)`, `(blue,green)`, `(green,blue)`.  Every
triangle using an anchor has a blue and a green spoke; every green triangle
needs two vertices of `A` and hence an `A`–`A` edge in a triangle; every blue
triangle needs two `B`–`C` edges with a repeated part.  So no monochromatic
triangle occurs.  ∎

(The shipped `PROOF.md` sentence "every edge incident to `A` inside `L` is
forced green because its endpoints share a blue anchor" is imprecise — that
argument applies only to `A`–`A` edges; the `A`–`B` and `A`–`C` edges are
forced green by the *other* anchor's blue spokes, which is what the proof above
uses.  The criterion itself is correct.)

`pair_filter.split_possible` implements exactly the criterion: its `strong`
set is `L_△`, and only class `A` receives the weaker prohibition.  I
re-verified it against exhaustive edge-colouring of `K_2 ∨ L` on all 156
isomorphism classes of graphs on at most 6 vertices, and against the shipped
`split_possible` on all 1,249 classes on at most 7 vertices.

**Lemma B (triple bound).**  Let `a,b,c` be a red-independent triple in one
cell and let `X` be the set of cell vertices non-red to all three.  Then
`|X| ≤ 4` in every good colouring.

*Proof (the shipped one, corrected).*  Two of the three edges of `abc` share a
colour; name it blue and put `a` at their common vertex, so `ab = ac = blue`
and `bc = green`.  For `x ∈ X`, `ax` is blue or green; if `ax` were blue then
triangles `a b x`, `a c x` force `bx, cx` green and then `b c x` is
monochromatic green.  So `ax` is green.  For each `x` there is at least one
anchor `p ∈ {b,c}` with `xp` blue (else `bx, cx ∈ {red, green}`, not both
green).  Assign `x` to such a `p`.  Two vertices `x,y` assigned to the same `p`
have `ax, ay` green and `xp, yp` blue, so `xy` is green (triangle `a x y`),
blue (triangle `p x y`) or red: it must be red.  Each part is therefore a red
clique of the cell, hence has at most two vertices because red is
triangle-free.  ∎

Two honest qualifications.  (i) The last sentence needs red triangle-freeness,
which holds in a good colouring but is *not* a global T0 premise by itself.
(ii) The assignment step assumes each `x ∈ X` has a blue spoke; the shipped
text does not justify that.  I therefore checked the statement independently of
any case analysis: for the **pure** cell semantics (273 variables: one of
`red,u,v` per pair of a 14-set, 1,456 clauses; every triple refuted in each
colour) I ran all 364 red-free triples against all `C(11,5) = 462`
five-subsets of the remaining vertices — 168,168 queries, all UNSAT.  So
`|X| ≤ 4` is a true statement about every 3-colouring of `K_14` with no
monochromatic triangle, and Lemma B does not need the base formula at all.

## 2. The decisive check: both filters are already implied by the base CNF

The cell-local part of the base (all clauses internal to one cell's 4×91
variables) has 1,351 / 1,236 / 1,291 clauses in cells 16 / 30 / 44.  For each
cell I rebuilt the *ideal* local constraint — one colour per pair out of the
three available, and no monochromatic triangle in each of those three colours
(1,456 clauses) — and checked every one of its clauses by unit propagation
against the cell-local base clauses: **all 4,368 refuted, none open**.  So the
base CNF contains the exact cell semantics, reconstructed, not merely a
relaxation of it.

Consequently, and this was verified directly:

* Pair clauses: for **all 2,016** shipped transported clauses and each of the
  three cells, the cell-local base clauses together with the negation of the
  clause are UNSAT — 2,016 checks with CaDiCaL and the same 2,016 again with
  Glucose.  Every pair clause is entailed by the cell-local part of the base.
* Triple bounds: for **all 1,092** triples and **all 462** five-subsets of the
  remaining eleven cell vertices, the cell-local base clauses plus "triple
  red-independent" plus "these five vertices are non-red to the triple" are
  UNSAT — 491,568 checks.  (28 triples have a red-independent guard that the
  base already forbids; those clauses are vacuous in the base.)

**Theorem (redundancy).**  In the shipped 938,442-clause base, every one of the
2,016 pair clauses and every one of the 1,092 triple bounds is a logical
consequence of a sub-formula of the base.  Adding them cannot change
satisfiability, and no UNSAT or UNKNOWN outcome on the enlarged formulas can
be attributed to them.  The 400,000-conflict pilots are therefore not a
measurement of the filters; the shipped sentence "their SAT-search benefit has
to be measured" should be read as "they have no logical benefit here".

The transport is sound but not tight: `transport.py` applies only the 84 affine
maps `z ↦ a·z+b (mod 14)`, `a ∈ {1,3,5,9,11,13}`, of a cell; every bijection of
a cell preserves Lemma A, so the full family is `Sym(14)`-sized, and the
shipped 2,016 clauses realise only three of the six abstract obstruction types
that exist (see §4).  Regenerating `pairs.cnf.gz` and `triples.cnf.gz` from the
hashed base reproduces the shipped digests exactly:
`361966ab…388d9d` (2,016 rows, 377,437 vars, 940,458 clauses) and
`52f2f102…9678b1` (1,092 triples, 430,945 vars, 1,036,722 clauses).

## 3. Do the clauses add real constraints?  Yes, but not to this formula

`graph.json` is 15-regular on 58 vertices (every degree exactly 15), has **no**
red triangle, maximum red codegree 12 — and **all eight** shipped witness
clauses are FALSE in it (all 27/30/32 of their pairs are non-red edges of that
graph).  So the pair clauses are *not* consequences of the dense-red conditions
(degree, triangle-freeness, codegree) under which the global red search runs;
they carry genuine four-colour content.  This answers the question in the
direction: the filters do constrain full four-colourings rather than only dense
red configurations — but the base CNF already constrains exactly the same
thing, so the value would be propagation and clause learning, not strength.

## 4. The pair family is a sample, not a catalogue

Enumerating all graphs up to isomorphism with `nauty-geng` (cross-checked
against exhaustive join colouring on ≤ 6 vertices and against
`split_possible` on ≤ 7) gives the **complete** list of edge-minimal pair
obstructions on at most 8 vertices — six isomorphism types of core
(non-isolated part):

| core | edges | obstruction clause |
|---|---:|---|
| `K_4` | 6 | "no red-free 4-set in a cell" |
| 6 vertices | 10 | |
| 7 vertices | 12 | the shipped nine-vertex obstruction |
| 8 vertices | 13 | |
| 8 vertices | 14 | |
| 8 vertices | 15 | |

The eight shipped witnesses realise only three of them: six are the 7-vertex,
12-edge type (anchors `(19,25)`, `(16,23)`, `(27,29)`, `(20,25)`, `(24,26)` in
cell 16 and `(38,42)` in cell 44) and two are the 8-vertex 13- and 15-edge
types (anchors `(30,33)`, `(32,35)` in cell 30).  Each is edge-minimal, so the
shrink in `obstruction()` did its job, but the transported family contains no
instance of the `K_4`, 6-vertex-10-edge or 8-vertex-14-edge types, and the
9-vertex minimal types were not enumerated (each `geng 9` pass costs roughly
twenty minutes at this implementation, and a 9-vertex type would give a clause
with at most 32 literals, of the same order as the shipped ones).

## 5. Where the missing linkage actually is

Both filters are statements about one cell's internal colouring.  Neither
mentions the twelve free marked supports, the three prescribed supports, the
15 red edges at each mark, or shared colours in the marked links — and the base
CNF contains the cell constraint *exactly*.  So no amount of extra cell-local
pattern transport can strengthen this formula; the residual hardness is the
cross-cell and marked-support linkage, and the honest next artefacts are

1. an exact cell test (`verify.py`'s `bicolour`, cheap on 14 vertices) in the
   proposed red-graph loop instead of the pair relaxation, and
2. clauses that tie cross-cell red edges to the marked supports (the Hall /
   matching side) rather than more cell patterns.

## 6. Files

* `gate.py` — encoding recovery, unit analysis, ideal cell constraint, UCP
  implication test of all 1,456 ideal clauses per cell (`gate_local.json`).
* `pairclauses.py` — witness reconstruction from the clause literals, dense-red
  test on `graph.json`, orbit regeneration, all 2,016 pair-clause UNSAT checks.
* `checkall.py` — all 1,092 × 462 triple-bound checks and the Glucose re-run.
* `puretriple.py` — the pure-semantics triple-bound check (no base CNF).
* `catalogue2.py` — exhaustive minimal-obstruction catalogue with `nauty-geng`,
  cross-validated against `pair_filter.split_possible` and against exhaustive
  join colouring.
* `regen/` — regenerated `pairs.cnf.gz` / `triples.cnf.gz` and their digests.

Honest scope: everything above is a statement about the shipped base CNF and
about cell-local colourings.  The placement `38d/120:14b/111` is not closed,
no global red or four-colour search was run, and no UNSAT claim is made.
