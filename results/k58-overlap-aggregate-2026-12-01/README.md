# Aggregate central overlaps from Lemma D

## New structural result

For a good edge-four-colouring of $K_n$, let $x$ be a centre, $c$ a colour,
$m=|N_c(x)|$, and let $p_d$ be partners at $x$ whose edge colours $d$ are
pairwise distinct and differ from $c$. Writing $k=|D|$,

$$O=\sum_{d\in D}|N_c(p_d)\cap N_c(x)|,\qquad B=\sum_{d\in D}|N_c(p_d)|.$$

The new exact nontruncating inequality is

$$n+5k+O\le49+m+B.$$

It follows from Lemma D together with the correctly directed bound

$$\left|N_c(x)\cup\bigcup_{d\in D}N_c(p_d)\right|
\le m+\sum_{d\in D}|N_c(p_d)\setminus N_c(x)|,$$

and the exact identity $\sum_d|N_c(p_d)\setminus N_c(x)|+O=B$. The proof does
not bound a union by a sum of overlapping coarse differences. It imports only
`K58.LemmaD`, not Theorem C.

At order 58, the aggregate inequalities become $O+9+5k\le m+B$ and, using
$B\le16k$, $O+9\le m+11k$. Therefore, when $m\le14$:

* a rainbow **pair** cannot have overlaps at least 14 with the low base;
* a rainbow **triple** cannot have overlaps at least 13 with the low base;
* a pair with both overlaps at least 13 forces one active partner of
  $c$-degree 16 (otherwise $45\le44$);
* a triple with all overlaps at least 12 forces one active partner of
  $c$-degree 16 (otherwise $60\le59$).

These constraints apply at low colours of $(15,14,14,14)$ **if** the respective
rainbow constellations are available. Nothing proves that those constellations
must occur, proves Lemma L, or closes an instance. The next cardinal boundary
examples are explicitly abstract sets, not good colourings or existence claims.

## Formal and independent verification

`lean/K58/OverlapAggregate.lean` supplies seven declarations and is registered
in `lean/order.txt` and `lean/K58/Check.lean`. The integrated source is the
accepted member source verbatim up to relocation of its axiom-print commands.
There is no `sorry`, `admit`, `native_decide`, or new axiom. Each new declaration
uses only `[propext, Classical.choice, Quot.sound]`.

`work/OverlapAggregate.lean` is the full exported statement/proof module used
by the package verifier. `work/check_overlap_aggregate.py` independently
checks all **400,100** rainbow instances in the supplied good $K_{40}$ and
$K_{41}$ colourings and the two abstract numerical boundaries; these are
regressions for the already proved inequality, not a replacement for proof.

From the repository root:

```sh
bash results/k58-overlap-aggregate-2026-12-01/verify.sh
bash lean/build.sh
```

## Scope

No CNF, solver result, or DRAT certificate is included, and no parent or ledger
changes are claimed. The frozen cover remains **101,594 CERTIFIED / 11,585
OPEN**. The separate second-sender split remains **65,790 exclusions / 28,738
effective cases remaining / 8,061 open hard parents**.
