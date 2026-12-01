# Lemma D: verified mathematics and Lean integration

Date: 2026-12-01

## Result

For a triangle-free edge-four-colouring of $K_n$, put $Z_v=N_c(v)$. If partners
$p_1,\ldots,p_k$ of $x$ have distinct colours $d_i=\operatorname{col}(x,p_i)\ne c$,
then, in non-truncating form,

$$n+5k\le49+\left|Z_x\cup\bigcup_iZ_{p_i}\right|.$$

Thus the integer lower bound is $n-49+5k$, or $14,19,24$ at $n=58$ for
$k=1,2,3$. The formal theorem works for every finite set of active colours,
including the empty set.

The endpoint partition supplies the refined disjoint parts
$C_i=Z_{p_i}\cap N_{d_i}(x)$. Each lies outside $Z_x$, distinct colours make them
disjoint, and the two passive parts have at most five vertices each. Hence
$|N_{d_i}(x)|\le11+|C_i|$. Bounding the other $3-k$ colour degrees by 16 yields
$11k+16(3-k)+|\bigcup_iC_i|$, which proves the result after the exact
neighbourhood partition. The coarse differences $Z_{p_i}\setminus Z_x$ cannot be
summed in place of these disjoint $C_i$.

The formal corollaries are:

* three distinct, pairwise non-$c$-joined vertices have union at least $n-39$
  (19 at order 58), by rotating to a centre with two differently coloured
  incident edges;
* such a triple cannot have only two points in the union of its two outside
  neighbourhoods relative to a 16-point centre neighbourhood: this bounds the
  union by $18<19$;
* two partners in distinct non-$c$ colours, each with overlap at least 15 with
  the centre, are impossible;
* partners in all three non-$c$ colours, each with overlap at least 14 with the
  centre, are impossible: their union is at most $22<24$.

The proofs do not invoke Theorem C. The pairwise non-$c$ and distinctness
conditions in the statements are essential, especially with the dummy diagonal
in `EdgeCol`. Arbitrary overlap-14 pairs are not all excluded by the pair
argument; the precise condition is an outside union of at least three.

## Formal artifact

`lean/K58/LemmaD.lean` is in `lean/order.txt` immediately after `Attachment`.
All 18 public declarations are registered in `lean/K58/Check.lean`. The proof
contains no `sorry`, `native_decide`, or new axiom; only
`[propext, Classical.choice, Quot.sound]` is accepted.

* `mathematical-proof.md`: independently derived mathematical proof and
  hypothesis/consequence audit.
* `parametric-proof.md`: exact rainbow-subfamily and outside-set forms.
* `specification-audit.md`: comparison with the existing Lean definitions and
  source hypotheses, including subtraction and non-$c$ requirements.
* `build.log`: full integrated project-build output after integration.
* `lean-verify.log`: a separate import-and-axiom check from this package.
* `audit.py`, `parametric_check.py`: exact independent supporting checks.
* `Axioms.lean`, `verify.sh`: reproduction entry points.

Run from the repository root:

```sh
bash results/k58-lemma-d-2026-12-01/verify.sh
bash lean/build.sh
```

The Python checks include every two-colouring of $K_6$, every assignment to the
16-clause at-most-14 guard gadget, all tested $D_k$/triple configurations in
the supplied good $K_{40}$ and $K_{41}$ colourings, and abstract outside-set
examples. They are finite support and regression checks, **not** substitutes for
the mathematical or Lean proofs.

## Concrete instance audit

The companion [F18/F19 package](../k58-lemma-d-instances-2026-12-01/README.md)
rebuilds and replays six exact overlap-guard formulas for parents 1166, 1825
and 1828. This makes the alternate Lemma-D/triple proof route concrete for
those three already excluded parents; **it does not add exclusions.**

## Scope: no new case closure

This result establishes structural theorems, not the existence or nonexistence
of a good $K_{58}$ colouring. It does not produce an F18/F19 CNF or DRAT proof,
discharge the capped-to-row bridge, close 06861, or alter any row status.
The frozen cover remains **101,594 CERTIFIED / 11,585 OPEN**, and the separate
second-sender state remains **65,790 exclusions / 28,738 effective cases
remaining / 8,061 open hard parents**. The already certified direct parent
closures 1166, 1825 and 1828 are not counted again.
