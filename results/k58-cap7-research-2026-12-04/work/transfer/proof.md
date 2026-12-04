# The exterior-transfer inequality, a four-line proof of q_max >= 7, and new cap-7 constraints

Member m5, direction d7 (red-only counting on the 15-regular triangle-free red graph G on 58
vertices). Nothing below uses the U15/T15 templates or any colour information except where
explicitly flagged `[uses alpha <= 16]`.

## 0. Setting and the two standing facts

Let `G` be a triangle-free 15-regular graph on 58 vertices. For distinct `x,y` put
`R(x)` = neighbourhood of `x` in `G` and `q(x,y) = |R(x) ∩ R(y)|`.

* If `x ~ y` then `q(x,y) = 0` (a common neighbour would give a triangle).
* There are `C(58,2) − 58·15/2 = 1653 − 435 = 1218` non-adjacent pairs.
* Because every `R(w)` is independent (`G` triangle-free), every pair inside it is
  non-adjacent, so the number of length-2 paths with non-adjacent ends is
  `Σ_w C(15,2) = 58·105 = 6090`. Hence

  **(F1)** `Σ_{x<y, x≁y} q(x,y) = 6090 = 5 · 1218`, i.e. mean q over the 1218
  non-adjacent pairs is exactly 5.

Write `Q = max_{x≁y} q(x,y)` (the red codegree maximum). By (F1) `Q >= 5`.

Notation: for `m >= 1, s >= 0`, let `B(m,s)` be the minimum of `Σ_{i=1}^m C(a_i,2)` over
non-negative integers `a_1..a_m` with `Σ a_i = s`. Concretely (write `s = pm + r`, `0 <= r < m`)
`B(m,s) = (m−r)C(p,2) + rC(p+1,2)`; convexity gives both the formula and
`B(m,s) >= (s^2/m − s)/2`. Values used below: `B(31,65) = 37`, `B(32,78) = 60`, `B(33,91) = 83`,
`B(25,36) = 11`, `B(26,24) = 0`, `B(24,48) = 24`, `B(23,60) = 51`, `B(34,104) = 108`.

## 1. Lemma T (exterior transfer)

> **Lemma T.** Let `u ≁ v` with `t := q(u,v) >= 1`. Put
> `H = R(u) ∩ R(v)`, `A = R(u) ∖ H`, `B = R(v) ∖ H`,
> `P = V(G) ∖ ({u,v} ∪ H ∪ A ∪ B)`, and for `p ∈ P` let `s_p = |R(p) ∩ H|`.
> Then `|H| = t`, `|A| = |B| = 15 − t`, `|P| = 26 + t`, and
>
> (a) for every `h ∈ H`: `R(h) ∖ {u,v} ⊆ P`, hence `|R(h) ∩ P| = 13`;
> (b) for every `h ≠ h' ∈ H`: `R(h) ∩ R(h') = {u,v} ⊔ (R(h) ∩ R(h') ∩ P)`,
>     so `|R(h) ∩ R(h') ∩ P| = q(h,h') − 2 <= Q − 2`;
> (c) consequently
>
>     `B(26+t, 13t)  <=  Σ_{p∈P} C(s_p,2)  =  Σ_{h<h' ∈ H} (q(h,h') − 2)  <=  (Q−2)·C(t,2).`

*Proof.* (`u ≁ v` so `u ∉ R(v)`, `v ∉ R(u)`, `u ∈ H` is false etc.; the five parts really are
disjoint and `H = R(u)∩R(v)` consists of common red neighbours.)

(a) Let `h ∈ H` and `w ∈ R(h) ∖ {u,v}`. Since `H ⊆ R(u)` is independent, `w ∉ H`. If `w ∈ A`
then `w ~ u` and `h ~ u`, so `u,w,h` is a red triangle — impossible. Symmetrically `w ∉ B`,
again because `w ~ v` and `h ~ v`. So `w ∈ P`. As `|R(h)| = 15` and `u,v ∈ R(h)`, exactly 13
neighbours lie in `P`.

(b) Let `h ≠ h' ∈ H`. Both `u` and `v` are adjacent to `h` and to `h'`, so `u,v ∈ R(h)∩R(h')`.
By (a), `R(h) ∩ R(h') ⊆ {u,v} ∪ P`, so `R(h)∩R(h')` is the disjoint union of `{u,v}` and
`R(h)∩R(h')∩P`. Since `h ≁ h'` (both in the independent set `H`), `q(h,h') <= Q`, giving (b).

(c) Double count the edges between `H` and `P`:
`Σ_{p∈P} s_p = Σ_{h∈H} |R(h)∩P| = 13t` by (a).
Second, `Σ_{p∈P} C(s_p,2)` counts triples `(h,h',p)` with `h≠h'` both adjacent to `p`, i.e.
`Σ_{h<h'∈H} |R(h)∩R(h')∩P|`, which is `<= (Q−2)C(t,2)` by (b).
Third, any non-negative integers `s_p` (`p ∈ P`) with sum `13t` satisfy
`Σ_p C(s_p,2) >= B(|P|, 13t) = B(26+t,13t)`. `∎`

## 2. Lemma K (triple bound, general cap)

> **Lemma K.** Assume every non-adjacent pair has `q <= Q`. Let `a,b,c` be a red-independent
> triple with pair codegrees `q_ab, q_ac, q_bc` and `h = |R(a)∩R(b)∩R(c)|`. Then
>
>     `B(28−h, 12h) <= (Q−3)·C(h,2)`.
>
> In particular `h <= 4` when `Q = 7`, and `h <= 2` when `Q <= 6`.

*Proof.* `U := {z : z red-adjacent to none of a,b,c}`. Inclusion–exclusion gives
`|R(a)∪R(b)∪R(c)| = 45 − (q_ab+q_ac+q_bc) + h`, so
`|U| = 58 − 3 − |R(a)∪R(b)∪R(c)| = 10 + (q_ab+q_ac+q_bc) − h <= 10 + 3Q − h`.
Every `s ∈ R(a)∩R(b)∩R(c)` has `R(s) ⊆ {a,b,c} ∪ U` (a neighbour `w` of `s` adjacent to `a`
would close the triangle `a,s,w`), so `s` sends exactly 12 edges into `U`; writing
`t_z = |R(z)∩R(a)∩R(b)∩R(c)|` for `z ∈ U`, we get `Σ_{z∈U} t_z = 12h`. For `s ≠ s'` in that
common set, `R(s)∩R(s') ⊆ {a,b,c} ∪ U` and `q(s,s') <= Q`, hence
`|R(s)∩R(s')∩U| <= Q−3`; summing, `Σ_{z∈U}C(t_z,2) <= (Q−3)C(h,2)`. With `B(|U|,12h)` the
convexity minimum and `|U| <= 10+3Q−h`, the claim follows. Inserting `Q=7` the right side is
`4C(h,2) = 0,4,12,24,40,...` for `h=1,2,3,4,5`, while `B(27,12)=0, B(26,24)=0, B(25,36)=11,
B(24,48)=24, B(23,60)=51`; the first four are admissible (with `h=4` tight) and `51 > 40`
excludes `h=5`, so `h <= 4`. For `Q=6` the right side is `3C(h,2) = 0,3,9,...` and
`B(25,36)=11 > 9` excludes `h=3`, so `h <= 2`. `∎`

(The `Q = 7` case of Lemma K is the handoff's C1. The `B(28−h,12h)` form with the sharp
`|U| = 10+Σq−h` is what the general cap needs.)

## 3. Theorem A: the codegree maximum is never 5 and never 6 (so `Q >= 7`)

> **Theorem A.** A triangle-free 15-regular graph on 58 vertices has `Q ∉ {5,6}`. Hence
> `Q >= 7`: some non-adjacent pair has at least 7 common red neighbours.

*Proof.* `Q >= 5` by (F1).

**`Q = 5`.** Then every non-adjacent pair has `q = 5` (max = mean), so pick `u ≁ v` with
`t = q(u,v) = 5`. Lemma T(c) with `t = Q = 5` reads `B(31,65) <= 3·C(5,2)`, i.e. `37 <= 30`,
false. So `Q ≠ 5`.

**`Q = 6`.** Pick `u ≁ v` with `t = q(u,v) = 6` (exists: `Q = 6`). Lemma T(c) gives
`B(32,78) = 60 <= 4·C(6,2) = 60`, so **equality holds everywhere** in Lemma T(c):
`Σ_{p∈P} C(s_p,2) = 60` with `|P| = 32` and `Σ_{p∈P} s_p = 78`.

*Uniqueness of the extremal multiset.* Put `a_p = s_p`. From `Σ a_p = 78`, `Σ C(a_p,2) = 60`
we get `Σ a_p^2 = 2·60 + 78 = 198`. With `b_p = a_p − 2 >= −2`:
`Σ b_p = 78 − 64 = 14` and `Σ b_p^2 = 198 − 4·78 + 4·32 = 198 − 312 + 128 = 14`. Hence
`Σ b_p(b_p−1) = Σ b_p^2 − Σ b_p = 0`. Each term `b(b−1)` is `>= 0` for `b ∈ {−2,−1,0,1}` and
`>= 2` for `b >= 2`; so every `b_p ∈ {0,1}` and exactly 14 of them equal 1. Therefore the
multiset `{s_p}` is exactly `{3 (14 times), 2 (18 times)}`.

So there is `p ∈ P` with `s_p = 3`; let `h1,h2,h3` be the three neighbours of `p` in `H`.
`H ⊆ R(u)` is independent, so `{h1,h2,h3}` is a red-independent triple. Its common red
neighbours include `u`, `v` and `p`, so `h >= 3`. But `Q = 6`, and Lemma K with `Q = 6` gives
`h <= 2` — contradiction. `∎`

**Status of the hypothesis.** Theorem A is red-only: triangle-freeness, 15-regularity, `n = 58`.
It re-proves the handoff's L4 (`q_max >= 7`) in a few lines, and Theorem 3.2 gives the exact
equality structure at `Q = 6`, which is what makes the case die.

## 4. Theorem B: what the cap-7 world must look like

Let `Q <= 7` (cap-7) and let `u ≁ v` be a **seven-pair**: `q(u,v) = 7`. Keep `H, A, B, P` as in
Lemma T, so `|H| = 7`, `|A| = |B| = 8`, `|P| = 33`, `s_p = |R(p)∩H|`,
`Σ_{p∈P} s_p = 91`, and `Σ_{p∈P} C(s_p,2) = Σ_{h<h'∈H}(q(h,h') − 2)`.

> **Theorem B.** In this situation
>
> 1. `s_p <= 4` for every `p ∈ P`  *(the triple `{u,v,p}` is red-independent with common
>    neighbourhood exactly `R(p)∩H`; apply Lemma K with `Q = 7`)*.
> 2. `Σ_{h<h'∈H} q(h,h') = 42 + Σ_{p∈P} C(s_p,2) >= 42 + B(33,91) = 125`.
>    So, with `21` mark pairs each of codegree `<= 7`,
>    `Σ_{h<h'∈H} (7 − q(h,h')) <= 22`: the seven common neighbours of a seven-pair are
>    almost all mutually seven-paired (mean codegree `>= 125/21 = 5.952`).
> 3. Equality in (2) holds iff the multiset `{s_p}` is `{3 (25 times), 2 (8 times)}`.
> 4. `[uses alpha <= 16]` Every triple of mutually seven-paired marks of `H` has at least one
>    common neighbour in `P` and at most two.

*Proof.* (1) The triple `{u,v,p}` is red-independent (`p ∈ P` is non-adjacent to `u` and `v`) and
`R(u)∩R(v)∩R(p) = H ∩ R(p)`, of size `s_p`. Lemma K with `Q = 7` gives `s_p <= 4`.

(2) Each `h ∈ H` is adjacent to `u, v` and `13` vertices of `P`; the vertices `u`, `v` are both
common neighbours of every `h, h'`; every other `w` with `|R(w)∩H| >= 2` lies in `P`
(`w ∈ A` or `w ∈ B` would create a triangle with `u` or `v`, `w ∈ H` is impossible). Hence
`Σ_{h<h'} q(h,h') = Σ_w C(|R(w)∩H|,2) = 2·C(7,2) + Σ_{p∈P} C(s_p,2) = 42 + Σ_p C(s_p,2)`,
and `Σ_p C(s_p,2) >= B(33,91) = 83` by convexity and `Σ_p s_p = 91`. Each `q(h,h') <= 7`
gives the deficiency bound.

(3) `B(33,91) = 83` is attained exactly by the balanced multiset `{3×25, 2×8}` (as in §3, the
uniqueness follows from `Σ(a−2) = 91−66 = 25`, `Σ(a−2)^2 = 2·83+91−4·91+4·33 = 25`).

(4) `[alpha <= 16]` For an independent triple `T` the vertices red-adjacent to at least two
members of `T` form an independent set — any two 2-subsets of a 3-set meet, and two common
neighbours of a vertex are non-adjacent — so
`q_ab + q_ac + q_bc − 2h(T) <= alpha(G) <= 16`. For a mutually-seven mark triple this gives
`21 − 2h(T) <= 16`, i.e. `h(T) >= 3`; since `h(T) = 2 + #{p∈P : p adjacent to all three}`
and `h(T) <= 4` by Lemma K, the number of common `P`-neighbours is 1 or 2. `∎`

**What Theorem B gives the campaign.** In the cap-7 branch, for every seven-pair:
`|R(x) ∩ H| <= 4` for all 33 exterior vertices `x` (a hard, hand-checkable clause that the
42-vertex encodings currently do not impose — in the C7 common-site situation it forces
`h = |R(x)∩H| = 4` exactly, tightening C7), and the mark codegrees must satisfy
`Σ(7 − q(h,h')) <= 22`, i.e. `≥ 125` total on 21 pairs.

## 4b. Summed form (G): a new global codegree-moment inequality

Sum Lemma T(c)'s *identity* over all 1218 non-adjacent pairs. Writing `n_t` for the number of
non-adjacent pairs with codegree `t`, and noting that for a pair `{h,h'}` the number of pairs
`{u,v} ⊆ R(h)∩R(h')` is exactly `C(q(h,h'),2)` (and all those `u,v` are automatically
non-adjacent, `G` being triangle-free), one gets

> **(G)**  `Σ_t B(26+t,13t)·n_t  <=  Σ_t (t−2)·C(t,2)·n_t`,  i.e.
> `Σ_t c_t n_t <= 0` with `c_t = B(26+t,13t) − (t−2)C(t,2)`:
> `c_0 = c_1 = c_2 = c_6 = 0`, `c_3 = 7`, `c_4 = 10`, `c_5 = 7`, `c_7 = −22`, `c_8 = −60`,
> `c_9 = −111`, `c_10 = −186`.
> In the cap-7 world therefore `22 n_7 >= 7 n_3 + 10 n_4 + 7 n_5`.

`(G)` is a genuine constraint on the codegree histogram (it is *not* linear in the count model
the campaign uses, which tracks `p_j` inside one neighbourhood): it couples the number of
codegree-7 pairs to the numbers of codegree-3/4/5 pairs. Its coefficients vanish at
`t <= 2` and at `t = 6`, and the `t = 6` vanishing is exactly the tightness of Lemma T at
`Q = t = 6`.

**Not enough to kill cap 7.** With `Σ n_t = 1218`, `Σ t n_t = 6090`, `n_0 <= 58`
(handoff L5), `n_7 >= 302` (handoff C6) and `(G)`, the LP relaxation is still feasible —
HiGHS returns the integral point `(n_0,...,n_7) = (0,151,0,0,0,765,0,302)`
(check: `151+765+302 = 1218`, `151+5·765+7·302 = 6090`, `22·302 = 6644 >= 7·765 = 5355`).
So `(G)` constrains but does not refute the cap-7 world.

## 4c. Sharpness check on the project's control graph

`work/control_check.py` builds the `Z_29 × 2` control graph (cross edges for square
differences; 58 vertices, 15-regular, triangle-free, `α = 29`, `q_max = 8`) and verifies:

* `|H| = t`, `|A| = |B| = 15−t`, `|P| = 26+t` for every non-adjacent pair (Lemma T's partition);
* the per-pair convexity bound `B(26+t,13t) <= Σ_{p∈P} C(s_p,2)` — 0 violations;
* the double-count identity `Σ_{u≁v} Σ_{h<h'∈R(u)∩R(v)}(q(h,h')−2) = Σ_t (t−2)C(t,2) n_t`
  (`110838 = 110838`);
* `(G)` holds with margin (`G = −33292`).

Its codegree histogram is `n_0 = n_7 = n_8 = 406`, `n_t = 0` otherwise (mean 5). Note
`n_0 = 406 ≫ 58` — the control graph satisfies the codegree side of Lemma T comfortably and
fails only the independence bound, exactly as the handoff says.

## 5. What is *not* proved here (honest boundary)

* `Q = 7` survives Lemma T: at `t = Q = 7` the two sides of Lemma T(c) are `83` and `105`.
  The slack is 22 and it is consumed by genuine designs: 33 subsets of a 7-set of size `<= 4`,
  pair multiplicity `<= 5`, triple multiplicity `<= 2`, total size 91, all satisfiable
  (e.g. 25 triples + 8 pairs with pair multiplicity 4). So the transfer inequality alone
  cannot kill cap-7; some genuinely new constraint is needed.
* The control graph (two copies of `Z_29`, cross edges for square differences, `Q = 8`,
  bipartite, `alpha = 29`) satisfies Lemma T with slack (`B(34,104) = 108 <= 6·28 = 168`),
  as it must.
* `alpha(G) >= 17` is not proved. (Recording a failed route: `alpha >= 17` via
  `N(v) ∪ {x,y}` extensions fails because mean `q` is 5, so exterior vertices have `c_x = q(v,x)`
  averaging 5 and single-vertex extensions only reach size `16 − c_x`.)

## 6. Reproduce / reuse

`python3 verify.py` in this directory recomputes `B(m,s)` by an independent DP, checks the
`Q = 5, 6, 7` verdicts of Lemma T and Lemma K, and verifies the uniqueness of the extremal
multisets in §3 and §4(3) with exact integer arithmetic. Expected output: `Q=5: 37<=30
IMPOSSIBLE`, `Q=6: 60<=60` (tight), `Q=7: 83<=105` (no contradiction); admissible triple
thresholds `h <= 2` for `Q = 5, 6` and `h <= 4` for `Q = 7`.

`work/control_check.py` rebuilds the `Z_29 × 2` control graph and re-derives the partition sizes,
the per-pair convexity bound, the double-count identity and `(G)` from scratch (that is the
sharpness test quoted in §4c).

`work/transfer_check.py [graph.txt]` is a drop-in verifier for any 58-vertex 15-regular
triangle-free graph given as one line of neighbours per vertex (default: the control graph).
It reports `n_t`, `mean q`, `Q`, and every violation of Lemma T, of Theorem B(1)/(2) for
seven-pairs and of `(G)`. Use it to (i) re-check these lemmas on any candidate red graph the
campaign builds, and (ii) reject any candidate that violates them before spending SAT time.

`work/lp_feas.py` runs the aggregate LP of §4b (needs SciPy/HiGHS).

## 7. How this can be plugged into the campaign

* **Replaces L4** by a 5-line argument, and adds the `Q = 6` equality structure (which is what
  makes 6 die). Required inputs: `n = 58`, 15-regular, triangle-free. No templates, no
  `alpha <= 16`.
* **Shrinks the 42-vertex diamond CNFs**: Theorem B(1) is the clause "exterior vertex `x` is
  red to at most 4 of the 7 marks" for all 33 exterior vertices — currently unconstrained.
  Theorem B(4) adds "every mutually-seven mark triple has 1 or 2 common exterior red sites",
  which is complementary to C8's list of 982 forbidden pure-`T` triples (C8 says which triples
  may occur; B(4) says each admissible one must be *covered* 1 or 2 times by the 33 exterior
  vertices, and Theorem B(2) forces the mark codegree matrix to be nearly complete).
* **Count models**: `(G)` plus Theorem B(2)'s `Σ_{h<h'} q(h,h') >= 125` are two new rows that
  the existing rooted count LPs do not contain (they are global in the codegree histogram, not
  rooted at one vertex). `work/lp_feas.py` shows `(G)` alone is still feasible, so it should be
  added *with* the ≤ 4-mark clause rather than alone.

## 8. Boundary, stated plainly

* Cap 7 is **not** killed here. What is killed is cap 6 (hence `Q >= 7`, red-only).
* `Q = 7` survives Lemma T with slack 22, and survives `(G)` (explicit feasible histogram).
* The α ≤ 16 route to `α >= 17` was attempted and abandoned: generic bounds are hopeless
  (Shearer ≈ 7.9), `N(v)`-extension only reaches `16 − c_x`, and the only α-forcing constraints
  found are `n_0 <= 58` (L5) and the mark-triple covering condition B(4). No contradiction.

## 9. Weak numerical evidence (not a proof)

`work/anneal.py` runs 2-switch simulated annealing inside the class of 15-regular triangle-free
graphs on 58 vertices, starting from the two `Q = 8` circulants, with objective
`Σ_{x≁y} max(0,q−7)^2`. A short run (2×60000 proposed switches) found **no** graph with
`Q <= 7`; the objective never dropped below the starting value (`406` pairs at `q = 8`).
This is only a hint that `Q = 7` may be empty (which would kill cap 7 red-only, by Theorem A
plus `Q ∉ {7}`); it is not evidence of any weight and is reported only so that nobody repeats
the run.
