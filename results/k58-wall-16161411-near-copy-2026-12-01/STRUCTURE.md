# Row `06861a3df60c…` (16,16,14,11): independent decode, critical-degree audit, and a single-clause row reduction

**Status: the row remains OPEN.** No row-level or cover-level claim is made here. Everything below
is checked against the exact frozen first-tier parent (SHA-256
`90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae`, 19,533 vars, 184,335 clauses,
3,493,016 bytes), which I rebuilt byte-identically from `.scratch/k58/case-ledger.jsonl.gz` and the
frozen encoder with `full_root=False, tables=True, total_critical=True`.

Scripts and artefacts: `work/rebuild_parent.py`, `work/decode.py`, `work/decompose.py`,
`work/trace_extra.py`, `work/structure.py`, `work/cardcheck.py`, `work/up.py`, `work/geometry.py`,
`work/symmetry3.py`, `work/final_checks.py`, `work/extra_labelled.json`,
`work/overlap_clauses.json`, `work/parent_plus_Clause18.cnf`.

## 1. Parent identity

* Ledger row (exact): `branch 38`, `family {profile [16,16,14,11], root_kinds [T,U,-,-], arm 1,
  mark_position 0, marked_size 15, marked_kind T, root_position 7}`, `placement [0,0,0]`,
  `charge 7`, `status OPEN`.
* The ledger row carries **no** recipe flags (`row["tables"]` raises `KeyError`). The recipe is an
  external parameter; with `(tables,total_critical,full_root)=(True,True,False)` the rebuild gives
  exactly `90d06e32…`, 3,493,016 bytes, `p cnf 19533 184335`, and equals the stored
  `.scratch/k58-row-16161411/plain-ca2/parent.cnf` byte for byte. Of the eight flag combinations only
  this one matches the required hash.
* Clause map (1-based): base `1..134995`; units `134996..135433` (438 units: 396 positive, 42
  negative); extras `135434..184335` = 31 guarded cardinality blocks, 15 support blocks of 1793
  clauses each (`x=18..32`), and the two final cardinality requirements (`183950..184054` for the 15
  arm guards, `184055..184335` for all 31 guards).

## 2. Colour assignment, class layout, `Z`

Colour `c` is carried by block `c`; root `0` has colour `c` to every vertex of block `c`:

| block | vertices | root colour | template |
|---|---|---|---|
| 0 | 1–16 | 0 | `T`, palette {1,2,3}: 40 colour-1 internal edges, every vertex colour-1 degree exactly 5 |
| 1 | 17–32 | 1 | `U`, palette {0,2,3}: **zero** colour-1 internal edges (a colour-1 independent 16-set) |
| 2 | 33–46 | 2 | free |
| 3 | 47–57 | 3 | free |

* `Z_0 := N_1(0) = block1` exactly (16 positive units).
* `Z_17 := N_1(17) = M = {0,1,3,7,12,33,34,35,36,37,47,48,49,50,51}`, **15** vertices: 14 positive
  units plus the root edge `col(0,17,1)`, and 42 negative units `¬col(17,y,1)` for the other 42
  vertices. `M` is the marked 15/T set (internal edges in colours {0,2,3}); `M` meets block 0 in
  `{1,3,7,12}`, block 2 in `{33..37}`, block 3 in `{47..51}`.
* Forced-non-colour-1 graph (from the units): its maximal cliques have sizes 16, 15, 6, 5, 2. The
  **only** ones of size ≥ 7 are `block1` (16) and `M` (15). So the only structurally available
  Theorem-C carrier sets are these two.

## 3. Guards: yes, the parent really does force 15/16 critical degrees — for senders

* 438 units; the extras create 31 guards: `x=1..16` (ids 6613, 6814, 7193, …, 11586) and `x=18..32`
  (ids 11965, 12456, …, 18839). `x=17` gets **no** guard: `needed = 14-14 = 0` because its 41
  candidate edges are already fixed, so `d_1(17) = 15` exactly.
* Each guard `g_x` implies "at least 14 of the 41 literals `col(x,y,c)` with `y` outside `x`'s own
  colour class" (`y ≠ 0`; the root edge is *not* among the candidates). For `x∈{18..32}` the 41
  candidates are exactly blocks 0, 2, 3.
* The cardinality encodings were verified semantically and tightly for all 31 guards
  (`work/cardcheck.py`, all 31 pass): `g ∧ (≤bound−1)` UNSAT, `g ∧ (≥bound)` SAT,
  `¬g ∧ (≤bound−1)` SAT, `¬g ∧ (all candidates)` SAT. So the guards are neither vacuous nor
  over-strong, and the polarity is right.
* Hence `g_x` true ⇒ `d_1(x) = 1 + #{colour-1 neighbours among the 41} ≥ 15`, while `d_1(x) ≤ 16`
  because the base clauses forbid monochromatic triangles and `R(3,3,3) ≤ 17`. **So `g_x` ⇒
  `d_1(x) ∈ {15,16}`.** The upper bound is *not* a clause; it is a theorem about every model.
* The parent requires **at least 6 of the 15 arm guards** (`183950..184054`, vars up to 19383). The
  "all 31 guards ≥ 6" requirement (`184055..184335`) is weaker, because its selector list contains
  the 15 arm guards, so it is redundant. Net guarantee: vertex 17 has `d_1 = 15`, and at least six
  vertices of `{18..32}` have `d_1 ∈ {15,16}`. The block-0 guards give the analogous statement in
  colour 0 (`d_0(x) ≥ 15` when `g_x`).

## 4. How Theorem C can — and cannot — be applied here

**Geometry A (direct analogue of row00457, but with |Z| = 15).** `x0 = 17`, `c = 1`, `Z_0 = M`,
`|Z_0| = 15`. Partners must lie in `block1\{17}` (the only large forced colour-1 independent set).
The overlap hypothesis `|Z_i ∩ Z_0| ≥ 15` then means **full containment** `M ⊆ N_1(x_i)`; the
encoding is a **single 15-literal clause** per partner
`C_x = ⋁_{z∈M} ¬col(x,z,1)`, equivalent (one literal is the negation of a unit) to the 14-literal
clause `⋁_{z∈M\{0}} ¬col(x,z,1)`. The validated "16 fifteen-subset clauses for |Z| = 16" family of
row00457 **does not transfer**: with `|Z| = 15` the one-clause-per-`z` construction encodes "at most
13", and "at most 14" is the single clause above.

**Geometry B (cross).** `x0 = 0`, `Z_0 = block1` (16, fully fixed by units), partners from `M\{0}`
(14 vertices, pairwise forced non-colour-1 and non-colour-1 to 0). Here the overlap `≥ 15` is "at
most one miss out of 16", i.e. exactly the validated 16×15-literal family. It needs three partners
under the accepted theorem. Geometry A needs only two, and — see §5 — only one.

**What is *not* available.** No overlap clause of either geometry is a consequence of the parent at
propagation level: all 15 Geometry-A clauses and all 224 Geometry-B 15-subset clauses fail RUP
(`work/up.py`: UP from the units plus the negated clause closes with 1990 assigned literals and no
conflict). Level-0 propagation from the 438 units decides nothing new: no guard, no auxiliary
literal, no additional edge colour; 1653−396 = 1257 edges keep no fixed colour (matching the
existing audit). So the overlap content is genuinely new information; it cannot be read off the
guard/degree layer.

## 5. Theorem C″ and a single-clause, satisfiability-preserving reduction

Use the accepted lemma from `results/k58-near-copy-theorem-2026-11-30/theorem-c-proof.md` (eq. (2)):
for distinct `q,p` with `col(q,p) = d ≠ c`, `d_d(q) ≤ 11 + |Z_p \ Z_q|`.

**Theorem C″.** Let `x0` be a vertex of a good 4-colouring of `K58` with `|N_c(x0)| = 15`, and let
`x1 ≠ x2` satisfy `col(x0,xi) ≠ c`, `col(x1,x2) ≠ c`, and `N_c(x0) ⊆ N_c(xi)` for `i = 1,2`.
Then no such colouring exists.

*Proof.* `m_i := |N_c(xi)| ≤ 16`. Containment gives `|Z_i \ Z_0| = m_i − 15 ≤ 1` and
`|Z_0 \ Z_i| = 0`. Let `d_i = col(x0,xi) ≠ c`. By the lemma, `d_{d_i}(x0) ≤ 11 + 1 = 12`.
The three non-`c` classes at `x0` partition the `58−1−15 = 42` vertices outside `{x0} ∪ Z_0`.
If `d_1 ≠ d_2`, then `42 ≤ 12 + 12 + 16 = 40`, a contradiction; so `d_1 = d_2 = d`.
Then the three non-`c` classes at `x1` partition at least `57−16 = 41` vertices, and the lemma gives
`d_d(x1) ≤ 11 + |Z_0 \ Z_1| = 11` and `d_a(x1) ≤ 11 + |Z_2 \ Z_1| ≤ 11 + (|Z_2\Z_0| + |Z_0\Z_1|) = 12`
for `a = col(x1,x2)` (which is neither `c` nor `d`). Hence `41 ≤ 11 + 12 + 16 = 39`, a contradiction. ∎

**Row instance.** `x0 = 17`, `c = 1`, `Z_0 = M` (15), and any two distinct `x1,x2 ∈ {18..32}`:
`block1` is colour-1 free, so the two non-colour-1 conditions are unit-forced, and the only
non-unit hypothesis is containment. Therefore

* `parent + C_x` UNSAT for a single `x ∈ {18..32}` ⇒ the row is UNSAT (C″ with `x` and any other
  member of its symmetry orbit, §6);
* if the row is satisfiable, some model has `C_x` true (otherwise containment for `x` and `σ(x)`
  contradicts C″), so `parent + C_x` is SAT.

So `C_x` is a **satisfiability-preserving strengthening**: one run decides the row. Exact clause for
`x = 18` (14 literals; `col(18,0,1)` is a unit, so the full 15-literal form is equivalent):

```
-294 -730 -1554 -2494 -3550 -3554 -3558 -3562 -3566 -3606 -3610 -3614 -3618 -3622 0
```

Target file `work/parent_plus_Clause18.cnf`: 184,336 clauses, 3,493,100 bytes, SHA-256
`e6943dd2e35b562348c3c67dc96a8dcea2819534a21876471a06f9e3bd471305`. No solver run was made on it
in this direction; it is the single decisive job for a proof.

## 6. Symmetry: one refutation is enough

`Stab_{Aut(U16)}(17)` has order 10 and acts on `{18..32}` with three orbits
`{18,25,27,29,32}`, `{19,20,24,28,30}`, `{21,22,23,26,31}`, fixing blocks 0, 2, 3 and `M` pointwise.
Machine-checked (`work/symmetry3.py`): the fixed colouring is invariant; the candidate sets of
block-0 guards are invariant as sets and those of block-1 guards map to `σ(x)`; the bounds are
equal; the guard sets are invariant. Hence `C_x` and `C_σ(x)` are equivalent given the parent, and a
single overlap refutation supplies two distinct full-containment partners. (The generated *clause
order* is not equivariant — sequential counters are order-dependent — but the constraint family is,
which is what the model-transfer argument uses.)

## 7. Honest limits

* Theorem C″ is a hand proof, a specialization of the accepted Theorem C argument; it is not
  kernel-checked here. Its two decisive inequalities are `42 > 40` and `41 > 39`.
* The `tables=True` layer forces `N_1(x) ∩ block0` to be one of 112 allowed supports (96 four-sets,
  16 five-sets), i.e. of size 4 or 5. That *size* restriction is not obviously implied by the plain
  row semantics (blocks 2 and 3 are free, so an `x` could a priori have 0–3 colour-1 neighbours in
  block 0), so a proof that uses the support layer proves a strengthening. The semantically minimal
  decisive target is the same parent with `tables=False` plus the one clause: SHA-256
  `e879d5baf41e55aa…` (17,853 vars, 157,440 clauses, 3,093,281 bytes). C″ uses only the units, the
  triangle clauses and the one clause, so it applies to either variant.
* Any UNSAT of the one-clause target must still pass an exact set-delta review against the global
  ledger before it counts as a frozen-cover row.

## 8. What a smarter next attempt should do

1. Run native CaDiCaL 2.1.2 on `work/parent_plus_Clause18.cnf` (DRAT, trusted checker). UNSAT ⇒
   certified row exclusion under §7's caveat; OPEN at cap ⇒ honest OPEN, not evidence. Do not run
   the three-partner variant of Geometry A: C″ needs one clause, not three.
2. If the tables layer is not trusted, rerun the same single clause on the `tables=False` parent.
3. If a model appears, it is a model of the row's semantics — that is a counterexample, not an OPEN.

## 9. Bounded measurement actually made (this direction)

Exactly one solver job was made, on the decisive new encoding of §5 (not a repeat of the recorded
180 s / 600 s bare-parent attempts):

| target | engine | budget | wall | result |
|---|---|---|---|---|
| `work/parent_plus_Clause18.cnf` (parent + the single 14-literal clause) | native CaDiCaL 2.1.2, `--seed=0 -t 600` | 600 s | 600.01 s | **UNKNOWN (OPEN)** |

Input SHA-256 `e6943dd2e35b562348c3c67dc96a8dcea2819534a21876471a06f9e3bd471305`, 3,493,100 bytes,
184,336 clauses. The produced DRAT trace (1,005,323,617 bytes) was **incomplete** (the run hit the
wall cap); it was not given to `drat-trim`, is not evidence, and has been deleted after recording.

**So the row stays OPEN.** This says nothing about the row either way: a 600 s cap is not a theorem,
and it is not a repeat of the earlier durations — it is the first run of the satisfiability-preserving
single-clause form. If anything, it says the one-clause reduction does not by itself make this row
easy for CaDiCaL at 600 s.

Also measured (propagation only, no solver): the 105 pairwise Theorem-C″ consequences `C_x ∨ C_y`
(x,y ∈ {18..32}) are **not** RUP either, and note that the clause-literal sets themselves are
inconsistent with the parent when assumed negatively (x cannot be non-colour-1 to all of M), so no
free propagation shortcut exists from the overlap side.

## 10. One-paragraph answer to the three questions of direction (1)

* **Which vertices play `x0..x3`?** `x0 = 17`, and `x1,x2,x3` are any three distinct vertices of
  `{18..32}`; `block1 = {17..32}` is the unique large forced colour-1 independent set, and the only
  other is `M` itself (size 15). A cross configuration with `x0 = 0`, `Z_0 = block1` (16) and
  partners in `M\{0}` also exists and is the one that reproduces the row00457 "16 fifteen-subset"
  shape verbatim.
* **What is `Z` here?** `Z = Z_17 = N_1(17) = M`, the marked 15/T set, **15** elements — one short of
  row00457's 16, and one of the 15 is the root `0`. The at-most-14 complement therefore collapses
  from sixteen 15-literal clauses to a single clause; the row00457 family cannot be reused as-is.
* **Do the guards force 15/16 critical degrees?** Yes, for every vertex whose guard is true:
  the guard gives ≥ 14 colour-1 neighbours among the 41 non-class vertices, the root edge adds one,
  and `R(3,3,3) ≤ 17` caps `d_1` at 16. The parent therefore guarantees `d_1(17) = 15` and at least
  six critical senders in `{18..32}` — but it says nothing about their overlaps with `M`, which is
  exactly the missing (and non-propagational) ingredient.

## 11. Certified subcase refutations: two simultaneous containments are impossible

Adding the 15 units `col(x,z,1)` (`z ∈ M`) for a vertex `x` assumes that `x` fully contains `Z_17`.
For **two** such vertices the parent is UNSAT, and this is machine-checked end-to-end: build
`parent.cnf` + the units, run native CaDiCaL 2.1.2 with DRAT, then `drat-trim` on that exact file.
These are direct instances of Theorem C″ (both parties in `block1\{17}`, `M` fixed pointwise).

| pair (x,y) | orbits | solver | `drat-trim` | CNF SHA-256 (prefix) | DRAT bytes |
|---|---|---|---|---|---|
| (18,25) | within O1 | 0.13 s | **VERIFIED**, 0 RAT | `d7248165…` | 866,593 |
| (18,19) | O1 × O2 | 1.12 s | **VERIFIED**, 0 RAT | `f3e77554…` | — |
| (18,21) | O1 × O3 | 1.08 s | **VERIFIED**, 0 RAT | `de5a4bbe…` | — |
| (19,20) | within O2 | 1.16 s | **VERIFIED**, 0 RAT | `9dbbd6c6…` | — |
| (21,22) | within O3 | 0.98 s | **VERIFIED**, 0 RAT | `758a0d0d…` | — |
| (19,21) | O2 × O3 | > 25 s | not obtained | — | — |

The retained certificate is `work/parent_contain18_25.cnf` (3,493,218 bytes, 184,365 clauses,
SHA-256 `d7248165324f6f4ef4299d6b16102c0e8bcf0ca3b0f14653cb727c5caa06c595`),
`work/contain18_25.drat` (SHA-256 `db53340aabea508fb8bbe951d765eef591bb06c9e01ed738cc1ff273eb289557`)
and `work/trim_contain18_25.log` (`s VERIFIED`, core 2406/184365 clauses, 2117 lemmas, 0 RAT).
The other five certificates' hashes are in `work/paircerts/representatives.json`. By the verified
symmetry of §6 the five certified orbit-pair types cover 80 of the 105 pairs of `{18..32}`; only the
O2 × O3 type is uncertified.

This is **not** a row exclusion — it is exactly one half of the C″ contradiction. It does show the
row cannot be closed without forcing at least one containment, and that the "two containments" half
is cheap and certified.

## 12. Second bounded run (strengthened target)

`parent + C_18 +` the 91 certified pair clauses `C_x ∨ C_y` over `{19..32}` ("at most one of
19..32 fully contains `M`"; clauses implied by §11, so the target is equivalent to `parent + C_18`):
184,427 clauses, SHA-256 `fe1a70e3be23d4d7a4fd89eb61eb572cfe09770bd2fb6d82c66cefada4868e12`.
Native CaDiCaL 2.1.2, `--seed=0 -t 600`: **UNKNOWN at 600.01 s** (1 GB incomplete DRAT not retained).

**Bottom line.** Row `06861a3df60c…` remains **OPEN**. What is now established: its exact frozen
structure, the 15/16 critical-degree guarantee for senders, the invalidity of a literal transfer of
the row00457 at-most-14 family (`|Z_17| = 15`, not 16), the existence of a cross geometry that does
have the 16-clause shape, Theorem C″ reducing the row to a **single** overlap clause, the certified
impossibility of two simultaneous containments, and two 600 s UNKNOWN measurements on the decisive
one-clause form. The next attempt should attack `parent + C_18` (or `parent_contain…`-style
certificates of the O2×O3 pair type), not the three-partner family.
