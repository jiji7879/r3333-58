# Independent audit of Lemma D_k and its consequences

## Verdict

The stated Lemma D_k and its triple corollary are valid for every good edge
4-colouring of `K_n`. The two-sender and three-partner `K_58` consequences also
follow, with the hypotheses stated explicitly below. The proof does not use
Theorem C.

Throughout, *good* means that there is no monochromatic triangle. Fix a colour
`c`, write `Z_v=N_c(v)`, and regard all neighbourhoods as finite sets. In
particular `v notin Z_v`.

## 1. The two Ramsey inputs

**Two colours.** Every 2-colouring of the edges of `K_6` has a monochromatic
triangle: at a vertex, three incident edges have one colour; an edge of that
colour among their endpoints closes a triangle, and otherwise those three edges
form a triangle in the other colour. Consequently a triangle-free set whose
internal edges use only two fixed colours has at most five vertices.

**Three colours.** Every 3-colouring of `K_17` has a monochromatic triangle. At
a vertex some colour occurs on at least six of its sixteen incident edges.
Those six neighbours cannot use that colour internally, so the two-colour
result applies. Thus, for every vertex `v` and colour `e`,

$$|N_e(v)|\le 16. \tag{1}$$

Indeed, no internal edge of `N_e(v)` has colour `e`, since it would make a
monochromatic triangle with `v`; its induced colouring therefore uses only the
other three colours.

## 2. Endpoint bound and its orientation

Let `x!=p` and let

$$d=\operatorname{col}(x,p)\ne c.$$

Let `e,f` be the two colours other than `c,d`. The endpoint `p` belongs to
`N_d(x)`. Partition `N_d(x)\{p}` according to `col(p,r)`. That colour cannot
be `d`, since `x,p,r` would otherwise be a `d`-triangle. Hence

$$N_d(x)=\{p\}\sqcup C\sqcup S_e\sqcup S_f, \tag{2}$$

where

$$C=\{r\in N_d(x)\setminus\{p\}:\operatorname{col}(p,r)=c\},
\qquad
S_g=\{r\in N_d(x)\setminus\{p\}:\operatorname{col}(p,r)=g\}.$$

The no-loop convention gives the exact identity

$$C=Z_p\cap N_d(x). \tag{3}$$

Moreover,

$$Z_p\cap N_d(x)\subseteq Z_p\setminus Z_x, \tag{4}$$

because every `r in N_d(x)` satisfies `col(x,r)=d!=c`, hence `r notin Z_x`.
This is the required orientation: the degree **at `x`** is bounded using new
`c`-neighbours **of its partner `p`**. No reverse difference `Z_x\Z_p` occurs.

For either `g in {e,f}`, an internal edge of `S_g` cannot have colour `g`
(a triangle with `p`) or colour `d` (a triangle with `x`). It therefore uses
only the other two colours, and Section 1 gives `|S_g|<=5`. The endpoint `p`
was excluded from all three parts and is counted once in (2). Thus

$$|N_d(x)|\le 1+|C|+5+5
 =11+|Z_p\cap N_d(x)|
 \le 11+|Z_p\setminus Z_x|. \tag{5}$$

Empty parts cause no problem: the three parts are disjoint by definition, so
(2) remains an exact partition.

## 3. Lemma D_k

Let `1<=k<=3`. Choose partners `p_1,...,p_k` at `x` such that

$$d_i=\operatorname{col}(x,p_i)\ne c$$

and the `d_i` are pairwise distinct. Put

$$C_i=Z_{p_i}\cap N_{d_i}(x),\qquad
O=\left(\bigcup_{i=1}^k Z_{p_i}\right)\setminus Z_x.$$

By (4), every `C_i` is a subset of `O`. Furthermore the `C_i` are pairwise
disjoint, because `C_i` lies in `N_{d_i}(x)` and these colour neighbourhoods are
disjoint. This disjointness is essential: summing the separate bounds
`|Z_{p_i}\Z_x|` would double-count points lying in two partner neighbourhoods,
whereas

$$\sum_{i=1}^k |C_i|
 =\left|\bigcup_{i=1}^k C_i\right|\le |O|. \tag{6}$$

The three non-`c` colour classes at `x` partition
`V\setminus({\{x\}}\cup Z_x)`. Apply (5) to the `k` selected classes and (1) to
each of the other `3-k` classes. Using (6),

$$n-1-|Z_x|
 \le 11k+16(3-k)+\sum_i|C_i|
 \le 11k+16(3-k)+|O|. \tag{7}$$

Finally, `Z_x` and `O` are disjoint and their union is
`Z_x\cup Z_{p_1}\cup...\cup Z_{p_k}`. Since
`11k+16(3-k)=48-5k`, equation (7) rearranges to

$$\boxed{\left|Z_x\cup Z_{p_1}\cup\cdots\cup Z_{p_k}\right|
 =|Z_x|+|O|\ge n-49+5k.} \tag{D_k}$$

Equivalently, with no subtraction at all, `n+5k <= 49+|union|`; this is
also the appropriate nontruncating form for a Lean statement over the natural
numbers. At `n=58`, the lower bounds for `k=1,2,3` are respectively
`14,19,24`.

## 4. Triple corollary

Suppose `x,y,z` are distinct and all three edges among them have colours other
than `c`. If no vertex sees the other two in different colours, then the two
edge colours at each vertex agree. Equality propagates around the connected
triangle: all three edges have one common non-`c` colour, producing a
monochromatic triangle. Hence some vertex, after relabelling say `x`, has
`col(x,y)!=col(x,z)`, both different from `c`. Applying `(D_2)` there gives

$$\boxed{|Z_x\cup Z_y\cup Z_z|\ge n-39.} \tag{8}$$

The union is symmetric, so it does not matter which vertex becomes the centre.
The nontruncating equivalent is `n <= 39+|Z_x union Z_y union Z_z|`.
At `n=58`, the bound is `19`.

## 5. The K_58 consequences

All arithmetic below is in the integers; no truncated natural-number
subtraction is being used.

### (a) Two near/full copies of an exact 15/16 neighbourhood

Let `r,p_1,p_2` be pairwise non-`c` joined and let
`|Z_r|=m in {15,16}`. Suppose each partner has at least 15 points of `Z_r`
in its `c`-neighbourhood and `|Z_{p_i}|<=16`. Then
`|Z_{p_i}\setminus Z_r|<=1`, and therefore

$$|Z_r\cup Z_{p_1}\cup Z_{p_2}|
 \le m+1+1=
 \begin{cases}18&m=16,\\17&m=15.\end{cases}$$

Both contradict (8), whose lower bound is 19. When `m=15`, the overlap
hypothesis is exactly full containment `Z_r subset Z_{p_i}`. Full containment
for `m=16` is an even stronger special case (the union then has size at most
16). Thus the claimed full-containment consequence is valid **under the stated
pairwise non-`c` hypothesis**, and the usual `15`-overlap near-copy formulation
is also covered. Full containment by itself forces each central edge
`col(r,p_i)` to be non-`c`, but it does not force `col(p_1,p_2)` to be non-`c`;
that last edge hypothesis must come from the application (as it does in the
root-class parents below) or from a separate argument.

### (b) No two senders with a two-point outside union

Fix vertex 17 with `|Z_17|=16`, and define `B_v=Z_v\setminus Z_17`. If
`17,x,y` are pairwise non-`c` joined, then

$$Z_{17}\cup Z_x\cup Z_y=Z_{17}\cup B_x\cup B_y,$$

so

$$|Z_{17}\cup Z_x\cup Z_y|\le16+|B_x\cup B_y|.$$

Consequently `|B_x\cup B_y|<=2` gives upper bound 18, contradicting 19 from
(8). This uses neither Theorem C nor a preliminary assumption that the two
edges at 17 have different colours; the triple argument chooses a suitable
centre, possibly `x` or `y`.

This includes, under the pairwise non-`c` hypothesis:

* an exact copy (`B_x=empty`) together with a partner having overlap at least
  14 and `|Z_y|<=16`, so `|B_y|<=2`;
* two such overlap-14 partners adding the same two points `S` outside `Z_17`,
  so `B_x cup B_y=S` has size at most two.

In particular, two overlaps of at least 15 give `|B_x|,|B_y|<=1`, hence the
required `|B_x cup B_y|<=2` immediately.

### (c) Three different partner colours at 17

Suppose 17 sees `p_1,p_2,p_3` in three pairwise-different non-`c` colours.
If `|Z_{p_i}|<=16` and each overlaps the 16-point `Z_17` in at least 14 points,
then `|Z_{p_i}\setminus Z_17|<=2`. Hence

$$\left|Z_{17}\cup Z_{p_1}\cup Z_{p_2}\cup Z_{p_3}\right|
 \le16+2+2+2=22,$$

while `(D_3)` at 17 gives at least `58-49+15=24`, a contradiction. No
pairwise non-`c` hypothesis among the partners is needed for this application.

### (d) The fixed 16/17 outside bound, and the role of 18

Fix distinct vertices 16 and 17 and put `U=Z_16 union Z_17`. For every `z`
for which `16,17,z` are pairwise non-`c` joined, equation (8) and the exact
disjoint decomposition `U union Z_z = U sqcup (Z_z\setminus U)` give

$$19\le |Z_{16}\cup Z_{17}\cup Z_z|=|U|+|Z_z\setminus U|,$$

and therefore exactly the claimed bound

$$\boxed{|Z_z\setminus(Z_{16}\cup Z_{17})|\ge19-|Z_{16}\cup Z_{17}|.} \tag{9}$$

If in addition `|Z_16 union Z_17|<=16`, the right side is at least 3. Since
`Z_z\setminus U` is a subset of `Z_z\setminus Z_17`, it follows rigorously that
`Z_z` also has at least three points outside `Z_17`. If `|Z_17|=16`, the union
hypothesis actually forces `U=Z_17`; equality is sufficient but not necessary
for the preceding containment argument.

If instead the available new fact is `Z_18=Z_17` (18 is an exact copy of 17),
one may apply (9) to the fixed pair **17,18**, provided `17,18,z` are pairwise
non-`c` joined. Then the displayed outside set is directly
`Z_z\setminus Z_17`, and its size is at least 3. This is a different,
perfectly valid route. Exactness of 18 alone should not be silently combined
with a triple on the unrelated pair 16,17. If 16 and 17 already have identical
neighbourhoods, the pair 16,17 suffices and 18 plays no role.

The quantifier on `z` must always retain the pairwise non-`c` hypotheses. In
particular, three identical pairwise non-`c` neighbourhoods are already
impossible at `K_58`: their union would have size 16, below 19. Thus including
an identical third vertex as `z` yields a contradiction, not a model in which
its observed outside-set size is simultaneously zero and at least three.

## 6. Exact consequence for parents 1166, 1825, 1828

For each of these shape-555 parents, `Z_17` has size 16 and `17,18,19` lie in
one critical-colour neighbourhood of the root. They are therefore pairwise
non-critical-colour joined: such an edge would close a monochromatic triangle
with the root.

For a parent `P`, let `F_{P,x}` be an exact formula on that parent's original
base expressing the additional guard

$$|Z_x\cap Z_{17}|\le14.$$

If independently checked UNSAT refutations of `F_{P,18}` and `F_{P,19}` are
available (with any capped-to-original-base bridge already discharged), then
every model of `P` has both overlaps at least 15. The degree cap (1) gives
`|Z_18|,|Z_19|<=16`, hence

$$|B_{18}|,|B_{19}|\le1,\qquad |B_{18}\cup B_{19}|\le2.$$

Section 5(b) now contradicts a model of `P`. Therefore **only `F_18` and
`F_19` are required for this alternate D-based route; `F_20` is not required**.
This is a conditional semantic reduction, not a claim that new guard artifacts
exist for 1825 or 1828 or that any capped formula suffices without a bridge.

The existing direct bare-parent UNSAT certificates for 1166, 1825 and 1828 are
independent and remain the actual parent closures. Nothing here closes a new
case or changes an artifact. Accordingly the recorded global state remains
**101,594 CERTIFIED / 11,585 OPEN**, with the second-sender state
**65,790 / 28,738 / 8,061**.

## 7. Scope relative to small models

At `K_40` or `K_41`, the triple lower bound is only `n-39=1` or `2`; the `K_58`
contrast `19>18` is unavailable. Thus the existing small-model exact-copy
examples do not falsify these conclusions. No local conclusion below the
stated `n=58` threshold is claimed.

## 8. Reproducible finite checks

From this member's directory, run:

```sh
python3 audit.py
```

The retained `audit.log` reports `ALL INDEPENDENT FINITE CHECKS PASSED` for:

* all 32,768 two-colourings of `K_6`, with no monochromatic-triangle-free one;
* all 65,536 16-bit assignments for the direct sixteen-clause at-most-14
  encoding, with zero semantic mismatches;
* the `K_58` arithmetic and the abstract 18-point and 22-point set examples;
* the supplied good `K_40` and `K_41` colourings, replayed from their edge
  lists. Every endpoint instance, every distinct-colour `D_1,D_2,D_3` instance,
  and every pairwise non-`c` triple instance passed. There were respectively
  4,680 and 4,920 endpoint checks, 189,984 and 210,116 combined `D_k` checks,
  and 17,146 and 18,433 triple checks;
* reconstruction of the three parent case tuples and their fixed `Z_17` sets,
  confirming size 16 for 1166, 1825 and 1828.

These finite runs support the general proof; they do not replace it and are not
`K_58` models. No large DRAT proof was freshly replayed in this direction, and
no Lean claim is made in this manuscript.
