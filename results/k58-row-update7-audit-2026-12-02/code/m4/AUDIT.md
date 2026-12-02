# m4 — Lemma D / Theorem C formal and semantic audit

## Outcome

The current Lean mathematics supports UPDATE 7's **two independently refuted $F_x$ branches** argument, with the exact overlap and non-$c$ hypotheses stated below. It does not, by itself, make one $F_{18}$ refutation sufficient. The latter still needs the separately audited branch symmetry.

No parent, frozen-cover, near-case, or far-case is closed by this audit. I ran no long solver and replayed no DRAT proof. This is independently checked delimiting evidence about what the scripts' closure claims mean.

Two cautions matter:

1. The unconditional near-copy theorem is `no_two_near_copy` or `no_two_overlap_fifteen_pairwise`. The similarly named `no_two_overlap_fifteen` additionally assumes two distinct partner colours. UPDATE 7 uses the unconditional triple corollary, so its two-branch argument needs no rainbow premise.
2. The 36 non-rainbow five-sender colourings really occur. Reducing them to the 18 concrete representatives in `test_d3.py` uses the 19↔20 swap. The claimed 19-formula D3 split is not symmetry-free merely because its separate outside-$W$ clause is symmetric.

`LEMMA_D.md` and `UPDATE_7.md` are stale when they say that Lemma D is not in Lean.

## 1. Live kernel/build status

I copied the current sources into this member directory, used the copied target modules first on `LEAN_PATH`, and symlinked only non-target dependency `.olean` files into the same isolated build tree. No root source or root `.olean` was modified.

Under Lean 4.33.1, all of these compiled successfully from the copied live source:

- `LemmaD.lean`, `TheoremC.lean`, `Templates.lean`, `Classification.lean`;
- `LemmaDSingleSender.lean`, `OverlapAggregate.lean`, `RefinedRainbow.lean`, `GlobalDegreeSum.lean`;
- the root's final `Check.lean`, using the fresh target modules.

The first integration pass exposed that root `Templates.olean` was stale relative to its live 2 December source. I rebuilt `Templates` from source, then rebuilt `Classification`, `LiveAxioms`, and `Check` against it; the final logs are `logs/*.live-templates.build.log`. The other build logs are retained as the initial pass. A timestamp scan of all 113 modules in `order.txt` found no other source newer than its root object at that time.

Logs: `logs/*.build.log`. Exact copied-source hashes: `logs/source-sha256.txt`; root/attachment/audit hashes: `logs/relevant-sha256.txt`. In particular:

- `LemmaD.lean`: `353c885acb946e70b10daef69de7ffb04175e6d19b57986a29b3da25656093c3`
- `TheoremC.lean`: `4fcfb5ad853e213e5342c08ad83e46013012fbd6d95bca21706bc0bd247c3e14`
- `Templates.lean`: `fa83d6304410bf23dd75df4d35aeb5052a2a4c43228fb55559509c8ff6c03e77`
- `Check.lean`: `11d61ab18b3a231c37b6aa95493a446fdafeba3cd05e604b9541f2772e459cfb`

`Check.live-templates.build.log` contains 520 axiom reports and no `sorryAx`. Focused `#print axioms` checks in `logs/LiveAxioms.live-templates.build.log`, including `lemmaD_int`, `lemmaD_sub`, `lemmaD_three_58`, `triple_union_bound_58`, `no_two_near_copy`, both pairwise/fifteen corollaries, `theoremC`, and `classified_15`/`classified_16`, give only

```text
[propext, Classical.choice, Quot.sound]
```

(or the corresponding standard subset elsewhere in `Check`). Thus these theorems are kernel-checked relative to the imported catalogue and mathematical definitions, with no project-specific axiom. This does not certify any CNF, branch cover, solver ledger, or DRAT file.

Representative build command, run from this member directory:

```bash
ROOT=$(realpath ../../..)
cd build
export LEAN_PATH="$PWD:$ROOT/lean:$ROOT/lean/replay/.catalogue/lib:$LEAN_PATH"
lean -j1 -o K58/Templates.olean K58/Templates.lean
lean -j1 -o K58/LemmaD.olean K58/LemmaD.lean
lean -j1 -o K58/TheoremC.olean K58/TheoremC.lean
lean -j1 -o K58/Check.olean K58/Check.lean
```

The other target modules were built in dependency order before `Check`. This is a live final-check build, not a claim that every replay artefact or generated catalogue was rebuilt from scratch.

## 2. Statement fidelity

### Lemma D and natural subtraction

The attachment's bound is faithfully represented by `K58.lemmaD` in non-truncated Nat-addition form:

```text
n + 5*k <= 49 + |Z_x ∪ ⋃_{d∈D} Z_{p(d)}|.
```

Here every active colour $d$ is non-$c$, $x\ne p(d)$, and $\chi(x,p(d))=d$. Indexing by distinct colours gives distinct-coloured partners; no separate sender-label restriction exists.

- `lemmaD_int` gives the exact integer expression $n-49+5k$ without a lower-bound hypothesis on $n$.
- `lemmaD_sub` gives Nat `n - 49 + 5*k` and correctly requires `49 <= n`.
- `lemmaD_58` gives `9 + 5*k`, hence 14, 19, 24 for $k=1,2,3$.
- `lemmaD_two_sub`/`triple_union_bound` use the weaker truncated `n - 39` form safely; no unsubstantiated Nat subtraction equality is used.
- `lemmaD_three_58` requires three active colours, i.e. a rainbow partner family. `triple_union_bound_58` instead handles any three distinct, pairwise non-$c$-joined vertices, with no degree hypothesis.

The proof uses the universal degree cap 16; it is derived from triangle-freeness, not an undeclared $m_i=15/16$ assumption.

### Theorem C orientation and distinctness

`K58.theoremC` has all six vertex-distinctness and all six pairwise non-$c$ edge hypotheses for $x_0,x_1,x_2,x_3$. Each $m_i$ is 15 or 16, and each outer intersection with $Z_{x_0}$ has cardinality at least 15.

Its oriented class bound is

$$\deg_q(\chi(q,p))\le 11+|Z_p\setminus Z_q|.$$

The Lean proof uses the correct direction in both steps: at $x_0$ it bounds $|Z_{x_i}\setminus Z_{x_0}|\le1$; at $x_1$ it uses $|Z_{x_0}\setminus Z_{x_1}|\le1$ and $|Z_{x_2}\setminus Z_{x_1}|,|Z_{x_3}\setminus Z_{x_1}|\le2$, with the corresponding reversed bounds at $x_2$. The final colour equalities give the monochromatic triangle. I found no sign reversal or omitted non-degeneracy premise.

In the near-copy application, the separate 15/16 degree hypotheses are not an extra weakness: overlap at least 15 plus the universal cap 16 already forces each neighbourhood size to be 15 or 16.

### Which vertices are allowed

`no_two_near_copy` requires only:

- three distinct vertices $x,y,z$;
- all three joining edges non-$c$;
- $|(Z_y\setminus Z_x)\cup(Z_z\setminus Z_x)|\le2$.

`no_two_overlap_fifteen_pairwise` derives the last condition from outer overlaps at least 15 and the degree cap. Neither statement restricts $y,z$ to vertices 16–20. Any third distinct class vertex with the required non-$c$ edges, including an arbitrary other class-1 vertex, is allowed. Equal colours at the chosen centre are handled by the triple corollary.

The outside condition is a **union cardinality**, not a sum of individual outside counts. Requiring this union to have size at least three excludes a near copy; summing potentially coincident outside pieces would need separate justification.

## 3. Exact parent-1500 transfer and the two-$F_x$ claim

The frozen row has the required SHA256 `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`. Parent 1500 is shape 555 with

```text
A = (1,3,6,7,12)
C = (32,34,35,36,37)
D = (44,45,47,48,49)
```

so the stored non-root part of $Z_{17}$ has 15 points. The root colour-1 edge is a positive unit.

### Guard convention

`generator/dense.py` starts `needed = 14` and enumerates candidates only via `for y, b in enumerate(colors, 1)`: the root is excluded. The candidate set is the 43 non-root vertices outside the vertex's own class. Prose saying merely "outside class 1" is imprecise unless this non-root convention is understood.

I also checked the actual frozen-CNF guarded block, not just the generator. `guard_semantics.py` retains only clauses explicitly guarded by `-11598`, uses independently generated **totalizer** cardinality encodings, and obtains:

| small control | result |
|---|---|
| guard true alone | SAT; returned model has 14 candidates true |
| guard true + independent at-most-13 over the 43 candidates | UNSAT |
| no guard unit + independent at-most-13 | SAT |
| guard true + independent exact-14 constraints | SAT; returned model has exactly 14 true |

See `guard_semantics.json`. The root literal (66 for vertex 17) is not among these 43 candidates. This supports the required interpretation directly from the retained CNF. It is a tiny semantic control, not a DRAT certificate for the row.

### Class-1 non-$c$ edges

Most internal class-1 non-$c$ literals are not explicit units in `row.cnf`. They nevertheless follow from the root's positive colour-1 pins and triangle-freeness. `semantic_checks.py` verified, for all 91 pairs in 16..29, both positive root units and the exact triangle clause

```text
-chi(0,a,1)  -chi(0,b,1)  -chi(a,b,1).
```

Thus the pairwise non-$c$ premises used below are present in the CNF semantics; the absence of standalone negative units is not a gap.

### From $F_x$ UNSAT to overlap 15

For the default threshold, `near_copy.py` and `near_split.py` add a Sinz **at-most-13** constraint over colour-1 edges from $x$ to the stored non-root part of $Z_{17}$. At parent 1500 this is 15 inputs, 365 counter clauses, fresh variables 17848..18029. The root contributes one further common colour-1 neighbour.

Consequently, if the exact parent+$F_x$ formula is unsatisfiable, every colouring satisfying the parent must have at least 14 neighbours in the stored non-root part of $Z_{17}$. Adding the common root gives

$$|Z_x\cap Z_{17}|\ge15.$$

This implication itself does not need a degree lower bound, a fixed colour for $\chi(x,17)$, or a symmetry between the other senders. The guards are nevertheless essential to the scripts' 4/5-support enumeration: at least 14 non-root neighbours plus the root and cap 16 gives full degree 15/16 and the advertised support-size cases.

For two distinct $x,y\in\{18,19,20\}$, instantiate `no_two_overlap_fifteen_pairwise` at centre 17. Distinctness is immediate and the three non-$c$ edges follow from the root/triangle clauses. Therefore two complete, independently checked $F_x$ refutations suffice for parent unsatisfiability, **without** an extra rainbow or twin-symmetry premise. This is the precise sense in which the two-function conclusion is unconditional. A one-function conclusion is not covered.

`Theorem C` is also faithfully applicable after three such refutations. Its 15/16 hypotheses are supplied by the guards/caps (and, as noted, already follow from overlap 15 plus the cap).

### Counter tests

`semantic_checks.py` exercised the exact attachment `at_most` implementation with an independent SAT solver for every primary assignment in 44 small $(n,k)$ families, $1\le n\le8$, $1\le k\le n+1$. Both expected-SAT and expected-UNSAT directions passed; see `semantic_checks.json`. The actual parent-1500 instance reproduces 365 clauses and top variable 18029. The relevant nonempty encoder has $k\ge1$; neither main branch nor the 199.62 D3 instance uses $k=0$.

## 4. Five-sender D3 use

Independent finite enumeration gives exactly:

- 17,136 triangle-free sender-edge colourings in colours 0,2,3;
- 17,100 having some sender that sees the other three active colours;
- 36 with no rainbow sender;
- 18 representatives after quotienting those 36 only by swapping 19 and 20.

The counts and the use of `lemmaD_three_58` at a rainbow sender match UPDATE 7. If any four sender neighbourhoods have union at least 24, enlarging to $W\cup Z_{19}\cup Z_{20}$ preserves that lower bound. Hence at 199.62, where $|W|=20$, at least four points outside $W$ occur in $Z_{19}\cup Z_{20}$.

The selector encoding supports this: 24 candidate vertices receive selectors 18030..18053, followed by disjoint counter auxiliaries 18054..18513. Each true selector implies a corresponding 19-or-20 neighbour. The missing reverse implication is harmless: selectors can be extended in either direction, while true selectors still witness distinct outside points. No variable collision was found.

The logical split is: a rainbow model satisfies the outside-$W$ consequence; a non-rainbow model has one of the 36 concrete patterns. Replacing those 36 patterns by 18 representatives additionally requires the 19↔20 model/branch symmetry. That dependency is separate from the soundness of the D3 inequality and must be discharged before calling the 19 formulas a complete cover. The base near/far jobs do not depend on this extra split.

## 5. Limits and provenance boundary

- I did not verify the reported 29,716 historical branch proofs or any 154-record closure. Those bytes are outside this audit.
- I did not prove the F18/F19/F20 symmetry; that is direction m5. No single-$F_{18}$ parent closure is claimed here.
- I did not replay the long near/far jobs and make no SAT/UNSAT claim for them.
- The extra triple/degree-cap experiments listed in UPDATE 7 whose encoder source is absent cannot be audited line by line. Only the mathematical forms documented above were checked.
- `Check.lean` compiling and axiom reports establish the live mathematical declarations, not the semantic adequacy of every one of the 169,339 DIMACS clauses, an orbit-cover proof, or any external proof ledger.

Reproduction/evidence files are in this member directory: `AUDIT.md`, `semantic_checks.py`, `semantic_checks.json`, `guard_semantics.py`, `guard_semantics.json`, `logs/`, and the isolated `build/` tree.
