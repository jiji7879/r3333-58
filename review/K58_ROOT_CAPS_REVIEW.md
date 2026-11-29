# Independent review: K58 root caps, encoder counts and search evidence

## Conclusion

The root-cap argument is **sound** for the exact row-family models. It is not an
unverified heuristic. The interesting questions are the encoder/proof transport
and the meaning of the reported benchmarks, not whether $R(3,3)=6$ can imply the
cap.

I also reconstructed the report's **681 constraints, 58,243 clauses and
27,590 fresh auxiliary variables** using the actual installed PySAT sequential
counter. This is stronger than a generic estimate against a guessed counter
formula: it is the same encoding family that generated those totals on this
row's frozen input.

The **producer source `nested-cc/root_caps.py` and the hour-scale logs are not in
the supplied archive or elsewhere in this workspace**. Therefore the reported
one-path search times and hour-scale frontiers are not independently reproduced
by this review. Both reported full-row runs remain OPEN; neither is a case
closure or a Ramsey-bound result.

## Exact input

Row prefix: `00457a253b04`, full row ID:

```text
00457a253b0423e4c17847f52dfed02f314b6182d7476b641e2ad9b3253d952d
```

For the ordinary first-tier recipe used here:

```text
sha256 9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
bytes  3,255,841
header p cnf 17847 169339
```

The formula includes all 1,653 positive four-literal edge groups, all 9,918
pairwise at-most-one clauses, and all 123,424 monochromatic-triangle exclusions
over the four colours. It consequently describes total edge colourings with no
monochromatic triangle, not just an arbitrary mixture of edge literals. The
other polarities and auxiliary clauses do not weaken that structural property.

Root classes (with $r=0$) are:

```text
R_0 = {1,...,15}
R_1 = {16,...,29}
R_2 = {30,...,43}
R_3 = {44,...,57}
```

Their sizes are `(15,14,14,14)`. There are **313 unit pins**. The cap and pivot
checks below were redone against this exact input, not a like-named replacement.

## Why the root cap holds

Write $N_i(r)=\{x\ne r:\operatorname{col}(r,x)=i\}$. For a vertex $p\ne r$ and
any $d\ne i$, let

$$S=\{x\in R_i:\operatorname{col}(p,x)=d\}.$$

Under this row's interpretation, $R_i=N_i(r)$ and $S=N_i(r)\cap N_d(p)$. The
neighbourhood definitions exclude $x=p$, so there is no accidental $(p,p)$
self-edge in the actual set or counter construction.

If $x,y\in S$ are distinct:

1. $\operatorname{col}(x,y)\ne d$, otherwise $p,x,y$ is a $d$-triangle;
2. $\operatorname{col}(x,y)\ne i$, otherwise $r,x,y$ is an $i$-triangle.

Only the other two colours remain on edges inside $S$. Every triangle inside $S$
retains this constrained colouring. If $S$ has at least six vertices, pick six of
them: the induced two-coloured $K_6$ contradicts $R(3,3)=6$. Hence $|S|\le5$.
This is exactly the already-proved [`K58.mixture`](lean/K58/Mixture.lean)
intersection-of-neighbourhoods theorem, specialized to $(r,p,i,d)$.

Focused Lean checks produced the following theorem checks, with only the normal
foundational axioms, not `sorryAx`:

```text
K58.two_colour_six
K58.three_colour_seventeen
K58.deg_le_sixteen
K58.mixture
K58.SequentialCounter.satisfiable_extension
K58.SequentialCounter.satisfiable_atLeast
K58.SequentialCounter.counter_atoms_le
```

The last theorem also establishes that counter-cell allocation stays within its
fresh-variable bound. No `native_decide` was used in these checks.

### Necessary exclusions

* **$i=d$ cannot be used for this cap.** Then three colours remain, not two.
  There is an explicit triangle-free four-colouring of $K_8$ whose relevant set
  has size six. R(3,3,3)=17 only gives the degree cap 16, not the stronger
  mixture bound 5.
* A **blanket degree cap below 16** is wrong for this row. The units force degree
  16 at vertex 16 in colour 1: the root edge plus five marked neighbours in each
  of the other three classes, attaining a $(5,5,5)$ shape. A uniform
  $d_c(p)\le15$ claim would contradict the input's own units, not merely be an
  unhelpful heuristic.
* Unqualified “not all three supports have size five” is equally not implied by
  the mixture argument. Additional shape-refutation hypotheses must come from
  the shape analysis, not from this theorem alone.

The sharper version used here is sound: the $R(3,3)=6$ bound holds for every
model of the root. Consequently it also holds under further cube assumptions, a
stronger recipe or a different search heuristic. What changes is which models
can satisfy those stronger conditions, not the underlying cap theorem.

## Reconstructing the three encoder numbers

There are $57\times(4\times3)=684$ candidate $(p,d,i)$ triples with
$p\ne r$ and $d\ne i$. Their literal cap-set size distribution is
$|S|=13:126,\ 14:432,\ 15:126$.

Exactly **three** are fully pinned even before considering implied colour
choices:

```text
(p,d,i) = (16,1,0), (16,1,2), (16,1,3)
```

Each has five positive and 9–10 negative pinned literals in its candidate set.
The five selected neighbours are fully fixed, not an empty set. The residual free
literal set for a counter is empty, so no counter is needed. The other 48 fully decided
triples are *not* all outward-looking candidates that should be omitted merely
for being semantic consequences; the reported 681 is specifically
$684-3$, not the number of merely nontrivial cap sets.

The remaining 681 caps use:

* the free colour-d literals, excluding explicit pinned true/false unary literals;
* residual bound `5 - (# explicit true cap literals)`;
* `CardEnc.atmost(..., encoding=EncType.seqcounter)`.

I ran the actual installed PySAT 1.9.dev22 reconstruction. Its exact result is:

```text
constraints: 681
clauses:     58,243
auxiliaries: 27,590
```

For example, $(n,k)=(14,5)$ yields 45 fresh counter cells and 94 clauses;
$(15,5)$ yields 50 and 105. These are implementation facts, not a guess based
only on $(n-k)k$. A different ladder-style counter estimate gives 58,245, which
is why the informal two-clause discrepancy is **not** an established defect: it
is about a different encoding convention. Likewise a handwritten `(n-1)k`
formula is not a claim about the actual PySAT `seqcounter` implementation.

This is a valid reconstruction from the row metadata, **not yet a byte-level
review of the missing producer's emitted formula**. Variable allocation must
also be checked against whatever source produced the primary benchmark. The
construction should allocate above the *current* header top at each layer, not
just above physical 6612. If all 27,590 auxiliaries are fresh, the totals would
be 45,437 variables at the ordinary parent top or 45,527 at the current
colour-augmented top (17848–17937 in the confirmed pivot export). These are
conditional arithmetic expectations, not claims that the missing encoder uses
the correct allocation.

## Proof transport

Auxiliary encoding alone does not make an UNSAT proof about the original parent.
The useful logical statement is:

> If every original model extends to satisfy the auxiliary control layer, then
> original-plus-layer is satisfiable exactly when the original is satisfiable.

Here the cap theorem constrains the original colour variables. The Lean
`satisfiable_extension` result supplies an assignment to the sequential counter
cells whenever the input cardinality is below the bound. Thus a refutation of a
correctly capped parent lifts back to the parent. Independently, the fragment
controls on the actual row give UNSAT when six suitable neighbours are forced
into $S$, while informative five-neighbour cases remain SAT.

A closed cube with cube $C$ proves only `row ∧ C` is UNSAT. Six refinements on one
path are one correlated family, not an exhaustive root cover or an independent
ablation. Any eventual full result needs complete subtree/root coverage,
replayed leaf proofs and a replayed composed parent proof; the cap-conservation
argument is needed in addition to preserve the original-row conclusion. None of
those is demonstrated by depth, pending-count arithmetic or bounded local proofs
alone.

## Pivot at 2305: verified meanings

With lexicographic edge numbering over pairs of 58 vertices,
`4*index(pair) + 1 + colour` gives literal:

```text
2305 = colour 0 on edge (11,16)
```

In the exact parent, the positive four-literal ALO clause and **all six** pairwise
AMO clauses for `[2305,2306,2307,2308]` are present. Checks must normalize both
clauses and targets with `sorted` when testing membership; the original CNF
keeps literal order. The group has three feasible colour branches under
propagation because the separate unit `[-2306]` eliminates colour 1. If a driver
generates four children, that eliminated child is a trivial refutation, not missing
work—and it is still no substitute for the other branches.

The colour-pivot cache binding is:

```text
row -> case 12, sender 16, arm offset 1, pivot_literal 2305
```

It has three pivot-colour branches and 21 colour clauses (three threshold and
eighteen single-colour forced clauses). I directly replayed the emitted miter
query and compressed proof with bundled `drat-trim -I -f -W -U`; it returned **`s
VERIFIED`**. An independent local-word enumeration gave 2,915 feasible words and
no witness falsifying the 21 clauses. The proof certificate is a derivation on
original-plus-counter-definitions, not a monolithic proof of the unextended
original parent by itself.

`--root-group` is a **real option of the attached `./k58.sh nested` palette
entrypoint** (`nested-cc/k52cc.py` in that build). It groups first literals of
actual exact-one edge groups. The attached engine and my separate binary
`./k58-nested` controller have different flags and traversal rules. Selecting
this priority does not force 2305 true, and does not activate every guard at
once. It is a split heuristic, not a fresh row assumption or an optimality proof.
Expected new aux intervals must be handled separately by any added layer.

## What can be said about the reported measurements

Recalled user-reported totals:

| variant | cumulative s | conflicts |
|---|---:|---:|
| plain | 98.6 | 2,189k |
| + root caps | 56.4 | 1,030k |
| colour + pentagon | 104.7 | 2,318k |
| colour + pentagon + caps | 58.4 | 1,075k |

If the reported variant budgets are correct and the same cubes/settings were
used, these indicate roughly **43–44% less time** and **52–54% fewer conflicts**
on this one correlated path. The conflicts fall more than the time, consistent
with each conflict costing more on a larger redundant encoding. That numerical
consistency does not verify that those budgets were measured, especially when no
matching source/hash, per-cube table or experiment record was supplied.

A fixed 10s/300k-per-leaf example in the earlier document is not proof that a
larger reported average attempts time is contradictory: run caps can differ, some
cubes can exceed fallback budgets, or summaries can aggregate extra solves. What
is missing is the actual configuration, not a possible rationalisation.

Likewise a cumulative one-hour attempt budget is not automatically an hour of
wall time with parallel jobs. Depth is an ordered-cube length, while a queue of
pending nodes tends to grow as further splits happen. Depth 70 and 1,252 pending
nodes are neither 70 completion units nor a smaller workload than 1,115 nodes.
Only an inspected completed checked subtree or the whole root establishes
semantic closure. Half of a depth-2 layer unvisited is precisely half of that
level, not half the time or half the problem left to solve.

**No Ramsey bound has moved here.** This evidence establishes a sound cap and
matching encoding architecture, not K58 or a general search speedup.

## What to obtain for a stronger benchmark review

1. `root_caps.py` (or its complete diff), its source hash, and output CNFs with
   parent-source and final-query hashes. Confirm fresh allocation layer by layer.
2. Each sampled cube in exact order, with the actual leaf cap, solver/flags,
   conflict count, status and replayed query hash.
3. Wall-clock time separately from solver/attempt sums, CPU time, proof-check
   time, worker count and serialisation overhead. Use the same worker count for
   comparisons and record it.
4. Several independent paths with both baseline and capped forms, including
   their full receipt trees. Compare selected completed checked subtrees, not
   queue counts as a progress metric.
5. For every accepted or future closed result, a complete replayed parent proof
   and the documented discharge from the capped formula back to the source row.

The accepted swarm directions are cap logic/cardinality, proof lifting/encoder
semantics, and pivot scope. Their reports are under
`.ultramath/smx1b713n/{m1,m2,m4}/`. The timing memo (m3) was also checked for
errors during review and is retained as audit history, not as proof of benchmark
superiority; this summary excludes its rejected ambiguities and false empty-set
wording. Coordinator scripts and proof files are under
`.scratch/k58-root-caps-review/`. All reported OPEN and pending states remain
exactly that—**OPEN**.
