# Global degree/intersection consequences of Lemma D

## Result

Ten standalone Lean declarations in `GlobalDegreeSum.lean` prove new degree-sum,
intersection and global-neighbourhood consequences of `K58.lemmaD`. The file
imports `K58.LemmaD`; it does not import or invoke Theorem C and does not modify
the production K58 sources or ledgers.

Write $Z_v=N_c(v)$. For active partners $p_d$ in distinct non-$c$ colours
$d\in D$, with $k=|D|$, the first theorem is the nontruncating degree-sum form

$$n+5k\le 49+|Z_x|+\sum_{d\in D}|Z_{p_d}|.$$

At $n=58$ this is $9+5k\le \deg_c(x)+\sum_d\deg_c(p_d)$. The proof is only
Lemma D followed by the ordinary union bound; it does not replace any degree by
its cap 16.

For one edge $xp$ whose colour is not $c$, the general intersection form is

$$|Z_x\cap Z_p|+n\le44+\deg_c(x)+\deg_c(p).$$

Indeed, $D_1$ gives $n\le44+|Z_x\cup Z_p|$, and
$|Z_x\cup Z_p|=\deg_c(x)+\deg_c(p)-|Z_x\cap Z_p|$. At $n=58$ the displayed
inequality becomes $|Z_x\cap Z_p|+14\le\deg_c(x)+\deg_c(p)$; in particular the
degree sum itself is at least 14. If the degree sum equals 14, the intersection
is empty and the union has exactly 14 vertices.

For the actual non-$c$ neighbourhood
$S=\{p\ne x:\operatorname{col}(x,p)\ne c\}$, two further theorems give
$|S|+\deg_c(x)=57$ and

$$\sum_{p\in S}|Z_x\cap Z_p|+14|S|
 \le |S|\deg_c(x)+\sum_{p\in S}\deg_c(p).$$

The degree-only aggregate obtained by deleting the nonnegative intersection sum
is also registered separately. Every sum is over actual non-$c$ neighbours;
`Finset.univ.erase x` handles the dummy diagonal, and every pair application
has an explicit proof of $x\ne p$ and $\operatorname{col}(x,p)\ne c$.

## Verification

`build.log` records a successful direct `lean` check and `#print axioms` for all
ten public declarations. Every one uses exactly
`[propext, Classical.choice, Quot.sound]`; there is no `sorry`, `sorryAx`,
`native_decide`, new axiom or `unsafe` declaration.

`verify.py` independently parses the two retained good colourings, rechecks
every unordered triple, and evaluates the general inequalities on:

* all **400,100** rainbow partner-family instances in the supplied $K_{40}$ and
  $K_{41}$ colourings (189,984 and 210,116 respectively);
* all **4,800** unordered non-$c$ endpoint/colour pairs (2,340 and 2,460).

Input SHA-256 identities are recorded in `small-models.json`. The minima of RHS
minus LHS are 16/18/21 and 16/19/22 for the family form at $k=1,2,3$, and 14 for
the intersection form on each model. These are implementation regressions, not
substitutes for the Lean proof and not $K_{58}$ sharpness experiments.

Reproduce from this member directory with:

```sh
bash global/verify.sh
```

Or run the steps directly:

```sh
ROOT=$(cd ../../.. && pwd)
cd "$ROOT"
export LEAN_PATH="$ROOT/lean:$ROOT/lean/replay/.catalogue/lib:$LEAN_PATH"
set -o pipefail
lean .ultramath/smx4rm4m3/m5/global/GlobalDegreeSum.lean \
  2>&1 | tee .ultramath/smx4rm4m3/m5/global/build.log
cd .ultramath/smx4rm4m3/m5
python3 global/verify.py
sha256sum -c global/SHA256SUMS
```

## Scope and limitations

This is a new structural corollary package, not a proof of Lemma L and not a
parent or row exclusion. No solver was run under this direction. The equality
case at degree sum 14 is a theorem about any hypothetical good $K_{58}$
colouring; no such equality example is constructed, so no $K_{58}$ sharpness
claim is made. The frozen-cover and second-sender counts are untouched.

Earlier consideration of degree-16 arm regularity was abandoned because it was
already `K58.arm_degree_sixteen`. Earlier case-1063 CNF scratch files belong to
an abandoned exact-parent direction: its row was subsequently identified as the
$(15,14,14,14)$ family assigned elsewhere. They were never solved and are not
part of this result.
