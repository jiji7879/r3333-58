# Template layer of the cap-7 diamond: what is physically visible and what is not

**Member m4, swarm smx9keh5x. Direction 4 (template route / pure-T exclusion).**

All statements below are either proved by hand (Lemma 1, Lemma 2, Corollary 4, and the hand part of
Theorem B) or certified by the scripts in `code/`, written from the definitions only
(inputs: `kit/tools/charts44.txt`, `kit/data/full_triples.tsv`). Reproduce with the commands at the
end of this file. Hypotheses are labelled: **[cap7]** = the uniform branch with
`q(x,y)=|R(x)∩R(y)| ≤ 7` for every nonadjacent pair; **[diamond]** = the configuration of C4
(a seven-pair `u,v` and marks `a,b,c,d ∈ H=R(u)∩R(v)` with `q=7` on `ab,ac,bc,ad,bd`, `cd` free);
**[tmpl]** = the external classification of the two good 3-colourings `U15`, `T15` of `K₁₅`.

The chart machinery of C8 is used as given: after normalising the colour of `uv` to `0`, the red
link of a mark is a *chart type* `t ∈ {0,…,43}` (0–7 from `U15`, 8–43 from `T15`), i.e. the
13 sites `S_m ⊆ P` carrying the labels `(col(u,p), col(v,p)) ∈ {0,1,2}²` and the full 3-colouring
of `K₁₃` on them.

**Results in one line each.**

* **A (no-go, certified).** No argument built from the codegree/label counting layer can produce any
  of the 982 pure-`T` chart exclusions: every one of the 982 forbidden triples has an explicit
  placement satisfying the entire counting layer (pairwise 5-intersections, triple intersection
  ≤ 2, every distinct-label class of `P` ≤ 5 sites). 982 countermodels. Consequence: the proposed
  route "prove three mutually seven-paired marks cannot all be `T`" is false (7454 of the 8436
  `T,T,T` triples are possible), and the `U/T` asymmetry is *one-sided*: no `U` chart is ever
  involved in an exclusion.
* **B (positive, certified + hand).** The `U/T` type of a mark is nevertheless *physically visible*:
  it is exactly the number of monochromatic 4-cycles with differently coloured diagonals in the
  induced colouring of `K(R(m))` — 0 for `U`, 36 for `T`. This invariant is new input that the
  project's screens do not use, and it is the only place a template-asymmetry lemma can live
  (Corollary 5).
* **C (hand lemmas).** Lemma 1 (class law: `≤ 5` for distinct spoke colours, `≤ 16` and the
  vanishing case for equal spoke colours), Lemma 2 (a chart is literally the induced 3-colouring of
  `K₁₅`, with both centres red-free), Corollary 4 (the four explicit shapes a trade can have).

---

## 1. Two lemmas that are pure counting (hand proofs)

**Lemma 1 (class law). [cap7] + [tmpl]** Let `x ≠ y` be vertices, `c₁ ≠ c₂` colours. Then

  (a) `D(c₁,c₂) := {p ∉ {x,y} : col(x,p) = c₁, col(y,p) = c₂}` has `|D(c₁,c₂)| ≤ 5`;
  (b) `E(c) := {p ∉ {x,y} : col(x,p) = col(y,p) = c}` has `|E(c)| ≤ 16`, and `|E(col(x,y))| = 0`.

*Proof.* (a) Inside `D(c₁,c₂)` no edge has colour `c₁` (it would close a `c₁`-monochromatic triangle
with `x`) and no edge has colour `c₂` (same with `y`). So the induced colouring of `K_D` uses only
the two remaining colours, and both are forbidden from monochromatic triangles; `R(3,3)=6` gives
`|D| ≤ 5`. (b) Inside `E(c)` no edge has colour `c`, so the induced colouring uses three colours
with no monochromatic triangle; `R(3,3,3)=17` gives `|E(c)| ≤ 16`. If `c = col(x,y)` then `x,y,p`
is `c`-monochromatic for every `p ∈ E(c)`, so `E(c) = ∅`. ∎

For `c` nonred the bound 16 is weak but it is not what the screens use; the operative case is (a)
together with the special case `|E(col(x,y))| = 0`, which is what makes the label `(0,0)` impossible
in a chart (Lemma 1(b), `c = col(uv)`).

**Lemma 2 (the chart is a 3-colouring with a red-free centre pair). [cap7] [diamond]**
Let `m` be a mark of the diamond. Then `R(m) = {u,v} ∪ S_m` is red-independent, `|S_m| = 13`, and
every edge of the induced colouring of `K₁₅` on `R(m)` is nonred. In particular no edge at `u` or at
`v` inside the chart is red; the chart is literally a good 3-colouring of `K₁₅` with `u,v` marked
and `col(uv)=0`.

*Proof.* A red neighbourhood is red-independent by triangle-freeness of `G`. `u,v ∈ H = R(u)∩R(v)`
means `m` is red to both, and every other red neighbour of `m` is outside `R(u)∪R(v)` (else a red
triangle), so it lies in `P` and there are `15-2 = 13` of them. ∎

Note the content: **all four marks see the same two distinguished vertices `u,v` and the same 33
positions `P`.** Any invariant of the chart is therefore an invariant of physical data, and must be
consistent across the marks.

---

## 2. Theorem A (no-go): the counting layer cannot produce the 982 exclusions

Define the **counting layer** for a triple of marks `a,b,c` at the seven-pair `u,v` to be the
following necessary conditions on a physical placement of their three charts (a placement is a
choice of label- and colour-preserving bijections from 5-subsets of the sites of one chart to
5-subsets of another, agreeing on common positions):

  (i) each pair of charts shares exactly 5 positions of `P`  [from `q=7`: `|S_i∩S_j| = 7-2`];
  (ii) `|S_a ∩ S_b ∩ S_c| ≤ 2`  [C1, the triple bound `h ≤ 4` with `u,v` contributing 2];
  (iii) every class `D(c₁,c₂)` of `P` with `c₁ ≠ c₂` contains at most 5 occupied positions
        [Lemma 1(a)];
  (iv) the labels agree on shared positions, and the three 13-site structures inject.

(iii) is exactly the "distinct-spoke section ≤ 5" test of the project's screen.

**Theorem A. [cap7] [diamond] [tmpl] (certified, exhaustive)** For **every one** of the 982 chart
triples that `data/full_triples.tsv` marks as impossible there are at least 152 placements of the
three charts satisfying the whole counting layer (i), (ii), (iii), (iv). Hence every one of the 982
exclusions needs the 3-colour closure step (domain propagation on the induced graph), and none of
them follows from the counting layer.

*Exactly which placement set, and the counts.* Two nested sets are counted below; the earlier draft
of this file mixed their statistics, so both are recorded with their definitions (the numbers were
reconciled against an independent replay of `code/trace.py`):

* `P` = **counting-layer-consistent placements**: consistent triples of label-preserving 5-site
  injections with all three pairwise site-intersections exactly 5, triple intersection ≤ 2, and
  labels agreeing on shared positions — i.e. conditions (i), (ii), (iv) only. Per forbidden triple:
  `|P| ∈ [152, 38304]`, **max 38304 at (18,42,43)**, mean **5487.401** (total 5,388,628).
* `P⁺` = the subset of `P` that also satisfies the class bound (iii) (every distinct-spoke label
  class of `P` has at most 5 positions). Per forbidden triple: `|P⁺| ∈ [152, 34672]`,
  **max 34672 at (18,42,43)**, mean **5296.965** (total 5,201,620).
* The difference is exactly the placements killed by (iii): 187,008 placements, all in 946 of the
  982 triples (36 triples have no class-bound failure at all). For every triple
  `|P| = |P⁺| + #(class-bound failures)`, verified exactly.

So the "152–34,672, mean 5297" figures of the first draft describe `P⁺`; the "152–38,304, mean
5487.401" figures describe `P`. The theorem uses only `min |P⁺| = 152 ≥ 1`.

Certification. `code/trace.py` re-derives the chart types, the 5-site pair maps and the full screen
from the definitions, and records for each of the 982 triples *all* placements with the stage at
which they fail. Output `code/forb_reasons.json`. Results:
 - no placement of any of the 982 triples survives the full screen (independent replication of C8);
 - the only failure stages that occur are `capacity` (Lemma 1(a), in 946 triples) and `propagate`
   (colour-domain closure, in all 982) — no placement fails earlier;
 - therefore each of the 982 triples has ≥ 152 placements passing the counting layer, all of which
   die only in the propagation stage.
`code/fastcheck.py` re-checks the *existence* of a counting-layer placement for all 982 triples in
≈ 3 s by exit at the first witness; `code/trace.py` is the slow (≈ 20 min) full census.

**Consequence (falsified conjectures).**
 (A1) "The pure-T exclusions follow from the codegree-cap counting layer" is **false**; Theorem A
  exhibits 982 countermodels (one per forbidden triple).
 (A2) "Three mutually seven-paired marks cannot all carry `T` links" (handoff §6.3) is **false**:
  8436 unordered `T,T,T` triples exist and only 982 are impossible; the 7454 others have
  triangle-consistent placements (`code/fastcheck.py`, `search` on e.g. `(8,8,8)`, `(12,12,12)`,
  `(8,12,13)`). Distribution over kind patterns of the 44³ = 85140 ordered/with-repetition triples:

  | kind pattern | total | forbidden |
  |---|---|---|
  | UUU | 120 | 0 |
  | T U U | 1296 | 0 |
  | T T U | 5328 | 0 |
  | T T T | 8436 | 982 |

  So the asymmetry is real but **one-sided and non-counting**: `U` charts never cause an exclusion.

---

## 3. Lemma 3 / Theorem B: the label layer is blind, the trade layer is not

**Lemma 3 (label-profile collapse). [tmpl] (certified)** The 44 chart types have exactly **8**
distinct label profiles (multisets of the labels `(col(u,p),col(v,p))` over the 13 sites), and each
of the 8 is realised by both a `U` chart and a `T` chart:

| profile | U types | T types | label multiset (superscript = multiplicity) |
|---|---|---|---|
| 0 | 0 | 9,22,26,31,41 | (0,1)^2 (0,2) (1,0)^2 (1,1)^2 (1,2) (2,0)^2 (2,1) (2,2)^2 |
| 1 | 1 | 8,23,27,30,40 | (0,1) (0,2)^2 (1,0)^2 (1,1)^2 (1,2) (2,0)^2 (2,1) (2,2)^2 |
| 2 | 2 | 18,24,28,32,38 | (0,1)^2 (0,2)^2 (1,0) (1,1)^2 (1,2) (2,0)^2 (2,1) (2,2)^2 |
| 3 | 3 | 19,25,29,33,39 | (0,1)^2 (0,2)^2 (1,0)^2 (1,1)^2 (1,2) (2,0) (2,1) (2,2)^2 |
| 4 | 4 | 12,16,20,34,36 | (0,1)^2 (0,2)^2 (1,0)^2 (1,1) (1,2) (2,0)^2 (2,1) (2,2)^2 |
| 5 | 5 | 13,17,21,35,37 | (0,1)^2 (0,2)^2 (1,0)^2 (1,1)^2 (1,2) (2,0)^2 (2,1) (2,2) |
| 6 | 6 | 10,14,42 | (0,1)^2 (0,2)^2 (1,0)^2 (1,1)^2 (2,0)^2 (2,1) (2,2)^2 |
| 7 | 7 | 11,15,43 | (0,1)^2 (0,2)^2 (1,0)^2 (1,1)^2 (1,2) (2,0)^2 (2,2)^2 |

(generated by `code/verify.py` into `code/out/tables.txt`.) Universally the label `(0,0)` never occurs
(that is Lemma 1(b) with `c = col(uv) = 0`), `(1,2)` and `(2,1)` occur 0 or 1 times, and each of
`(0,1),(0,2),(1,0),(1,1),(2,0),(2,2)` occurs 1 or 2 times. Consequently **no function of the label
multiset of a chart can distinguish a `U` mark from a `T` mark**, which is the structural reason
behind Theorem A.

**Theorem B (trade discriminator). [cap7] [diamond] [tmpl] (certified + hand proof)**
A *trade* of a chart is a 4-cycle whose four edges have one colour `β` and whose two diagonals have
different colours. Then, for every chart type `t`:

  `t ∈ {0,…,7}` (U): the chart contains **0** trades; `t ∈ {8,…,43}` (T): it contains **36** trades.

Hence, physically: **a mark `m` is `T`-type iff the induced colouring of `K(R(m))` contains a
monochromatic 4-cycle with differently coloured diagonals.** By Lemma 2 the charts are
3-colourings, so `β ∈ {0,1,2}`.

*Proof of the hand part.* The trade count is an isomorphism invariant of the coloured `K₁₅`, so it is
well defined per chart type; the template computation (0 for `U15`, 36 for `T15`) is the certified
input, and 44 independent chart recomputations in `code/trades.py` reproduce it. The only thing to
check by hand is that a trade really is *physically* visible, which Lemma 2 supplies: the chart is
the induced colouring of `R(m)`, and `R(m)` is common physical data. ∎

Two structural corollaries, both hand-checkable from Lemma 2:

**Corollary 4 (the shape of trades, hand-checkable). [cap7] [diamond]** In a chart, `u` and `v`
have no red edges (Lemma 2), so every trade colour `β` is nonred. The four types of trades have the
following completely explicit form (`p,q,r` are sites of `S_m`, `κ = col(uv)`):

1. *inside* `P`: a 4-set of sites with `col(p,q) = col(q,r) = col(r,s) = col(s,p) = β` and
   `col(p,r) ≠ col(q,s)`;
2. *through `u` only*: `u–p–q–r–u` with `col(u,p) = col(p,q) = col(q,r) = col(r,u) = β` and
   `col(u,q) ≠ col(p,r)`;
3. *through `u` and `v`, `uv` a cycle edge*: `u–v–q–p–u`, i.e.
   `col(v,q) = col(q,p) = col(p,u) = col(uv) = 0` and `col(u,q) ≠ col(v,p)` (so `β = κ`; the
   normalisation `κ = 0` is used here);
4. *through `u` and `v`, `uv` a diagonal*: `u–p–v–q–u`, i.e.
   `col(u,p) = col(p,v) = col(v,q) = col(q,u) = β` and `col(p,q) ≠ col(uv)`; here `uv` is one
   diagonal and `β` is free.

All four conditions involve only `P`-labels and edges inside `P` (plus the fixed two edges `u·`, `v·`),
so they are checkable site by site. Certified distribution of the 36 trades of a `T` chart:
`inside ∈ [12,21]`, `u only` and `v only` in `[6,12]` each, form 3 in `{0,1}`, form 4 in `{0,1,2}`;
and *every* `U` chart has 0 trades of every form. In particular `T` types 12,13,24,25,26,27,42,43
have **no** trade through the edge `uv` at all (`code/trades.py`), so their 36 trades are all of
forms 1–2: a template lemma based only on the `(u,v)`-spoke pairs cannot see those `T` marks.

**Corollary 5 (where a template lemma must live). [cap7] [diamond]** Any lemma that distinguishes
`U` from `T` marks in the diamond must use the trade count of Theorem B (or another invariant of the
coloured `K₁₅` that is not a function of the label multiset and the pair-intersection data); it
cannot be a counting argument over labels, codegrees, or site intersections, by Theorem A.

---

## 4. What this does and does not do

* It does **not** kill cap-7, and it does not by itself remove any labelled assignment from the open
  queue: the 982 exclusions are already certified.
* It **does** give (i) an exact falsification of the counting route to the `U/T` asymmetry and of the
  "pure-T impossible" conjecture (with 982+7454 explicit countermodels), (ii) the first *physical*
  characterisation of the `U/T` type of a mark (trade count 0 vs 36), which is new input the
  project's screens do not use, and (iii) three hand-checkable lemmas (Lemma 1, Lemma 2, Cor. 4)
  that pin down exactly which data are invariant across the four marks.
* Recommended use: the trade count is a *quadratic* invariant (it counts pairs of sites), so the
  natural strengthening of the counting layer that could see it is a pair-level (not class-level)
  inequality. Any such inequality must be checked against Theorem A, which says every class-level
  restriction is already satisfied by a witness.

## 5. Reproduce

```
cd code
python3 verify.py > out/tables.txt   # Lemmas 1(b),3, Theorem B, kind-pattern table  (~0.4 s)
python3 fastcheck.py                 # Theorem A for all 982 triples, exit at first witness (~3 s)
python3 trace.py                     # full census, writes forb_reasons.json (~20 min, single core)
python3 stats.py                     # the two placement statistics of Theorem A (from forb_reasons.json)
```
`verify.py` regenerates the 44 chart types from `charts44.txt`, so the certified tables do not depend
on any package code. `trace.py` is the slow exhaustive run behind Theorem A and behind the
independent replication of C8 (that all 982 triples have no surviving placement).

## 6. Files

- `code/common.py` – loads the 44 chart types, 5-site pair maps (from the definitions only).
- `code/trades.py` – trade counts per type (0 for U, 36 for T; trades through `uv`).
- `code/trace.py` – full screen census, writes `code/forb_reasons.json` (≈ 20 min).
- `code/fastcheck.py` – fast re-check of Theorem A for all 982 triples (≈ 3 s) and the `T,T,T`
  countermodels.
- `code/verify.py` – certified tables: label profiles (Lemma 3), trade counts (Theorem B), kind
  pattern table, `(0,0)`-impossibility.
- `code/stats.py` – recomputes |P|, |P⁺| and the class-bound failure counts of Theorem A.
- `code/out/tables.txt` – the generated tables.
