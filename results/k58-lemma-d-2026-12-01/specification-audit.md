# Source/specification audit for Lemma D_k

## Verdict

The proposed lemma is compatible with the accepted K58 development, but a formal
statement needs three things that are easy to lose in prose:

1. explicit off-diagonal and pairwise-non-`c` hypotheses;
2. the **intersection-oriented** endpoint bound, which is present in the proof of
   `attachment_bound` but is not the exported `partner_degree_le` statement;
3. a subtraction-free formulation over `Nat`.

The accepted class bound itself has the correct orientation.  Nothing in this
audit changes a parent certificate, the frozen cover, or either ledger.

## 1. Exact source objects

| Mathematical object | Existing Lean object / source |
|---|---|
| good 4-colouring | `G : EdgeCol V 4` and `TriangleFree G` (`lean/K58/Basic.lean`) |
| colour of `uv` | `G.col u v`, symmetric by `G.symm` |
| `N_d(x)` | `nbrs G x d` (`lean/K58/CAT58.lean`) |
| `Z_v` for fixed `c` | `nbrs G v c` |
| `d_d(x)` | `deg G x d = (nbrs G x d).card` |
| degree sum | `sum_deg G x : sum_a deg G x a = Fintype.card V - 1` |
| every degree at most 16 | `deg_le_sixteen G hG x d` |
| passive two-colour bound | `card_le_five_of_two_colours` in `lean/K58/Attachment.lean` |

`mem_nbrs` says exactly

```
j ∈ nbrs G i a ↔ j ≠ i ∧ G.col i j = a.
```

Thus a neighbourhood never contains its centre.  This is needed when the
endpoint `p` is excluded and also shows that `p ∉ Z_p`.

`EdgeCol.col` also has a value on the diagonal, but it is a **dummy value**.
Consequently an edge colour inequality `G.col x y ≠ c` does not by itself imply
`x ≠ y`.  The existing `theoremC` correctly supplies all six distinctness
hypotheses separately, and the new statements must do the same.

No ticket, root, profile, CAT58 attachment, or row-encoding hypothesis belongs
in Lemma D_k.  The required class and degree bounds hold for an arbitrary finite
vertex type; `theoremC` is the result specialized to 58 vertices, not a prerequisite
for D_k.

## 2. Endpoint bound: exact orientation and what still needs exporting

The accepted mathematical source is
`results/k58-near-copy-theorem-2026-11-30/theorem-c-proof.md`, section 2.
For distinct `q,p`, with `d = col(q,p) ≠ c`, it partitions
`N_d(q) \ {p}` by `col(p,r)`.  The `c`-part is

```
C = N_d(q) ∩ Z_p = nbrs G q d ∩ nbrs G p c.
```

It excludes `p` automatically because `p ∉ Z_p`.  The two passive parts use
colours other than `c,d`; each avoids `d` (a triangle at `q`) and its own colour
(a triangle at `p`), so `card_le_five_of_two_colours` bounds it by 5.  The
endpoint contributes exactly 1.  This proves the two forms

```
deg_q(d) ≤ 11 + |Z_p ∩ N_d(q)|,
deg_q(d) ≤ 11 + |Z_p \ Z_q|.
```

For the D_k union argument, the needed inclusion is immediate from definitions:
if `r ∈ Z_{p_i} ∩ N_{d_i}(x)`, then `r ∈ Z_{p_i}` and
`col(x,r)=d_i ≠ c`, hence `r ∉ Z_x`.  Therefore

```
Z_{p_i} ∩ N_{d_i}(x) ⊆ (⋃_j Z_{p_j}) \ Z_x.
```

Distinct `d_i` make these intersection sets pairwise disjoint, even if the
`Z_{p_i}` overlap.  This refinement is essential: the coarse differences
`Z_{p_i} \ Z_x` can overlap, so summing the weaker difference bounds and then
replacing that sum by `|(⋃ Z_{p_i}) \ Z_x|` is invalid.  The valid union
argument sums the disjoint `Z_{p_i} ∩ N_{d_i}(x)` parts, not the coarse
set differences.

### Existing exports

`lean/K58/TheoremC.lean` currently exports only

```
partner_degree_le G hG hqp c hc :
  deg G q (G.col q p) ≤ 11 + (nbrs G p c \ nbrs G q c).card.
```

This is `11 + |Z_p \ Z_q|`, with the difference in the correct order.  It is
not the intersection-oriented statement.  The latter is visible in the internal
proof of `attachment_bound` as `D = nbrs G q γ ∩ nbrs G v c` and its card-cover
argument, but it is not presently a separately exported theorem.  A clean Lean
specification for the missing supporting lemma is

```
lemma partner_degree_le_inter (G : EdgeCol V 4) (hG : TriangleFree G)
    {q p : V} (hqp : q ≠ p) (c : Fin 4) (hc : G.col q p ≠ c) :
    deg G q (G.col q p) ≤
      11 + (nbrs G q (G.col q p) ∩ nbrs G p c).card := ...
```

It should not be claimed that this stronger statement follows merely by
rewriting the exported `attachment_bound`; its proof is the partition argument.

## 3. A safe formal statement of D_k

For `k ∈ {1,2,3}`, take partners `p_i` and define `d_i = G.col x (p_i)`.
Required hypotheses are:

* `x ≠ p_i` for every `i` (the diagonal is dummy);
* `d_i ≠ c` for every `i`;
* `d_i ≠ d_j` for distinct `i,j`.

The colour condition already implies `p_i ≠ p_j` for distinct `i,j`, so separate
partner-distinctness hypotheses are redundant.  No non-`c` condition on an edge
`p_i p_j` is needed for D_k itself.

Let

```
U = Z_x ∪ (⋃_i Z_{p_i}).
```

The intended real/integer inequality is `|U| ≥ n - 49 + 5k`.
A subtraction-free Nat equivalent is

```
n + 5*k ≤ 49 + U.card.                                      (D_k-safe)
```

Similarly, use `n ≤ 39 + U.card` for the triple corollary, and
`19 ≤ A.card + B.card` for the fixed-16/17 outside estimate.

**Do not use** `n - 49 + 5*k ≤ U.card` over Nat.  It parses as
`(n-49) + 5*k`, truncates the first subtraction, and is stronger than the
intended statement for small `n`.  At `n=41,k=3`, the intended bound is 7,
but the naive Nat expression demands 15.  `check_nat_spec.py` verifies the
safe/integer forms on 10,443 arithmetic cases and finds 1,310 cases where the
naive form differs.

The supplied derivation uses only the ordinary degree-sum identity, the degree
cap on the `3-k` unselected classes, the intersection endpoint bound on the
`k` selected classes, and disjointness of the selected neighbourhood classes.
This audit does not replace the separate full proof direction.

## 4. Corollary hypothesis checklist

### Triple form

For `x,y,z`, require all three pairwise distinctness hypotheses and all three
pairwise non-`c` edge hypotheses.  Under exactly these conditions some vertex
sees the other two in distinct non-`c` colours, so D_2 applies.  “Every distinct
`z`” is not a sufficient formal hypothesis unless the required non-`c` edges are
also supplied by the sender geometry.

At `n=58`, the safe conclusion is

```
19 ≤ (Z_x ∪ Z_y ∪ Z_z).card.
```

### (a) Two full containments

Suppose `M=Z_x` has size `m ∈ {15,16}`, both `Z_{p_i}` contain `M`, and all
three vertices satisfy the triple hypotheses.  Since every `Z` has size at
most 16,

```
|Z_{p_i} \ M| ≤ 16-m,
|M ∪ Z_{p_1} ∪ Z_{p_2}| ≤ m + 2(16-m) = 32-m.
```

The upper bound is at most 18 in either case, is 16 for `m=16`, and is 17 for
`m=15`; D_2 gives the contradictory lower bound 19.

Containment itself forces `col(x,p_i) ≠ c`: otherwise `p_i ∈ M ⊆ Z_{p_i}`,
contradicting `p_i ∉ Z_{p_i}`.  It does **not** force `col(p_1,p_2) ≠ c`.
That missing edge condition must come from the sender geometry.  Alternatively,
if `x` sees the partners in distinct non-`c` colours, D_2 applies directly and
no partner-partner condition is needed.

### (b) The `B_x ∪ B_y` criterion

Fix `Z_17` of size 16 and set `B_v = Z_v \ Z_17`.  If `17,x,y` satisfy the
triple hypotheses, then

```
19 ≤ |Z_17 ∪ Z_x ∪ Z_y| ≤ 16 + |B_x ∪ B_y|.
```

Hence `|B_x ∪ B_y| ≤ 2` is impossible.  This uses D_2/triple only, not Theorem C.
It covers an exact copy (`B=∅`) plus a 16-point neighbourhood with overlap at
least 14 (`|B|≤2`), and two such partners adding the same two outside points.
Overlap at least 15 gives the stronger individual estimate `|B|≤1`.

### (c) Three colours at 17

If 17 sees its three partners in three distinct non-`c` colours, D_3 needs no
partner-partner edge assumptions and gives union at least 24.  If each partner
has size at most 16 and overlap with `Z_17` at least 14, each has at most two
points outside `Z_17`, so the union is at most `16+3·2=22`.

### (d) Fixed 16/17 and the exact-copy wording

For each `z` such that `16,17,z` satisfy the triple hypotheses, set
`A=Z_16 ∪ Z_17`.  The subtraction-free consequence is

```
19 ≤ A.card + (Z_z \ A).card.                              (d-safe)
```

It is not licensed for an arbitrary vertex merely distinct from 16 and 17.
If `A.card ≤ 16`, then (d-safe) gives at least 3 points outside `A`, and hence
at least 3 outside `Z_17` because `Z_17 ⊆ A`.  This simple base-union argument
should be stated instead of assigning an unexplained role to vertex 18.

If “18 is an exact copy” means `Z_18=Z_17`, that equality alone does not bound
`Z_16 ∪ Z_17` unless a relation of `Z_16` to `Z_17` is also known.  A valid
alternative is to **rebase the pair to 17,18**: if `17,18,z` satisfy the triple
hypotheses, then their base union is just `Z_17`, of size at most 16, so (d-safe)
directly gives at least 3 points of `Z_z` outside `Z_17`.  If 16 and 17 already
have identical neighbourhoods, the original pair suffices and 18 is redundant.

Applying the claimed `≥3 outside Z_17` to `z=18` itself would read `0≥3`;
under the triple hypotheses it is a contradiction, not a positive property of
the exact copy.  Any quantification over “other `z`” must say precisely which
vertices are excluded and how their non-`c` edges are obtained.

## 5. Parent and ledger scope

The two-refutation route needs only `F_18` and `F_19`: with fixed 17 and the
pairwise-non-`c` sender geometry, those are exactly the three vertices used by
(b).  `F_20` is unnecessary for that implication.  This is not a claim that D
created any certificate or closed a bare parent.

The accepted source records independently checked direct bare-parent proofs:

* `results/k58-case1166-row-closure-2026-12-01/README.md` for 1166;
* `results/k58-bare-parent-pilot-2026-12-01/README.md` for 1825 and 1828.

Those stand independently of D.  The frozen cover remains
**101,594 CERTIFIED / 11,585 OPEN**, and the second-sender state remains
**65,790 / 28,738 / 8,061**.  No artifact in this directory changes them.

## 6. K40/K41 and preserved finite facts

The correct intended lower bounds are:

| `n` | D_1 | D_2 | D_3 | triple |
|---:|---:|---:|---:|---:|
| 40 | -4 | 1 | 6 | 1 |
| 41 | -3 | 2 | 7 | 2 |
| 58 | 14 | 19 | 24 | 19 |

Thus small exact-copy models do not contradict the lemma; the decisive 19/24
bounds are specific to 58.  The naive Nat-subtraction encoding is not a valid
way to test the statement on these small models.

The accepted `K_41` model was checked by `check_nat_spec.py`: all 195,396 ordered
D_3 configurations satisfy the intended bound, with minimum union 16.  This is a
finite positive check, not a proof of D_3.  The same script independently checks
`alpha(C_5)=2`.

`five-copies-verify.log` records a fresh run of the repository verifier over ten
models through `K_41`: complete edge sets, no monochromatic triangle, and the
claimed exact copies.  It also recomputes the `K_5` census.  Its `K_16` line checks
the retained exhaustive record of **72 colourings in exactly 2 classes**; this run
did not re-enumerate that catalogue, and no uniqueness claim is made.  The accepted
Clebsch/two-class facts are unchanged.

## 7. Commands and retained logs

Run from `.ultramath/smx4d45qr/m6/`:

```sh
ROOT=$(git rev-parse --show-toplevel)
export LEAN_PATH="$ROOT/lean:$LEAN_PATH"
lean SpecCheck.lean 2>&1 | tee spec-check.log
python3 check_nat_spec.py 2>&1 | tee nat-spec-check.log
python3 "$ROOT/results/k58-five-copies-2026-11-30/verify_models.py" \
  2>&1 | tee five-copies-verify.log
```

`SpecCheck.lean` only imports the accepted development and prints declaration
signatures/axioms.  It is not a new D_k formalization.  The command exited 0;
`card_le_five_of_two_colours`, `attachment_bound`, `partner_degree_le`, and
`theoremC` each report exactly `[propext, Classical.choice, Quot.sound]`.
Both Python checks exited 0.  The initial expected-encoding-counterexample search
was negative and was replaced by the exhaustive check described above; no failed
or unsupported assertion is retained in the final script.

## 8. Supplement: statement/build audit of the completed full module

After the source audit above, direction d2 supplied
`.ultramath/smx4d45qr/m8/LemmaD.lean`.  Its current statements were compared
against this specification: it uses the refined disjoint c-parts, has both the
nontruncating general form and the exact integer form, requires off-diagonal
hypotheses, and includes all six distinct/non-`c` hypotheses in the pairwise
triple corollaries.  Its corollaries use the same 18/22-point union arguments;
no Theorem-C import is present.

For an independent check of that **exact current version**, it was copied
byte-for-byte into this directory as `LemmaDCurrent.lean` (SHA-256
`c65095ff51eb51cedcfc2a263fcca44b03464624cbc0aed68897567ddde339ea`) and
compiled with:

```sh
ROOT=$(git rev-parse --show-toplevel)
export LEAN_PATH="$ROOT/lean:$LEAN_PATH"
lean -o LemmaDCurrent.olean LemmaDCurrent.lean
```

The command exited 0.  `LemmaDCurrent-build.log` records the matching hashes and
compilation: all 18 declarations printed by the file depend only on
`[propext, Classical.choice, Quot.sound]`.  A separate source scan found no
`sorry`, `native_decide`, or `axiom` declaration.  The generated `.olean` was
removed after the check.  Lean refused a first attempt to compile the sibling
path directly because its input was outside the selected root; the successful
check therefore used the recorded byte-identical copy, not an edited variant.
This is verification of the supplied formalization, not another derivation or a
new ledger artifact.
