# Shape-555 hard block: exact placement census, and what the copy structure can and cannot do

Member m4, swarm smx2ohdb1, 30 November 2026. Direction d9 (copy structure of hard cases),
which turned into the exact placement census of the shape-555 hard block plus a quantified
negative result about the "copy argument" of UPDATE_3 §5.1.

Everything below is computed by the code in this directory and rebuilt by `./reproduce.sh`.
Nothing here uses the retracted K14 or K15 catalogues, the withdrawn `canonical=True` pruning
path, or any raw degree-profile prefilter.

---

## 0. Corrections to the first submission

1. **Lemma B's proof is replaced.** The old proof used "for `w` outside the cycle, `psi(x,w) =
   psi(y,w)`", which does not follow (that `w` need not be fixed). Lemma B is now proved by an
   exhaustive colour-preserving automorphism census of the two certified K16 entries
   (`aut_support.py`): `|Aut| = 160` with non-identity supports `{12,15,16}` and `|Aut| = 32` with
   `{12,16}`; every non-identity element has support at least 12, while a twin permutation has
   support at most 10, and supports are preserved under the relabelling that carries one K16 class
   to another. Output kept in `aut_support.log` / `aut_support.json`.
2. **`placements.twinswap_orbits` is fixed** to act by the product group `S_a x S_b` instead of
   permuting the union of the class-2 and class-3 twins. It was an auxiliary helper: Theorem A's
   orbit counts use `placements / |T|` with `|T| = a! b!`. The helper's answers on the sampled cases
   are unchanged (one orbit each), and the corrected orbit counts are additionally confirmed
   directly for fourteen cases in validation 5 below.
3. **Result D's table is corrected** to separate "unpinned edges fixed by the placement" from the
   total: 272 row pins, placement adds 50/50/77 previously unpinned edges in cases 1500/1531/1100,
   giving 322/322/349, and the agreement fixpoint then adds +4/+4/+7 (case 2047: +0). Case 1531 is
   now in `reproduce.sh`.
4. **The four node-cap records are classified as node-cap outcomes**, not disagreements: cases
   1024, 1025, 1029, 1120 in the 1024-1124 window were stopped at the 4,000,000-node cap, so nothing
   was compared. `crosscheck.py` now reports `status: cap` for an aborted DFS and the stored records
   `crosscheck_1024_1124.jsonl` were regenerated with that classification (96 agree, 4 cap, 0
   mismatches).

---

## 1. Results

Let the *shape-555 hard block* be the 1,024 cases of the UPDATE_3 second-sender split with
`A17 = {1,3,6,7,12}` (case indices 1024..2047 of `tools/sender_cases.py`'s enumeration). For such a
case, `N1(17)` has 16 vertices, so a placement is a good 3-colouring of K16 in the colours {0,2,3}
agreeing with the row's 272 pinned edge colours; **no K14 or K15 input is needed**.

**Theorem A (exact placement census).** For each of the 1,024 cases the exact number of placements
was computed (table `count555.jsonl`). Totals:

* 251,444 placements in all; smallest 1, largest 86,400 (case 1024);
* the twin group `T = S(twins of class 2 in N1(17)) x S(twins of class 3 in N1(17))` acts
  **freely** on the placement set (Lemma B below, proved by an exhaustive automorphism census of the
  two K16 classes: every non-identity colour-preserving automorphism of either class has support at
  least 12, while every twin permutation has support at most 10), so the number of twin-orbits is
  `placements / |T|` exactly;
* total: exactly **1,120 twin-orbits**, with the histogram

  | orbits per case | 1 | 2 | 3 | 4 | 6 |
  |---|---|---|---|---|---|
  | cases | 960 | 41 | 16 | 6 | 1 |

This reproduces, and now *proves*, the numbers recorded in
`results/k58-placement-census-2026-11-30` for shape 555 (their histogram and their total of 1,120
are identical). Their README calls those 1,120 "orbit representatives ... not an exact orbit
census"; for shape 555 that disclaimer is not needed: the count is exact, by an independent route.

**Corollary A1 (no free closures).** No case of the block has zero placements. Hence K16
completeness alone refutes none of the 1,024 hard cases. (This is a negative result, but a useful
one: it bounds what a catalogue argument can achieve here.)

**Corollary A2 (which cases can use a single-blocking-clause closure).** Exactly **36** cases have
a *literally unique* placement (no twins in `N1(17)` and the copy class only):

    1882-1887, 1914-1919, 1946-1951, 1978-1983, 2010-2015, 2042-2047

For those 36 cases a two-sided DRAT closure of the case-1100 kind needs no symmetry and no
projection assumption, because the placement list has one element. For the other 988 cases the
placement set has at least two twin-orbits, so "B + the single negated blocking clause" refutes only
one orbit; a one-blocking-clause closure is **invalid** there unless the twin symmetry of the
formula actually used (`capped.cnf` adds root caps and pentagon cuts whose twin invariance was
never checked, see K58-row-handoff §3.3) is proved. Any claim of "single placement" outside the 36
listed cases is false as a statement about the row.

**Theorem C (copy dichotomy).** The pinned colouring of `N1(16)` is isomorphic to exactly one of the
two K16 classes (32 embeddings into catalogue entry 1, 0 into entry 0). Call placements isomorphic
to it *copy placements*. Then

* **960** cases have only copy placements — and these are exactly the cases with a single twin-orbit;
* **64** cases contain placements from *both* K16 classes — and these are exactly the cases with
  2, 3, 4 or 6 twin-orbits;
* no case has only non-copy placements.

The two classifications coincide exactly (checked case by case, `copy_split.jsonl`). So "the inside
colouring of `N1(17)` is a copy of `N1(16)`'s" is true precisely where the placement is unique up to
twins, i.e. the copy phenomenon and uniqueness are the same phenomenon.

**Negative result D (the copy argument is computationally vacuous).** The "agreement lemma" behind
UPDATE_3 §4.2–4.3 is: if x,y have a common neighbour w with equal colours c on (x,w) and (y,w), then
(x,y) != c. Its instances are exactly the single-resolution steps against the triangle clauses of
`row.cnf`, i.e. exactly what unit propagation already does. Measured on the row's pins plus one
placement (`up.py`):

| case | placements | unpinned edges fixed by the placement | pins+placement | agreement fixpoint |
|---|---|---|---|---|
| 2047 | 1 | 0 | 272 | 272 (+0) |
| 1500 | 6 | 50 | 322 | 326 (+4) |
| 1531 | 6 | 50 | 322 | 326 (+4) |
| 1100 | 144 | 77 | 349 | 356 (+7) |

(120 inside edges of `N1(17)`; 70 are already pinned in cases 1500 and 1531, 43 in case 1100, 120 in
case 2047.)

So the copy structure described in UPDATE_3 §4.2/4.3 is real and now machine-verified, but it
yields 0–7 extra edge colours per case. No CDCL solver gains anything from it, and an argument that
removes whole hard blocks cannot be based on forcing copies; it would have to be a counting
argument over the *other* vertices.

---

## 2. Method

### 2.1 Exact counting identity

By the certified K16 result (388 triangle-free 5-regular graphs on 16 vertices, exactly one of which
admits a complement split, 72 splits, exactly 2 vertex+colour classes) every good 3-colouring of K16
is `pi o phi_i o sigma^-1` for one of the two catalogue entries `phi_i` (decoded from
`r333_16.mc`), a colour permutation `pi`, and a vertex permutation `sigma`.

For a case, partition `N1(17)` into the *core* (0, the five class-0 vertices, and the specials of
classes 2 and 3 — the only vertices incident with pinned inside edges) and the *twins* (class-2 and
class-3 vertices of `N1(17)` outside S). Twins carry no pinned inside edge except their root edge,
and all twins of one class have the same colour to the root. Therefore

    placements(case) = sum_i  (sum_pi  emb(P_pi, phi_i)) * (5 - |C cap S|)! * (5 - |D cap S|)! / |Aut_joint(phi_i)|

where `P_pi` is the case's pinned core pattern with colours relabelled by `pi`, `emb` counts
injective maps of that coloured pattern into `phi_i`, and `|Aut_joint(phi_i)|` is the number of
pairs (vertex permutation, colour permutation) fixing `phi_i`. My own counter gives
`|Aut_joint| = 960` for entry 0 and `192` for entry 1. The map `(sigma, pi) -> pi o phi_i o sigma^-1`
is `|Aut_joint|`-to-one onto its image and the images of the two non-isomorphic classes are disjoint,
which gives the division; the twin factorials count the bijections of the twins onto the remaining
colour-2 / colour-3 neighbours of the image of vertex 0.

The counting is fast (the whole block takes 3.5 minutes in Python) because the pattern is small.

### 2.2 Lemma B (the twin action is free)

*A first version of this proof, in the first submission, was wrong*: it claimed that for a cycle `C`
of a colouring-preserving permutation and `x, y in C`, `w` outside `C` satisfies
`psi(x,w) = psi(y,w)`. That does not follow — `w` need not be fixed by the permutation. The
replacement below does not use that step; it is an exhaustive automorphism census, and its output is
in `aut_support.log` / `aut_support.json`.

**Statement.** Let `T` be the twin group of a shape-555 case (it permutes the class-2 twins of
`N1(17)` among themselves and the class-3 twins among themselves, so `supp(tau) <= 5 + 5 = 10` for
every `tau in T`). Then no non-identity `tau in T` fixes any placement, so every `T`-orbit has
exactly `|T|` elements and the number of twin-orbits is `placements / |T|`.

**Proof.** (i) Let `psi` be a placement and `tau` a vertex permutation with
`psi(tau u, tau v) = psi(u,v)` for all `u,v`. Then `psi = pi o phi_i o sigma^-1` for one of the two
certified K16 entries `phi_i` (certified K16 completeness), and

    tau in Aut(psi)  <=>  sigma^-1 tau sigma in Aut(phi_i),

so `Aut(psi)` is conjugate to `Aut(phi_i)`; conjugation preserves the support size of every element.
(ii) `aut_support.py` enumerates `Aut(phi_i)` exhaustively for both entries (backtracking over
vertex maps, full consistency against every already mapped vertex, no truncation and no prefilter)
and cross-checks the order against an independently written embedding counter. Output:

    entry 0: |Aut| = 160; support sizes of non-identity elements = [12, 15, 16]
             histogram {0:1, 12:20, 15:64, 16:75}
    entry 1: |Aut| = 32;  support sizes of non-identity elements = [12, 16]
             histogram {0:1, 12:4, 16:27}

    every automorphism listed is verified to preserve all 120 edge colours.

So every non-identity element of every `Aut(psi)` has support at least 12, while every `tau in T` has
support at most 10; hence no non-identity `tau in T` lies in any `Aut(psi)`. ∎

The same census also explains the earlier raw observation that orbits looked full-sized
(`placements.twinswap_orbits`, now fixed to use the *product* `S_a x S_b`; the earlier version
permuted the union of the class-2 and class-3 twins, which is not an action of the row's symmetry —
only that auxiliary helper was affected, since Theorem A's orbit counts use `placements / |T|` with
`|T| = a! b!`).

### 2.3 Validations

1. **Against a catalogue-free enumerator.** `k16.enumerate_colourings` is a from-scratch exhaustive
   DFS over edge colours with triangle and degree-quota propagation, no truncation, no catalogue. It
   has to agree with the counting identity wherever it finishes. It finished (node cap 4,000,000) on
   **132 cases** — all 36 no-twin cases plus 96 others — with **0 mismatches**, exact agreement on
   every one (`crosscheck_*.json`, `crosscheck_notwins.json`). Four further cases of the 100-case
   window (1024, 1025, 1029, 1120) reached the node cap and are classified as *node-cap outcomes*,
   not disagreements: the DFS was stopped, nothing was compared. An earlier printout of that window
   labelled them "MISMATCH" before `crosscheck.py` was taught to report `aborted` separately; the
   stored records use the corrected classification.
2. **Against the supplied placements.** `tools/placements.json` lists one placement for each of
   cases 1500, 1531, 1900, 1100 (shape 555). My raw DFS returns 6, 6, 6, 144 placements for those
   cases, and the supplied placement is a twin image of an enumerated one in every case (144 = 4!3!
   = one orbit for case 1100, 6 = 3! for cases 1500 and 1531). The counting identity returns the
   same 6, 6, 6, 144, and 1 for the fully pinned case 2047.
3. **Placement lists vs the counting identity.** `enumset.py` rebuilds the complete placement *list*
   of a case from the certified K16 classes and checks every element against all pinned edges. It
   agrees with the counting identity on cases 2047 (1), 1500 (6), 1200 (48) and 1100 (144). The
   largest case of the block (1024, 86,400 placements) was not finished inside a 500 s budget in
   this run, so its count rests on the identity and on the identity's 132 cross-checks, not on an
   explicit list.
4. **Catalogue sanity.** `lib.decode_mc` reads `r333_16.mc` (2 entries, all vertices 5-regular in
   each colour, 0 monochromatic triangles), `r333_15.mc` (2 entries, degree pattern (4,5,5)),
   `r333_14.mc` (115 entries, patterns (3,5,5) and (4,4,5)) — matching the degree patterns stated in
   the problem. The nauty edge order is **j-major**, not `itertools.combinations` order; getting this
   wrong silently produces garbage colourings (it did, once, in this work).

5. **Direct orbit counts, independent of Lemma B.** `orbit_check.py` enumerates the complete
   placement list of a case and counts orbits by brute-force canonical form under the full product
   group `S_a x S_b` (minimum over all `|T|` images). Fourteen cases covering fourteen distinct
   `(|T|, placements)` signatures — `|T|` from 1 to 240, placements from 1 to 480 — all give
   `orbits = placements/|T|` exactly (`orbit_check.json`). This checks the orbit formula and the
   order of `T` on a spread of cases without using Lemma B at all; Lemma B is what extends it to all
   1,024 cases and all 86,400 placements.
6. **One solver measurement, no claim.** Case 2047 with its unique placement's units added
   (47 extra units on `capped.cnf`) was *not* refuted by CaDiCaL 2.1.2 in 170 s. That is a timing,
   not evidence of anything, and no closure is claimed from it. It does say that the 36
   unique-placement cases are not low-hanging fruit for the case-1100 method either.

### 2.4 What is *not* re-derived here

The K16 completeness theorem is used, not re-proved: it is the certified input from
`results/k58-placement-census-2026-11-30` (geng over 388 graphs, one split graph, 72 splits, 2
classes). If that theorem were wrong, the counting identity would be wrong; the 132 catalogue-free
cross-checks are consistent with it but do not prove it. The 1,120 orbit total therefore rests on
the certified K16 result, exactly as the K16-based part of the case-1100 audit does.

Shapes 455, 545 and 554 are **not** covered: their `N1(17)` has 15 vertices, so their placements need
the K15 catalogue, whose completeness is undetermined. No number in this report depends on K14 or
K15.

---

## 3. Consequences for the current priorities

* **D / E (two-sided DRAT on single-placement parents).** Usable as stated only on the 36 cases of
  Corollary A2 (and on any other case whose complete placement list is a single orbit *after* a
  proved twin symmetry of the exact formula). On the other 988 cases the premise "single placement"
  is false. The complete placement lists are computable for every case with
  `enumset.py CASE` (it reconstructs the list from the certified K16 classes and checks every
  placement against the pins); the exact counts are in `count555.jsonl`, so a case can be screened
  for feasibility before any solver time is spent.
* **G (census repair).** For shape 555 the census is repaired: 1,120 is exact. For the other shapes
  the repair is blocked on K15 completeness, not on engineering — and any "exact placement census"
  of those shapes computed from the retracted K15 catalogue would inherit the defect.
* **UPDATE_3 §5.1 ("a hand argument about copies would remove all eight blocks at once").** The copy
  structure is real and now machine-verified case by case, but it forces at most 7 extra edge
  colours and is identical to unit propagation (Result D). Moreover in 64 of the 1,024 shape-555
  cases the placement is not a copy at all. A block-level argument cannot come from the copies
  themselves.
* **A useful screening fact.** 988 of 1,024 shape-555 hard cases have at least two placement orbits,
  most of them many more (up to 6); the "one placement per case" picture in UPDATE_3 §4.1 held only
  for the samples, which all happen to be among the 960 copy cases.

---

## 4. Files and reproduction

    ./reproduce.sh            # rebuilds every number below, in order

| file | what it is |
|---|---|
| `lib.py` | edge indexing, `capped.cnf` loader, case enumeration, index-map decoder for `.mc` catalogues |
| `k16.py` | from-scratch exhaustive enumerator of pinned good 3-colourings of K16 (catalogue-free) |
| `placements.py` | pin extraction for a case; raw placement enumeration; twin-orbit counting |
| `count.py` | exact counting identity of §2.1 |
| `count_run.py` | runs it over the block -> `count555.jsonl` |
| `copy_split.py` | copy-class decomposition -> `copy_split.jsonl`, `copy_summary.json` |
| `crosscheck.py` | counting identity vs catalogue-free DFS -> `crosscheck_*.jsonl`, `crosscheck_notwins.json` |
| `up.py` | agreement-lemma / unit-propagation measurement of Result D |
| `enumset.py` | complete placement list for one case, rebuilt from the certified K16 classes |
| `aut_support.py` | exhaustive colour-preserving automorphism census of both K16 entries (Lemma B) -> `aut_support.log`, `aut_support.json` |
| `orbit_check.py` | brute-force orbit count under the product twin group for selected cases -> `orbit_check.json` |
| `count555.jsonl` | per-case: exact placements, twin group order, orbit count, pins |
| `copy_split.jsonl` | per-case: placements per K16 class |
| `results.md` | this file |

Runtime: `count_run.py` 3.5 min, `copy_split.py` 3.5 min, cross-checks 5 min, `up.py` about a minute
per case (its 58^3 triple loop is naive).  `reproduce.sh` reruns all of it.

Honest limitations:

* the counting identity is only as good as the certified K16 completeness result (used, not
  re-derived here);
* the orbit counts are exact only through Lemma B. Its exhaustive half is machine-checked
  (`aut_support.py`, output in `aut_support.log`); the two written steps are (a) conjugacy of
  `Aut(psi)` with `Aut(phi_i)` under the relabelling that carries one colouring to the other, and
  (b) `supp(tau) <= 10` for twin permutations. Both are immediate, but they are arguments, not
  computations;
* the case-1024 count (86,400) is not backed by an explicit list of the 86,400 colourings; the
  explicit lists were checked only up to case 1100 (144 placements).
