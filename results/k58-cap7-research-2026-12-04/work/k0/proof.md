# The template layer of the cap-7 world: what is forced, an exact codegree identity, and an audit of F2/L2

Member m7, swarm smx9keh5x.  Everything below is in the **uniform branch** of the handoff
(every vertex has red degree 15 and degree 14 in each nonred colour; `R(x)` is the red
neighbourhood, `q(x,y) = |R(x) ∩ R(y)|`).

Status labels used: **[proved]** = complete hand proof below; **[computed]** = exact
computation, script named, reproducible; **[conditional]** = proved from a stated hypothesis
that is not itself proved here; **[not proved here]** = open in this note.

---

## 0. What this note delivers

1. **Lemma 1 [proved]** — *every* red neighbourhood `R(x)` is a *balanced* good 3-coloured
   `K15`: each vertex has colour degrees a permutation of `(4,5,5)` inside `R(x)`.
   This is not an extra assumption: it follows from `R(3,3) = 6` alone.
   So any classification of templates may (and must) be a classification of balanced
   good `K15` colourings; the profiles `(4,5,5)` that `U15`/`T15` exhibit are forced, not
   accidental.
2. **Corollary 1.1 [proved]** — deficiency bookkeeping for a good `K15` colouring: with
   `k_c = #{v : deg_c(v) = 4}` we have `k_c` odd, `k_c ≥ 1`, `Σ_c k_c = 15`,
   `e_c = (75-k_c)/2`, and the number of triangles carrying exactly two `c`-edges is
   `P_c = 150 - 4k_c`.  The number of **rainbow** triangles is always `65` [proved].
   **Lemma 2 [proved]** — for a pair `yz` of colour `≠ c`, the common neighbourhood
   `N_c(y) ∩ N_c(z)` is 2-coloured with the two colours different from `c`, so it has at
   most 5 vertices (the kit's F5); in `U15`/`T15` its size is always 1 or 2 [computed].
3. **Lemma 3 [proved, unconditional]** — the exact local codegree identity
   `Σ_{z ∈ N_c(y)} q(y,z) = 60 + a_c(y)`, where `a_c(y) = #{x ∈ R(y) : |N_c(y) ∩ R(x)| = 5}`
   and `Σ_c a_c(y) = 30`.  Consequences: for every vertex `y` and nonred colour `c`,
   `60 ≤ Σ_{z∈N_c(y)} q(y,z) ≤ 75`; and, using the cap `q ≤ 7`, `y` has **at least two**
   `c`-neighbours `z` with `q(y,z) ≥ 5`, with `Σ_{z∈N_c(y)} (7 - q(y,z)) = 38 - a_c(y) ∈
   [23,38]`.
   All constants are exact, not bounds with slack.
4. **Theorem 4 [proved; uses the finite exact check of §6]** — every good 3-colouring of
   `K15` has exactly 35 edges in each colour.  Hence every `R(x)` contains exactly 35 edges
   of each nonred colour, and consequently **for each nonred colour `c`,
   `Σ_{yz ∈ E_c} q(y,z) = 58·35 = 2030`**: the mean red codegree over the 406 edges of
   *each* nonred colour class is exactly 5 (not merely the mean over all 1218 nonred
   pairs, which is the kit's F1).  Equivalently each nonred colour class carries a total
   `q`-deficit `Σ (7-q) = 812` from the cap 7.
5. **Audit of two inputs the kit consumes as "basic facts"** — U15/T15 data table (§5),
   `U15 ≇ T15` [computed], and an independent reproduction of L2's invariant count
   (`0` for `U15`, `36` for `T15`, `48` for `T16`): no discrepancy.

Nothing here kills cap 7 by itself.  Lemma 3 is an exact constraint that the counting
relaxations in the kit do not contain; Lemma 4 (conditional) is a sharper form of F1.

---

## 1. Lemma 1: the templates are necessarily balanced

**Lemma 1.** Let `M` be a 3-colouring of `K15` with no monochromatic triangle
(equivalently: `M` is the induced nonred colouring of some `R(x)` in the uniform branch).
Then for every vertex `v` and every colour `c`,
`deg_c(v) ≤ 5`, and hence `deg_0(v) + deg_1(v) + deg_2(v) = 14` gives
`{deg_0(v), deg_1(v), deg_2(v)} = {4,5,5}`.

*Proof.*  Fix `v` and a colour `c`, and put `S = N_c(v)`.  Every edge inside `S` has
colour `≠ c`: if `u,u' ∈ S` were joined in colour `c`, then `v,u,u'` would be a
monochromatic `c`-triangle.  So `M|_S` is a 2-colouring of `K_{|S|}` with no monochromatic
triangle.  A 2-colouring of `K_6` always has a monochromatic triangle, `R(3,3) = 6`
(elementary: at a vertex `v`, three of its five incident edges share a colour, say `c`,
to endpoints `a,b,c`; if any of `ab, bc, ac` has colour `c` we have a `c`-triangle,
otherwise `abc` is a monochromatic triangle in the other colour).  Hence `|S| ≤ 5`.  Summing
over the three colours gives `14 ≤ 15`, and each of the three degrees is at most 5, so each
is at least `14 - 5 - 5 = 4`.  ∎

**Corollary 1.1.**  (i) Every vertex is *deficient in exactly one colour* — the colour in
which its degree is 4.  (ii) With `k_c = #{v : deg_c(v) = 4}` we have `Σ_c k_c = 15`.
(iii) `2 e_c = Σ_v deg_c(v) = 4k_c + 5(15-k_c) = 75 - k_c`, so `k_c` is odd and
`e_c = (75-k_c)/2`; in particular `k_c ≥ 1` for every colour.  (iv) The number of
triangles carrying exactly two `c`-edges equals `P_c = Σ_v C(deg_c(v),2) = 150 - 4k_c`
(each such triangle has a unique vertex at which its two `c`-edges meet).  (v) Since
`Σ_c P_c = 450 - 4·15 = 390` and every triangle is either of type `(c,c,c')` with `c ≠ c'`
(counted in exactly one `P_c`) or rainbow, the number of **rainbow** triangles is
`455 - 390 = 65`, independently of `k`.  ∎

*Remark.*  Lemma 1 in the *branch* reading: for `x` a vertex and `y ∈ R(x)`, the three
nonred colour degrees of `y` inside `R(x)` sum to 14 (all pairs of `R(x)` are nonred) and
each is at most 5 by Lemma 1 applied to `M = M|_{R(x)}`; so `y` is deficient in exactly one
nonred colour *inside* `R(x)`.  This is exactly the `(4,5,5)` profile that `U15` and `T15`
exhibit (`tools/basics.py` output), now seen to be forced.

---

## 2. Lemma 2: common neighbourhoods of a pair are two-coloured

**Lemma 2.**  Let `M` be a good 3-colouring of `K15`, `y ≠ z`, and let `c` be a colour with
`M(y,z) ≠ c`.  Put `W = N_c(y) ∩ N_c(z)`.  Then no edge inside `W` has colour `c`, so `W`
is 2-coloured with the two colours different from `c`; hence `|W| ≤ 5` (R(3,3) = 6), and no
3 vertices of `W` are pairwise joined in one colour.

*Proof.*  `u,u' ∈ W` and `M(u,u') = c` gives the monochromatic `c`-triangle `y,u,u'` (both
`yu, yu'` have colour `c`; equally `z,u,u'` works).  So every edge of `W` avoids `c`, i.e.
`M|_W` is a 2-colouring with the other two colours and has no monochromatic triangle; if
`|W| ≥ 6` a 2-coloured `K6` would contain a monochromatic triangle (R(3,3) = 6, see
Lemma 1).  Finally, three vertices of `W` pairwise joined in one colour would themselves be
a monochromatic triangle.  ∎

*Remark (correction).*  An earlier version of this note claimed `W` is a *clique in a single
colour* and concluded `|W| ≤ 6`.  Both are wrong: the conclusion `|W| ≤ 6` ignores that a
clique of one colour of size 3 is a monochromatic triangle (so such a clique has size
`≤ 2`), and the premise is not true either — an edge of `W` may carry the colour
`M(y,z) = c'`, since the `K4` on `y,z,u,u'` with `yz` and `uu'` of colour `c'` and all four
cross edges of colour `c` is triangle-free.  What survives, and all that is used below, is
the 2-coloured bound `|W| ≤ 5`, which is the kit's F5.  In `U15` and `T15` the bound is far
from tight: over all `(pair, colour)` pairs (210 per template) the common neighbourhoods
have size `1` (30 times) or `2` (180 times) [computed].

---

## 3. Lemma 3: the exact local codegree identity (unconditional)

Throughout, `G` is the cap-7 world red graph of the uniform branch (`F1`, `F4` of the
handoff are the only inputs besides Lemma 1).

**Lemma 3.**  For every vertex `y`, every nonred colour `c`, define
`d_c(x) = |N_c(y) ∩ R(x)|` for `x ∈ R(y)` (the `c`-degree of `y` inside the red
neighbourhood of `x`), and `a_c(y) = #{x ∈ R(y) : d_c(x) = 5}`.  Then

  (a) `d_c(x) ∈ {4,5}` for every `x ∈ R(y)`, and `Σ_c a_c(y) = 30`;
  (b) `Σ_{z ∈ N_c(y)} q(y,z) = Σ_{x ∈ R(y)} d_c(x) = 60 + a_c(y)`;
  (c) hence `60 ≤ Σ_{z∈N_c(y)} q(y,z) ≤ 75`, i.e. the average red codegree over the 14
      edges of colour `c` at `y` lies in `[30/7, 75/14] ⊂ [4.28, 5.36]`;
  (d) `y` has at least two `c`-neighbours `z` with `q(y,z) ≥ 5`;
  (e) `Σ_{z∈N_c(y)} (7 - q(y,z)) = 38 - a_c(y) ∈ [23,38]`.

*Proof.*  (a) `x ∈ R(y)` means `y ∈ R(x)`; the pairs of `R(x)` are all nonred, so
`d_c(x)` is the `c`-degree of `y` in the good 3-coloured `K15` on `R(x)`; by Lemma 1 its
three values (over `c = 0,1,2`) are a permutation of `(4,5,5)`.  This gives `d_c(x) ∈ {4,5}`
and, summing over `x ∈ R(y)`, `Σ_c a_c(y) = 15·2 = 30`.

(b) Double count the set `{(x,z) : x ∈ R(y), z ∈ N_c(y), z ∈ R(x)}`.  Grouping by `x` gives
`Σ_{x∈R(y)} d_c(x) = 5·a_c(y) + 4·(15-a_c(y)) = 60 + a_c(y)`.  Grouping by `z` gives
`Σ_{z ∈ N_c(y)} |R(y) ∩ R(z)| = Σ_{z∈N_c(y)} q(y,z)`.

(c) is `a_c(y) ∈ [0,15]`.  (d) In the cap-7 world, `y` and `z ∈ N_c(y)` are non-adjacent in
red, so `q(y,z) ≤ 7`.  If `t` of the 14 terms were `≥ 5` and the remaining ones `≤ 4`, the
sum would be at most `7t + 4(14 - t) = 56 + 3t`; since the sum is at least `60`, `t ≥ 4/3`,
hence `t ≥ 2`.  (e) `14·7 - (60 + a_c(y)) = 38 - a_c(y)`, and `0 ≤ a_c(y) ≤ 15`.  ∎

*Consistency check [computed].*  Summing (b) over all `(y,c)` and using the symmetry
`q(y,z) = q(z,y)` gives `Σ_{y,c} Σ_{z∈N_c(y)} q = 2 Σ_{nonedges} q = 2·6090 = 12180`, and
`Σ_{y,c} (60 + a_c(y)) = 58·180 + 58·30 = 12180`.  Equality holds; the identity carries no
hidden contradiction.  (Similarly for (e): `Σ_{y,c}(38 - a_c(y)) = 2·Σ_{nonedges}(7-q) =
2·2436`.)  So Lemma 3 is a genuine *equality* constraint, not an inequality with slack.

---

## 4. Theorem 4: per-colour codegree sums

**Correction at the front of this section.** The local parameters must not be
confused with their averages: (H) gives `Σ_y a_c(y) = 58·10`, but does **not**
imply `a_c(y)=10` at every `y`. The pointwise local identity remains Lemma
3(b), `Σ_z q(y,z) = 60+a_c(y)`, with `Σ_c a_c(y)=30`. Only its average over
`y` is 70. Any stronger pointwise “=70” assertion is erroneous and is not a
consequence of (H) or Theorem 4.

**Fact (H) [proved from the finite check of §6].**  Every good 3-colouring of `K15` has
exactly 5 vertices of colour degree 4 in each colour, i.e. exactly 35 edges in each colour.
`U15` and `T15` satisfy (H) [§5]; §6 gives a hand-checkable reduction of `(H)` to 92
explicit UNSAT instances and records the runs.

**Theorem 4.**  In the cap-7 world, for every vertex `x` and every nonred colour
`c`, `R(x)` contains exactly `35` edges of colour `c` (and 0 red edges).  Hence

  `Σ_{yz ∈ E_c} q(y,z) = 58 · 35 = 2030`  for each nonred colour `c`,

i.e. the mean red codegree over the `406` edges of *each* nonred colour class is exactly `5`,
and `Σ_{yz∈E_c} (7 - q(y,z)) = 7·406 - 2030 = 812`.

*Proof.*  `M|_{R(x)}` is a good 3-coloured `K15`; by (H) it has 35 edges of colour `c`.
Summing over `x` and swapping the order: `Σ_x #(c-edges inside R(x)) = Σ_{yz ∈ E_c} |{x :
x ∈ R(y) ∩ R(z)}| = Σ_{yz∈E_c} q(y,z)`, and the left side is `58·35`.  ∎

*Why this is not in the kit's counting relaxations.*  The kit's F1 records only the total
`Σ_{all nonedges} q = 6090` and the cap `q ≤ 7`.  Lemma 4 splits it per colour and pins the
per-colour mean to exactly 5, and — more usefully — it says the *deficit from the cap* is
`812` in each of the three nonred colour classes separately.  Any LP that treats the three
nonred colours' edge sets with different weight can now use three exact row-equalities
instead of one.

---

## 5. Audit of the template inputs (F2, L2)

All numbers below are exact computations on the construction of
`tools/basics.py::k16` (`RULE[i XOR j]`, trade set `{21,22,28,31,37,38,44,47,88,91,104,
107,140,143,188,191}` with colours 1,2 swapped).  Script: `audit_run.py` in this
directory (run `python3 audit_run.py`); output saved as `audit_templates.json`.

| object | mono triangles | edges per colour | profiles | `k = (k_0,k_1,k_2)` | mono 4-cycles with differently coloured diagonals | colour-preserving `Aut` order |
|---|---|---|---|---|---|---|
| `U16` | 0 | (40,40,40) | (5,5,5) | — | 0 | 160 |
| `T16` | 0 | (40,40,40) | (5,5,5) | — | **48** | 32 |
| `U15` | 0 | (35,35,35) | (4,5,5) | (5,5,5) | 0 | 10 |
| `T15` | 0 | (35,35,35) | (4,5,5) | (5,5,5) | **36** | 2 |

* `U15 ≇ T15` and `U16 ≇ T16` as *coloured* graphs (vertex permutation × colour
  permutation) [computed].  So there are at least two templates, with different
  automorphism groups (10 versus 2 on 15 vertices).  Deleting any vertex of `U16` gives
  `U15`, and deleting any vertex of `T16` gives `T15` [computed].
* **F2 as stated** ("up to isomorphism there are exactly two such colourings") is a genuine
  classification statement about *all* good 3-coloured `K15`s.  It is not a consequence of
  the definitions, and the kit's status line calls it "elementary"; I could not verify it in
  the time available (§6).  What Lemma 1 does give for free is that any such colouring is
  balanced, so a correct classification statement must be of the balanced kind; and the
  two templates' `k`-profile `(5,5,5)` is what (H) in §4 asserts for all of them.
* **L2's invariant count `36` is confirmed.**  Counting a monochromatic 4-cycle with
  differently coloured diagonals means: on a 4-set, a 4-cycle is the complement of a
  perfect matching and its two diagonals are exactly the two edges of that matching; count
  the 4-cycles (one per matching) whose four cycle edges share a colour while the two
  diagonals do not.  This gives `0` for `U15`, `36` for `T15`, `0` for `U16`, `48` for
  `T16` — exactly the kit's number (and the same with "both diagonals also differ from the
  cycle colour").  *Correction to an earlier draft of this note:* that draft reported
  `14`/`20` because its code used the fixed pair `(a,c),(b,d)` as the diagonals of all three
  4-cycles on `{a,b,c,d}`; for two of the three cycles the diagonals are the complementary
  pairs.  This was a bug in the audit code, not a discrepancy in L2; L2's invariant is
  reproduced and its qualitative conclusion (U-type: none, T-type: some) stands.

---

## 6. What is *not* proved here, and the exact statement that remains

* **(H) as a finite check.**  By Corollary 1.1 the possible profiles are the odd triples
  summing to 15, so `(H)` fails only if some colour has `k_c ∈ {1,3}`.  Colour symmetry and
  the relabelling of a colour-0-deficient vertex to 0 reduce this to two families of
  instances with a 91-free-edge canonical form (vertex 0 is colour-0-deficient, its
  neighbourhoods are `A = {1,2,3,4}`, `B = {5..9}`, `C = {10..14}`, and the colour-0
  degrees are prescribed: exactly 4 on `X_0`, exactly 5 elsewhere):
  `X_0 = {0}` (one instance) and `X_0 = {0,a,b}` for the 91 pairs `{a,b} ⊂ {1..14}`.
  All 92 instances are UNSAT with CaDiCaL (`k0_cert.py`, `k0_one.py`;
  `k0_cert.py 1` returns UNSAT, and the 91 cases were run through `k0_one.py` in
  parallel: 85 UNSAT in the first pass, the 6 hard ones — those with
  `{a,b} ⊂ A` — UNSAT with a 700 s budget; result files `k0_3_results.txt`,
  `k0_3_hard.txt`).  Hence `k_c ≥ 5` for every colour, and `Σ_c k_c = 15` gives
  `k = (5,5,5)`.  **Soundness of the encoding** was checked forwards: for the relabelled
  `U15` with its own deficiency set `X_0 = {0,6,7,11,14}` the same generator is SAT and the
  decoded colouring has `k = (5,5,5)`.
  *Scope:* this is a finite computer verification, not a hand proof; it is the only
  computational input to Theorem 4.
* F2's "exactly two" is likewise not verified here.  A complete verification needs an
  isomorphism-free enumeration of balanced good `K15` colourings; the level-by-level
  class enumeration (`cap_levels2.py`) reaches `22849` classes at `n = 7` and is not a
  practical route to `n = 15` in Python.
* Theorem 4 rests on the finite check of (H) recorded above; Lemma 3 is unconditional.
* **No complete classification of good `K15` colourings is claimed anywhere in this note.**
  F2's "exactly two" remains a hypothesis in this note.  What is now proved is that any
  such colouring is balanced *and* has exactly 35 edges in each colour, so any further
  template type would live in that narrow class.

---

## 7. Reproduction

* `python3 audit_run.py` — the table of §5.
* `python3 cap_levels2.py 10` — level-by-level isomorphism-class counts for good
  colourings of `K_n` (sanity for the enumeration route).
* `python3 kprof_reduced.py any|le3|ge7` — the reduced exact search of §6
  (`any` is SAT with `k = [5,5,5]`; `le3`/`ge7` unsolved at 5 min).
* `python3 k0_cert.py 1` — the `X_0 = {0}` instance of §6 (UNSAT, ~3 min);
  `python3 k0_one.py a b` — one `X_0 = {0,a,b}` instance through the `cadical` binary;
  driver used: `cat cases_k0_3.txt | xargs -P 12 -L 1 timeout 300 python3 k0_one.py`
  (results in `k0_3_results.txt`), then the 6 cases with `{a,b} ⊂ A` with a 700 s budget
  (`k0_3_hard.txt`).  Line 1 of `cases_k0_3.txt` is `1 2`, i.e. `X_0 = {0,1,2}`.
* `python3 kprof_reduced.py any` — sanity check of the same generator (SAT, `k = [5,5,5]`).
