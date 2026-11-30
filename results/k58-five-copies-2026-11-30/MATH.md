# Twin colour-1 neighbourhoods in (3,3,3,3)-free colourings of complete graphs
## Direction d3 (member m2, swarm smx3j4zyc). Independent of the frozen row artifacts.

Throughout: `kappa : E(K_n) -> {0,1,2,3}` is a **good** edge colouring, i.e. no
monochromatic triangle. For `v` and a colour `c`, `N_c(v) = {u != v : kappa(uv)=c}`
and `d_c(v) = |N_c(v)|`. Everything below is proved from triangle-freeness of the
four colour classes alone; nothing uses the row 00457a253b04 artifacts, the cover,
or any selection rule.

Classical inputs used (and nothing else):
* `R(3,3) = 6` (Greenwood–Gleason 1955).
* `R(3,3,3) = 17` (Greenwood–Gleason 1955).
* The `(3,3,3)`-free colourings of `K_16` form a complete catalogue of **72
  colourings in exactly 2 classes** under `S_16 x S_3`; in every one of them each
  colour class is the Clebsch graph `srg(16,5,0,2)`, hence triangle-free with
  independence number 5. This is the accepted catalogue
  `results/k58-catalogue-completeness-2026-11-30/` (`summary.json`: K16
  candidate_graphs 388, colourings 72, isomorphism_classes 2) and it is
  re-derived here independently in EVIDENCE.md §1.

> Correction of an earlier draft: the draft called the `K_16` colouring "unique up
> to relabelling". That is **false**: there are two `S_16 x S_3` classes (72
> colourings). The error came from a script that called the SAT solver once per
> candidate graph and recorded one split, so it could not see a second template.
> Nothing below uses uniqueness; L3 uses only the Clebsch/`alpha = 5` property,
> which holds in both classes.

---

## L1 (Ramsey degree bound)
For every vertex `v` and colour `c`: `d_c(v) <= 16`.

*Proof.* The colouring induced on `N_c(v)` uses only the three colours `!= c` and
has no monochromatic triangle (a monochromatic triangle inside `N_c(v)` would be
monochromatic in `K_n`). So `K_{d_c(v)}` carries a `(3,3,3)`-free colouring, hence
`d_c(v) <= R(3,3,3) - 1 = 16`. ∎

*Consequence.* A good 4-colouring of `K_n` needs `n - 1 = sum_c d_c(v) <= 64`, so
`R(3,3,3,3) <= 65` — weak: the published range is `51 <= R(3,3,3,3) <= 62`
(Fettes–Kramer–Radziszowski). At `n = 58` every vertex has `sum_c (16 - d_c(v)) = 7`:
the configuration is near-extremal in every vertex.

## L2 (independence bound)
If `S` is independent in colour `c` (no colour-`c` edge inside `S`), then `|S| <= 5`.

*Proof.* `S` is 2-coloured with the two colours `!= c` and has no monochromatic
triangle, so `|S| < R(3,3) = 6`. ∎

## L3 (extremal neighbourhoods carry a Clebsch triple)
If `d_1(v) = 16` and `Z = N_1(v)`, then in the colouring induced on `Z` every
vertex has exactly 5 neighbours of each of the colours 0, 2, 3, and each colour
class is the Clebsch graph `srg(16,5,0,2)`; in particular each class is
triangle-free with independence number exactly 5. The colouring on `Z` is one of
the two catalogue templates (72 colourings, 2 classes — not unique).

*Proof.* For `z in Z` and `c in {0,2,3}` the set `{z' in Z : kappa(zz') = c}` is
independent in colour `c`, so has size `<= 5` by L2; the three sets partition the
15 remaining vertices of `Z`, so each has size exactly 5. With the induced degrees
fixed at 5, the exhaustive catalogue (EVIDENCE.md §1) gives: every colour class is
5-regular and triangle-free on 16 vertices, and its complement splits into two such
graphs only for one of the 388 unlabelled candidates, in 72 colourings falling into
2 isomorphism classes; in each, the class graphs have 40 edges, no triangle, `mu = 2`
for every non-adjacent pair, and independence number 5. ∎

*What is and is not needed downstream.* The bound `alpha <= 5` used in L4 follows
from L2 alone, without the catalogue and without uniqueness. Only the phrase
"extremal neighbourhoods are Clebsch" (used nowhere below except as a description)
uses the catalogue.

## L4 (no vertex can avoid colour 1 on a 16-set)
Let `Z` be a set of 16 vertices whose induced colouring is `(3,3,3)`-free (e.g.
`Z = N_1(v)` with `|N_1(v)| = 16`, or any 16-set independent in colour 1).
Then every `x notin Z` has **at least one** colour-1 neighbour in `Z`.

*Proof.* Suppose `x notin Z` has none. Then `Z = S_0 ⊔ S_2 ⊔ S_3` with
`S_c = {z in Z : kappa(xz) = c}`. For `z,z' in S_c` the edge `zz'` is not of
colour `c` (else `x,z,z'` is monochromatic), i.e. `S_c` is independent in colour
`c`, so `|S_c| <= 5` by L2. Then `|Z| <= 15`, contradiction. ∎

## L5 (twin multiplicity: at most 16 copies)
Fix a set `Z` and put `T = {u : N_1(u) = Z}`. Then `|T| <= 16`.

*Proof.* `T` is colour-1 independent: if `kappa(uu') = 1` with `u,u' in T` then
`u' in N_1(u) = Z`, but `u' notin N_1(u') = Z` (no loops). Hence the induced
colouring of `T` uses only the colours 0, 2, 3 and is `(3,3,3)`-free, so
`|T| <= R(3,3,3) - 1 = 16`. ∎

*Remark on the extremal case* `|T| = |Z| = 16`: each twin has colour-1 degree
exactly 16, so no twin is colour-1 adjacent to anything outside `Z`; the twins
therefore carry a `(3,3,3)`-free colouring of `K_16` (one of the two catalogue
templates, all classes Clebsch) glued to `Z` by a complete colour-1 bipartite
graph. Nothing in L1–L6 forbids this; the bound `|T| <= 16` is not improved by the
gluing condition.

## L6 (what a `W`-vertex may do; the note's "off-colour-1" step, rigorously)
Let `|Z| = 16` with `Z` a colour-1 neighbourhood (so L4 applies), `T = {q_1..q_r}`
the twins with `N_1(q_i) = Z`, and `W = V ∖ (T ∪ Z)` (so `|W| = n - r - 16`).
Then for every `w in W`:
1. `kappa(w q_i) != 1` for all `i` (immediate from L4 applied to `w`);
2. putting `S_c(w) = {z in Z : kappa(wz) = c}`, `|S_c(w)| <= 5` for `c = 0,2,3`,
   hence `|N_1(w) ∩ Z| >= 1`; and `d_1(w) <= 16`;
3. for `c = 0,2,3` the set `{q_i : kappa(w q_i) = c}` is independent in the
   colour-`c` graph on `T`, so has size at most `alpha_c(T)`, the independence
   number of the colour-`c` graph induced on the twins.

*Proof.* (1) is L4. (2) is the proof of L4. (3) If `kappa(wq) = kappa(wq') = c`
then `kappa(qq') != c`, so the set is independent in colour `c`. ∎

## L7 (consequences for the five-copies configuration `r = 5`, `|Z| = 16`, `n = 58`)
Assume (as in the note) `Q = {16,...,20}`, `N_1(q) = Z` for all `q in Q`,
`|Z| = 16`, `|W| = 37`. Then, with no further hypothesis:
1. `d_1(q) = 16` exactly (so `q` has no colour-1 edge outside `Z` and each `q`
   has `41 = 4 + 37` edges of colours 0,2,3, each colour degree `<= 16`, hence each
   colour degree `>= 9`). [L1, L6(1)]
2. For `q != q'` with `c = kappa(qq')`: `N_c(q) ∩ N_c(q') = ∅` (triangle-freeness;
   in particular the `W`-parts are disjoint).
3. `|T| <= 16` where `T` is *all* vertices with `N_1 = Z`; with `r = 5` there is
   room for 11 more copies.
4. Every `w in W` has `>= 1` colour-1 neighbour in `Z` and **no** colour-1 edge to
   `Q`; so the `5 * 37 = 185` edges between `Q` and `W` all lie in colours 0,2,3.
5. The `Q`-side rule in 4: for `w in W` the counts `a_c = |{q : kappa(wq) = c}|`
   satisfy `a_c <= alpha_c(Q)` and `a_0 + a_2 + a_3 = 5`. The individual bound is
   only `alpha_c(Q) >= 2` (`C_5` is triangle-free with independence number 2), so
   no per-colour bound of 3 holds; but exhaustively over all triangle-free
   3-edge-colourings of `K_5` one has `alpha_0 + alpha_1 + alpha_2 >= 8`
   (minimum attained at `(2,3,3)` and its colour/vertex relabellings), so
   `sum_c alpha_c(Q) >= 8 > 5` and this rule is slack for every `w`. (EVIDENCE.md §3)

*What L1–L7 do NOT do*: they do not contradict each other, and EVIDENCE.md §2
exhibits explicit, independently verified good 4-colourings of `K_41` containing
five colour-1 twins with a common 16-vertex neighbourhood. Hence the twin pattern
is not excluded by these lemmas at any `n <= 41`.

## Open, precisely
* Is there a good 4-colouring of `K_n` for some `n >= 42` containing 5 vertices with
  a common colour-1 neighbourhood of size 16? Verified `SAT` for
  `21 <= n <= 41` (EVIDENCE.md §2); `n = 42, 43, 45, 48` unresolved (timeouts, not
  evidence).
* `L5` gives `r <= 16`. The exact maximum `r` compatible with `|Z| = 16` at a given
  `n` is open; `r = 5` is realisable at `n = 41`.
* Completeness caveat for searches: pinning `Z`'s inner colouring pins **one** of
  the two catalogue templates. Any exhaustive search must either run both templates
  or prove the orbit reduction; the searches here are satisfiability searches, where
  this caveat does not affect the verified models.
