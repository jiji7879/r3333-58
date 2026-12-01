# Parametric form of Lemma D_k and exact outside-set consequences

## Scope

This note proves the result directly from a good edge 4-colouring: the graph is
complete, edges are labelled by four colours, and no triangle is
monochromatic.  It does not assume the proposed lemma, Theorem C, or any
parent/cover statement.  The strengthening consists of bounds for **every**
rainbow subfamily of partners; the universal constant `n-49+5k` is unchanged.

## 1. Ramsey bounds and degree cap

Write `Z_v=N_c(v)` and `N_d(v)` for the colour neighbourhoods.

If a finite set has all internal edges in two colours and has at least six
vertices, choose a vertex `v`. Three of its neighbours have the same colour on
their edge from `v`. An internal edge of that colour makes a monochromatic
triangle with `v`; otherwise those three internal edges all have the second
colour and make a triangle. Thus such a set has size at most five.

If a set has at least 17 vertices and all internal edges in three colours, a
vertex has six neighbours in one colour. Those six have no internal edge of
that colour, so their internal edges use only the other two colours, contrary
to the preceding paragraph. Hence such a set has size at most 16.

For every `v,d`, the internal edges of `N_d(v)` avoid `d`, since an internal
`d`-edge would close a `d`-triangle with `v`. They therefore use only the other
three colours, and

    |N_d(v)| <= 16.                                                       (1)

## 2. Refined endpoint bound and its orientation

Let `x != p`, put `d=col(x,p)`, and assume `d != c`. Then

    |N_d(x)| <= 11 + |Z_p ∩ N_d(x)|
             <= 11 + |Z_p \ Z_x|.                                       (2)

The orientation is important: it is the partner's set `Z_p` which occurs, and
the first intersection is with `N_d(x)`.

To prove (2), isolate the endpoint `p` in `N_d(x)`. For every
`r in N_d(x)\{p}`, the colour `col(p,r)` cannot be `d`, or `x,p,r` would be a
`d`-triangle. It is therefore `c`, `e`, or `f`, where `e,f` are the two colours
other than `c,d`. These three possibilities partition `N_d(x)\{p}`.

The `c`-part is exactly `C=Z_p ∩ N_d(x)`. Every `r in C` has
`col(x,r)=d != c`, so `r notin Z_x`; hence `C subset Z_p\Z_x`.

For `g=e,f`, let `S_g` be the `g`-part. Its internal edges avoid `g` (a triangle
with `p`) and avoid `d` (a triangle with `x`). They consequently use only two
colours, so the two-colour bound gives `|S_g|<=5`. Adding the endpoint exactly
once gives `1+|C|+|S_e|+|S_f| <= 11+|C|`, which proves (2).

## 3. Parametric rainbow-subfamily lemma

Let `p_1,...,p_k` be partners of `x`, with `d_i=col(x,p_i) != c` and the `d_i`
pairwise distinct. For any subfamily of these partners, define

    C_i = Z_(p_i) ∩ N_(d_i)(x),       O = (union_i Z_(p_i)) \ Z_x.

Each `C_i` is contained in `O`. Moreover the `C_i` are pairwise disjoint,
because `C_i subset N_(d_i)(x)` and neighbourhoods of distinct colours at `x`
are disjoint. This is the disjointness needed below; the larger sets
`Z_(p_i)\Z_x` need not be disjoint.

Partition the three non-`c` degrees at `x`, use (2) for the selected `k`
classes, and use (1) for the other `3-k` classes. Then

    n-1-|Z_x|
      <= 11k + 16(3-k) + sum_i |C_i|
       = 48-5k + |union_i C_i|
      <= 48-5k + |O|.                                                  (3)

Since `Z_x` and `O` are disjoint,

    |Z_x union (union_i Z_(p_i))|
      = |Z_x| + |O|
     >= n-49+5k.                                                       (4)

This is Lemma D_k, for `k=1,2,3`. The proof also gives `k=0`, namely
`|Z_x|>=n-49`. At `n=58`, the right sides for `k=0,1,2,3` are `9,14,19,24`.

**Why the coarse differences cannot simply be summed.** If one uses only
`|N_(d_i)(x)|<=11+|Z_(p_i)\Z_x|`, the resulting errors can overlap. In general
`sum_i|Z_(p_i)\Z_x| >= |(union_iZ_(p_i))\Z_x|`, not the reverse. The proof in
(3) avoids this false step by first intersecting with the disjoint colour
classes `N_(d_i)(x)`.

### Arbitrary partner families and representatives

The same argument applies to every rainbow subfamily of an arbitrary family of
partners at `x`. If the family spans `r` distinct non-`c` colours, choose one
representative of each colour. Then (4) for those representatives, followed by
enlarging the union, gives

    |Z_x union (union_p Z_p)| >= n-49+5r.                              (5)

More useful computationally, **each** rainbow subfamily has its own inequality
(4); there is no need to select just one maximum subfamily in advance.

## 4. Triple corollary

Let `x,y,z` be distinct and pairwise joined in colours other than `c`. If
`col(x,y) != col(x,z)`, use D_2 at `x`. Otherwise call their common colour `d`.
If `col(y,z)=d`, the triangle is monochromatic, a contradiction; otherwise
`col(y,x)=d != col(y,z)`, and D_2 applies at `y`. In either case,

    |Z_x union Z_y union Z_z| >= n-39.                                 (6)

At `n=58` this is at least 19.

## 5. Exact outside-set form at a fixed base

Fix a base vertex `a`, write `A=Z_a`, `m=|A|`, and for a partner `v` define
`B_v=Z_v\A`. The following identities use disjointness of `A` and every `B_v`.

For a rainbow family of `k` partners at `a`, (4) is equivalent to

    |union_i B_(p_i)| >= n-49+5k-m.                                    (7)

If `a,x,y` are pairwise non-`c`, (6) is equivalent to

    |B_x union B_y| >= n-39-m.                                         (8)

The pair statement (8) needs no distinct-colour assumption at `a`; the rotation
in Section 4 supplies the rainbow pair at `a`, `x`, or `y`.

At `n=58,m=16`, (8) says `|B_x union B_y|>=3`. For a rainbow triple at `a`, (7)
says that the three outside sets have union at least 8. If `m=15`, the
corresponding numbers are 4 and 9.

These outside-set bounds are the parametric strengthening: they apply to every
eligible subfamily and are directly comparable with overlap restrictions.

## 6. The stated n=58 consequences

### (a) Full containment of an exact 15/16-point neighbourhood

Let `M=Z_a` have size `m in {15,16}`, and suppose `M subset Z_(p_i)` for two
partners. By (1), each partner has `|Z_(p_i)|<=16`, so
`|B_(p_i)|<=16-m`. Therefore

    |M union Z_(p_1) union Z_(p_2)| <= m+2(16-m).

For `m=16`, this upper bound is 16 (so in particular at most 18); for `m=15`,
it is exactly 17. If `a,p_1,p_2` are pairwise non-`c`, (6) requires at least
19, a contradiction. If instead the two edges at `a` have distinct non-`c`
colours, D_2 already supplies the same lower bound 19. Only one of these two
standard hypotheses is needed; neither version permits both containments.

### (b) Pair exclusion and the two outside-set examples

Assume `|Z_17|=16`, and `17,x,y` pairwise non-`c`. Then (8) gives

    |Z_17 union Z_x union Z_y| = 16+|B_x union B_y| >= 19.

Consequently `|B_x union B_y|<=2` is impossible. This immediately covers:

* two overlap-at-least-15 partners, for which each `|B|<=1`;
* an exact copy (`B_x=empty`) together with an overlap-at-least-14 partner
  (`|B_y|<=2`);
* two overlap-at-least-14 partners whose additions lie in the same two-point
  set.

There is no blanket exclusion of two arbitrary overlap-14 partners from the
pair bound alone: if their outside sets have union at least 3, the cardinal
obstruction disappears. The remaining exact pair constraint is precisely
`|B_x union B_y|>=3`.

### (c) Three partners in three non-c colours

If `17` sees `p_1,p_2,p_3` in the three different non-`c` colours, D_3 gives

    |Z_17 union Z_(p_1) union Z_(p_2) union Z_(p_3)| >= 24.

Overlap at least 14 with the 16-point `Z_17`, together with `|Z_(p_i)|<=16`,
gives `|B_(p_i)|<=2`. Hence the union is at most `16+3*2=22` (more precisely,
its outside part has size at most 6), while (7) requires that outside part to
have size at least 8. This is a contradiction. No Theorem-C hypothesis is
used.

### (d) Fixed vertices 16,17 and an eligible z

Assume `16,17,z` are pairwise non-`c`; mere distinctness in the whole graph is
not sufficient for this application. Put `U=Z_16 union Z_17`. Then (6) gives
the exact disjoint decomposition

    |U| + |Z_z\U| = |U union Z_z| >= 19,

so

    |Z_z\U| >= 19-|U|.                                                 (9)

For `|U|=16,17,18`, the respective lower bounds are `3,2,1`. The proof is
purely the triple corollary and set arithmetic.

If it is independently known that `|U|<=16`, then since `Z_17 subset U`,

    |Z_z\Z_17| >= |Z_z\U| >= 3.

This is the required justification for the claimed `>=3` outside `Z_17`.
No property of vertex 18 is needed in this inference. Saying only that "18 is
an exact copy" does not replace the hypothesis `|U|<=16` (or another suitable
union bound), nor does it remove the pairwise non-`c` requirement for each
eligible `z`.

### Parents 1166, 1825, 1828

For a fixed parent, suppose exact UNSAT proofs relative to that same parent
exclude `|Z_x∩Z_17|<=14` for both `x=18` and `x=19`. Every surviving parent
model would therefore have overlap at least 15 at both vertices, hence
`|B_18|,|B_19|<=1`. Since `17,18,19` are pairwise non-`c` in this geometry,
Section 6(b) rules out the model. Thus only `F_18` and `F_19` are needed for
this alternative argument; `F_20` is redundant.

This conditional logic does not assert that new finite proofs exist and does
not transfer a proof from a strengthened/capped formula without the required
semantic bridge. Parents 1166, 1825 and 1828 already have independent direct
bare-parent certificates. The argument above is corroboration only: it neither
closes them again nor changes any exclusion or second-sender totals.

## 7. Why K40/K41 copy examples do not falsify the K58 exclusions

The numerical obstruction is genuinely `n`-dependent. At `n=40,41`, D_2 gives
only `1,2`, D_3 gives only `6,7`, and the pair outside-set lower bound with
`m=16` is the trivial negative number `n-55`. Thus small exact-copy examples
can and do satisfy all these inequalities.

For `m=16`, an outside union of at most two first contradicts (8) when
`n-39-16>2`, namely at `n=58`. For `m=15`, the same comparison first becomes
contradictory at `n=57`. These thresholds explain why small models are not
counterexamples to the K58 consequence.

## 8. Reproducible finite checks

`parametric_check.py` uses only exact Python integers and finite frozensets. It
checks all numerical claims above, constructs the abstract containment and
near-copy set examples, exhaustively checks all 16 ordered pairs of subsets of a
two-point outside universe, and exhaustively checks all `22^3=10648` ordered
triples of sets of size at most two on a six-point outside universe. The latter
confirms maximum outside union 6 versus required 8. It also checks that all
4350 triples satisfying the three pair lower bounds are still excluded by D_3.

Run:

    python3 parametric_check.py

The checked output is retained in `parametric-check.log`, with full details in
`parametric-check.json`. These are abstract set checks, not finite colouring
models, solver runs, parent closures, or evidence of satisfiability for any
configuration that survives a cardinal inequality.

## 9. What is not claimed

No Lean formalization is included in this direction. No C5/K16 catalogue,
finite colouring, parent CNF, DRAT proof, global cover, or second-sender table
is modified or recertified here. In particular, the certified/open counts stay
as supplied, and no new case closure is asserted.
