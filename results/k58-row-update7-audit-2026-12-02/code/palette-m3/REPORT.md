# m3 — graph-level colour quotient audit

## Result

**The abstract forced-arm catalogue has two colour-guard orbits, but the proposed colour-only permutation does not give a sound reduction of the exact 24 near formulas.** The conditional four representatives would be guards 0 and 2, each with U and T (zero-based manifest formula indices **0, 1, 4, 5**). However, every nonidentity permutation of the three non-1 colours moves a frozen literal root pin. An arbitrary near model is therefore sent **out of** the exact near base by the recolouring that would be needed to canonicalise an omitted guard.

This is an obstruction to the requested symmetry reduction, not a claim that no unrelated smaller-cover argument could ever exist. No new CNF was generated, no solver was run, and no SAT/UNSAT verdict or closure is inferred. In particular, there is **no parent-1500, frozen-cover, near-proof, F18-cover, or Ramsey-bound advancement**.

Throughout, colours are the generator's zero-based colours: distinguished colour 1 is fixed and the permuted colours are `{0,2,3}`.

## 1. Forced-arm partition and its abstract orbits

The accepted `ForcedCore.lean`/`forced_core.py` derivation uses the actual triangle-free four-colouring semantics and the frozen colour-1 neighbourhoods

```text
|Z16|=|Z17|=16, |Z18|=15, |Z16 union Z17 union Z18|=20,
Z17 \ Z18 = {34,49}.
```

At centre `x=18`, put `d=col(18,16)` and `e=col(18,17)`. Root colour-1 triangles exclude colour 1 on these class-1 internal edges.

* If `d≠e`, let `f` be the remaining colour in `{0,2,3}`. The kernel-checked `pinnedArm_of_union_twenty` applies to the 20-point union and gives a critical arm in colour `f`, of size 15 or 16.
* If `d=e`, the accepted single-endpoint bound gives `deg_18(d)≤11+2=13`. The other two non-1 degrees sum to at least `42-13=29`; hence at least one is 15 or 16. There are consequently **six** common-colour/critical-colour choices `(d,d,f)`, with `f≠d`, not merely three common-colour ordered pairs.

Selecting 15 vertices of a forced arm and applying the literal-palette K15 catalogue gives U or T. This is the accepted `6+6` guards times two template kinds.

For a palette permutation `pi` fixing 1, the guard action is

```text
(d,e,f) |-> (pi d,pi e,pi f).
```

Equality of `d,e` is invariant. There are exactly two orbits of size six:

```text
common:  {(a,a,f): a,f in {0,2,3}, a≠f}       representative guard 0 = (0,0,2)
rainbow: {(d,e,f): {d,e,f}={0,2,3}}           representative guard 2 = (0,2,3)
```

Thus the two critical alternatives `(0,0,2)` and `(0,0,3)` really are in one abstract orbit, via the swap of 2 and 3 fixing 0 and 1. They must not be counted as separate orbits.

There is also no hidden template-kind problem in this **abstract** quotient. Recolouring the active arm changes its `Fin.succAbove` local palette. `K58.Palette.palette_15` states that, for each fixed template kind `t` and every local colour permutation, some permutation of the 15 template vertices realises that colour permutation. It preserves the same `t`; it does not merge U with T. After composing the catalogue embedding with this vertex permutation, membership, injectivity and both host orders remain valid. This supplies the mathematical catalogue part of a conditional quotient; m2's direction handles the full CNF gadget assignment.

## 2. Why the general graph symmetry does not apply to the exact near branch

Triangle-freeness, the number of vertices, colour-degree arithmetic and colour-1 neighbourhood cardinalities are preserved by a palette permutation fixing 1. But those are not all the constraints in the exact near base.

The frozen row fixes the root edges in **all four literal colours**:

```text
col(0,v)=0 for v=1..15;
col(0,v)=1 for v=16..29;
col(0,v)=2 for v=30..43;
col(0,v)=3 for v=44..57.
```

The row additionally has a fully literally pinned K15 catalogue inside class 0. The parent units, near counter inputs and 43 cube units use only fixed colour 1, so their invariance cannot remove these frozen-row obstructions.

Let `Near(G)` include the exact-edge colouring semantics and these root pins. For any nonidentity `pi` on `{0,2,3}` fixing 1, choose a moved colour `c` and a vertex `v` in the corresponding root class. If `Near(G)` holds and `piG` denotes colour postcomposition with no vertex movement, then

```text
(piG).col(0,v) = pi(c) ≠ c.
```

Consequently `piG` violates the unchanged positive unit requiring `col(0,v)=c`. Exact-one semantics excludes simultaneously satisfying that pin with the recoloured value. No fresh assignment to sequential-counter or support-selector variables can repair a false host-edge unit.

The standalone Lean theorem `PaletteObstruction.moved_colour_breaks_pin` checks precisely this implication. In fact the argument proves the useful quantified statement

```text
Near(G)  =>  not Near(piG)       for every nonidentity pi.
```

If `Near` has no models this is vacuous, as it must be; it does not assume or produce a SAT model. It nevertheless contradicts the proposed direct transfer on every hypothetical model. Invoking the possible UNSAT of `Near` to make an existential equivalence vacuous would assume exactly the result that a future reduced-cover solve is meant to establish.

### Concrete common-colour counterexample to the needed transfer

Suppose an omitted common-colour branch uses guard 1, `(d,e,f)=(0,0,3)`. Canonicalising it to retained guard 0, `(0,0,2)`, uses the swap of colours 2 and 3. But the near base contains

```text
119 0          -- var(0,30,2), the frozen positive root unit
-119 -120 0    -- exact-one exclusion against var(0,30,3).
```

A source model has literal 119 true and literal 120 false. Its recolouring has 120 true and 119 false, while the target near base still contains unit 119. Hence the recoloured catalogue arm, although abstractly valid, is not an arm of a model of the target formula.

For another direct example, swapping 0 and 2 changes root literal `1=var(0,1,0)` into literal `3=var(0,1,2)`; the target still contains unit 1 and clause `-1 -3`.

## 3. Exact coverage gap

The accepted 24-formula theorem is model-cover based: every near model extends to at least one guard/template formula, with fresh map variables assigned by the catalogue embedding.

For the proposed four-formula subset, an omitted guard's original assignment does not satisfy the retained guard in general. The only S3 canonicaliser for that guard is nonidentity. Its recoloured assignment satisfies the transformed orientations and conditional catalogue gadget, but fails the unchanged near base by Section 2. Therefore neither the original nor the permuted assignment supplies the required target model.

This failure occurs before fresh catalogue variables or proof-byte considerations. It is not merely a failure of literal clause-set automorphism, and it is not repaired by calling the auxiliary clauses existentially re-extendable. In particular, swapping the two possible critical colours in a common-colour case does not justify deleting one of those CNF branches.

The executable table enumerates all 12 guards. Only guards 0 and 2 canonicalise with the identity; each of the other ten needs a nonidentity permutation and has an explicit root witness. All five nonidentity permutations have such a witness. U/T doubles these to the proposed four retained formulas out of 24.

**Remaining gap:** a different theorem could still prove a smaller cover, or separately refute omitted branches, but no such result is established here. The pure colour-permutation premise needed for the proposed model-equivalent reduction is false for the complete intended object. Dropping the other 20 formulas on this basis would be unsound.

## 4. Independent checks and exact objects

Files in this directory:

* `semantic_obstruction.py`: standard-library-only guard/orbit arithmetic, all five nonidentity root witnesses, a negative identity control, and a targeted check against the exact near base. It collects only the 57 root units and the particular exact-one binary clauses used by the witnesses; it does not repeat the full physical row-region palette audit.
* `semantic_obstruction.json`: passing output. It verifies near-base SHA `648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e`, header `18029/169794`, all 57 root units and all required binary clauses.
* `PaletteObstruction.lean`: standalone Mathlib kernel for general moved-pin obstruction and the concrete 0/2 swap.
* `PaletteObstruction.log`: successful compilation with only `propext`, `Classical.choice`, and `Quot.sound`; no `sorry`, `sorryAx`, `native_decide`, or hidden project axioms.

Run from this member directory:

```bash
python3 semantic_obstruction.py > semantic_obstruction.json
lean PaletteObstruction.lean > PaletteObstruction.log 2>&1
# Arithmetic without the targeted CNF read is also available:
python3 semantic_obstruction.py --math-only > /dev/null
```

The inputs are the accepted frozen row SHA `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`, near base above, and accepted fixed24 manifest. The existing guard-0/U artifact remains SHA `cdbf4f28f95a3a374d513aeff46d11f94c3d40c1cea0148170f8884ab023f93f`, `18629` variables/`350111` clauses. No reduced formula set was emitted, so there are no new formula hashes and no possible misinterpretation of these checks as a validated four-formula cover. No long/bounded pilot was repeated, no DRAT bytes were renamed, and no repository/root files were changed.
