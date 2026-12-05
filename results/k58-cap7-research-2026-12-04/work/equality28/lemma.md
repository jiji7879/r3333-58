# WITHDRAWN: the claimed union-28 hand proof has an off-by-one error

**Current status: union 28 is unresolved. This file is retained only as an
erratum; its theorem and corollaries must not be used.** The same error also
appeared in the first round report and in `check_counts.py`. See
`RETRACTION.md` and the corrected `check_counts.py`.

## Exact location of the failure

In §2, $M$ is defined as the vertices red to none of $U,V,X$. Thus $X\notin M$,
and equations (1)--(3) correctly give $|M|=17+s$. In particular, $M\setminus\{X\}=M$.
Nevertheless the counts $a_j$ and the comparison following (13) use $16+s$,
as though $X$ had to be removed again. Replacing that erroneous count by
$|M|=17+s$ gives
$$a_0=g,$$
not $a_0=g-1$. In fact this is immediate from the definitions: an exterior
site outside $R(X)$ that belongs to no chart is precisely a vertex of $M$
meeting no selected mark.

Therefore nonnegativity gives only $g\ge0$, not $g\ge1$. The surviving
consequences are the pre-existing weak bounds
$$|\cup A_i|\le28,\qquad q(U,X)+q(V,X)\ge11.$$
The claimed 27-site bound, exclusion of union 28, and 12-codegree corollary
are withdrawn. Corrected enumeration of the arithmetic finds 21 systems in
the stated exploratory box and five union-28 systems, so no last-line rescue
follows from these equations. These arithmetic systems are not claimed to be
full graphs.

## Historical proposal (invalid below this line)

This was intended to replace the 42-vertex
verifications of the 147 equality layouts in `docs/equality_README.md` by a general
argument, and to strengthen C7 from $|A_1 u A_2 u A_3 u A_4| <= 28$ to
`<= 13 + q(U,X) + q(V,X) <= 27` for the four marks of a diamond. It does not.

## 1. Setting and notation

Uniform (perfect-balance) branch of a good 4-colouring of K_58: colour 3 is red,
red degree 15 at every vertex, degree 14 in each of the three non-red colours.
`R(x)` is the red neighbourhood, `q(x,y) = |R(x) n R(y)|` the red codegree, and

> **cap 7**: `q(x,y) <= 7` for all distinct x,y.

Everything below is a statement about the red graph G alone: triangle-free,
15-regular, cap 7. No colour class other than red is used, and the K_14/K_15
templates are not used.

Let `U,V` be a non-red pair with `q(U,V) = 7` and put

* `H = R(U) n R(V)`  (so `|H| = 7`),
* `P = V \ (R(U) u R(V) u {U,V})`,  `|P| = 58 - 23 - 2 = 33`,
* for `s in H`:  `A_s = R(s) n P`   ("the exterior chart of s").

**Facts (elementary).**

* (A1) For `s in H`:  `R(s) = {U,V} + A_s` and `|A_s| = 13`.
  *Proof.* s is red to U and V, so `R(s) n R(U) = R(s) n R(V) = {}`. Hence
  `R(s) <= {U,V} u (V \ (R(U) u R(V))) = {U,V} + P`, and `|R(s)| = 15`.
  (The two marks s,s' of H are **not** red-adjacent: H <= R(U) is red-independent.) QED

* (A2) For `s,t in H`:  `q(s,t) = 2 + |A_s n A_t|`.
  *Proof.* `R(s) n R(t) = {U,V} u (A_s n A_t)` because both are red to U,V and
  `R(s) <= {U,V} + P`. QED

* (A3) **[triple bound, project lemma C1]** A red-independent triple has at most
  4 common red neighbours.
  *Proof (recalled, for completeness).* Let T be a red-independent triple with
  pair codegrees a,b,c and h common neighbours. Then
  `|R(T)| = 45 - (a+b+c) + h`, so the vertices red to no member of T number
  `m = 10 + a + b + c - h <= 31 - h`. Each common neighbour sends 12 red
  incidences into those m vertices. Two common neighbours already share the three
  vertices of T, so by cap 7 they share at most 4 further vertices; hence
  `B(m, 12h) <= 4 C(h,2)`, where `B(m,N)` is the minimum of `sum C(k_i,2)` over
  m nonnegative integers `k_i` summing to N. With `m <= 31-h` this fails for
  h = 5,6,7 (e.g. h=5: `B(26,60) = 42 > 40`; h=6: `B(25,72) = 69 > 60`;
  h=7: `B(24,84) = 108 > 84`). QED

* (A4) **[diamond, project theorem C4]** There exist four distinct marks
  `a,b,c,d in H` such that five of the six pairs have `q = 7`; say
  `q(a,b) = q(a,c) = q(a,d) = q(b,c) = q(b,d) = 7`. The pair cd is free.

## 2. The common exterior site

Let `X in P` (so X is red to neither U nor V) be red to all four marks
`a,b,c,d`. Put

* `h = |R(X) n H|`  (so `h >= 4`),
* `q_U = q(U,X)`, `q_V = q(V,X)`  (both `<= 7`),
* `M = V \ ({U,V,X} u R(U) u R(V) u R(X))`   ("red to none of U,V,X"),
* `Q = R(X) n P`,   `p = |Q|`.

**Step 1 (h = 4, the p-identity, |M|).**
`X in P` gives `R(X) <= H + (R(U)\H) + (R(V)\H) + P`, hence

    p = 15 - q_U - q_V + h.                                          (1)

The triple `{U,V,X}` is red-independent, and its common red neighbourhood is
`R(U) n R(V) n R(X) = H n R(X)`, which has size h. By (A3), `h <= 4`; with h >= 4,

    h = 4,   and R(X) n H = {a,b,c,d}.                               (2)

Also `|R(U) u R(V) u R(X)| = 45 - (7 + q_U + q_V) + h = 42 - q_U - q_V`, so

    |M| = 58 - 3 - (42 - q_U - q_V) = 13 + q_U + q_V.                 (3)

Set `s = q_U + q_V - 4`, so `|M| = 17 + s` and `p = 15 - s`. Let
`g = #{ y in P \ Q : y in A_s for no s in {a,b,c,d} } >= 0`; then

    |A_a u A_b u A_c u A_d| = 33 - p - g = 18 + s - g.                (4)

**Step 2 (each chart lies in M; X is in all four charts).**
`A_s <= P`. If `y in A_s n R(X)` then `s,y,X` is a red triangle (s red to y, s
red to X by hypothesis, X red to y) - impossible. So `A_s n R(X) = {}`. Since
`y in A_s` is also red to neither U nor V, every `y in A_s \ {X}` lies in M; and
`X in A_s` because X is red to s and `X in P`. Hence

    A_s <= M u {X},  X in A_a n A_b n A_c n A_d,  A_s \ {X} <= M.     (5)

**Step 3 (chart intersections).** By (A2) and (A4),

    |A_s n A_t| = 5  for the five seven-pairs,   |A_c n A_d| = 1 + beta,
    where beta := q(c,d) - 3 in {0,1,2,3,4} (cap 7),                  (6)

and therefore `sum_{s<t} |A_s n A_t| = 26 + beta`.

**Step 4 (the K_m).** For `m in M` put `K_m = |R(m) n {a,b,c,d}|`. By (5),
`m in A_s <=> m` is red to s, for `m in M \ {X}`. For `m in M \ {X}`, the triple
`{U,V,m}` is red-independent with common red neighbourhood `H n R(m)`, so by (A3)
`|H n R(m)| <= 4`, and a fortiori

    K_m <= 4   for all m in M \ {X}.                                  (7)

Set `a_j = #{ m in M \ {X} : K_m = j }`, `j = 0,1,2,3,4`.

**Step 5 (the three counting identities).** Double counting the pairs (m,s) and
(m,{s,t}) and (m,{s,t,u}) with `m in M`, using (5):

    sum_m K_m = sum_s |A_s| = 4*13 = 52,
    sum_m C(K_m,2) = sum_{s<t} |A_s n A_t| = 26 + beta,
    sum_m C(K_m,3) = sum_{s<t<u} |A_s n A_t n A_u|,
    #{m : K_m = 4} = |A_a n A_b n A_c n A_d| - 1 .

`X` contributes `K_X = 4` (by (5) and (2)), `C(4,2) = 6` and `C(4,3) = 4`; and
`C(4,j) = 0` for j >= 5. So with `T = sum_{s<t<u}|A_s n A_t n A_u|` and
`T4 = |A_a n A_b n A_c n A_d|`:

    a_1 + 2a_2 + 3a_3 + 4a_4 = 48                                     (8)
    a_2 + 3a_3 + 6a_4 = 20 + beta                                     (9)
    a_3 + 4a_4 = T - 4                                                (10)
    a_4 = T4 - 1                                                      (11)

**Step 6 (inclusion-exclusion of the four charts).** Each `|A_s| = 13` by (A1), so

    |A_a u A_b u A_c u A_d| = 52 - (26 + beta) + T - T4 = 26 - beta + T - T4.

Comparing with (4) gives `beta = 8 - s + g + T - T4`, and by (10),(11)

    beta = 11 - s + g + a_3 + 3a_4.                                   (12)

**Step 7 (the contradiction).** Substitute (12) into (9):

    a_2 + 2a_3 + 3a_4 = 31 - s + g.                                   (13)

From (8) minus (13) minus `(a_0 + a_1 + a_2 + a_3 + a_4 = |M| - 1 = 16 + s)`:

    a_0 = (16+s) - a_1 - a_2 - a_3 - a_4
        = g - 1.                                                      (14)

*Check.* Using (13) and (8): `a_1 = 48 - 2a_2 - 3a_3 - 4a_4
= 2s - 14 - 2g + a_3 + 2a_4`, and
`a_2 = 31 - s + g - 2a_3 - 3a_4`; substituting in `16 + s` gives `a_0 = g - 1`.

Since `a_0 >= 0`, we get **g >= 1**. By (4),

    |A_a u A_b u A_c u A_d| = 18 + s - g <= 17 + s = 13 + q(U,X) + q(V,X) <= 27.

**Theorem.** In the uniform branch, if `q(U,V) = 7` and `a,b,c,d in H = R(U) n R(V)`
are four marks on which five of the six codegrees equal 7 (the diamond of (A4)),
and if `X in P` is red to all four, then

    |A_a u A_b u A_c u A_d| <= 13 + q(U,X) + q(V,X) <= 27,

where `A_s = R(s) n P`. In particular the **union-28 case of C7b never occurs**:
`|A_a u ... u A_d| = 28` is impossible, for every anchor type and every placement.

## 3. Corollaries of the same count

From (12) and `beta <= 4` we get `s = 11 + g + a_3 + 3a_4 - beta >= 11 + 1 - 4 = 8`,
and this is sharp; the resulting bound (checked exhaustively in
`check_counts.py`, every nonnegative solution satisfies it) is

    s >= 8,   i.e.   q(U,X) + q(V,X) >= 12.                            (15)

So a common exterior site forces the two centre-to-site codegrees to be large
(`q_U + q_V >= 12`, hence `s >= 8`). If a common site exists at all, its four
charts occupy exactly `18 + s - g = 14 + q_U + q_V - g` sites of the 33 outside
sites; with `s <= 10` (cap 7) and `g >= 1` that is 22..27 sites.

## 4. What is used, what is new, what is not proved

* **Used:** 15-regularity and triangle-freeness of the red graph; cap 7;
  (A3) = project lemma C1 (itself proved from 15-regularity + cap 7 +
  triangle-freeness); (A4) = project theorem C4 (the forced diamond). No other
  colour is used, and neither U15/T15 template is used. The conclusion therefore
  holds for any 15-regular triangle-free graph on 58 vertices with all codegrees
  at most 7, and hence a fortiori in the cap-7 world.
* **New:** (i) the *general* impossibility of the union-28 case, replacing the
  147 per-layout 42-vertex SAT proofs and the case split of `equality_README.md`;
  (ii) the sharp form `<= 13 + q_U + q_V <= 27` of C7 for diamond charts;
  (iii) the exact count relations (12),(13),(14) plus `q_U + q_V >= 12`, which
  describe *every* common-site configuration.
* **Not proved here:** the common site itself is not excluded. The count above is
  consistent with `g >= 1`: e.g. `s = 10` (`q_U = q_V = 7`), `g = 1`,
  `a_3 = a_4 = 0` gives `(a_0,a_1,a_2) = (0,4,22)`, `beta = 2` (so `q(c,d) = 5`),
  `T4 = 1`, `T = 4`, i.e. 22 sites of M red to exactly two marks, 4 red to exactly
  one, no site of M red to three or four, and one unused exterior site. Excluding that residual case needs more than
  these counts (the 42-vertex full-colour computations suggest the U15/T15 link
  structure is needed there, and a red-only 42-vertex relaxation of the
  common-site picture is satisfiable - see `scope.md`).

## 5. Reproducible arithmetic

`check_counts.py` solves the six linear relations of Steps 5-6 symbolically
(`a_0 = g-1`), and separately verifies over the whole admissible integer box
(`0 <= s <= 10`, `0 <= beta <= 4`, `0 <= g <= 39`, `a_3,a_4` small) that no
nonnegative integer solution has `g = 0`, and that all solutions have `s >= 8`.
Both checks are exact and run in under a second.

The 42-vertex computations in the archive at union 28 are consistent with the
theorem: a *physical placement* of four charts only has to avoid forced
monochromatic triangles, so it need not obey cap 7 or the triple bound, and the
147 layouts found there are not graphs.
