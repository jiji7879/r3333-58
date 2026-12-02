# m2 — colour-guard and catalogue-gadget orbit audit

## Outcome

**The proposed simultaneous non-root-colour $S_3$ reduction is not sound for the exact near base.** The added fixed24 guard/gadget part does have two guard orbits and an explicit U/T-preserving valuation transfer. This would reduce the 24 branches to four **if** recolouring preserved near-base models. That premise is false for the frozen object: all 57 root edges have literal positive colour units. Every nonidentity permutation moves at least one such colour, and the recoloured assignment falsifies the unchanged target root unit. No auxiliary re-extension can change that physical edge assignment.

Consequently, the four abstract representatives below are **not emitted or claimed as a near cover**, and no reduced CNF is generated here. The accepted 24-formula split is not replaced by this work. There is no SAT/UNSAT verdict, DRAT transfer, record-199.62 closure, parent closure, $F_{18}$ cover, frozen-cover advance, or Ramsey-bound advance.

## 1. Exact objects and colour convention

Use the generator's internal `Fin 4` colour IDs

$$N=\{0,2,3\},\qquad \text{fixed colour }1.$$

The independently reconstructed inputs match:

```text
row:  17847 vars / 169339 clauses
SHA256 9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
near: 18029 vars / 169794 clauses
SHA256 648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e
```

The checker parses both headers directly. The near suffix consists of exactly 47 parent units, 365 Sinz clauses on fresh variables `17848..18029`, and 43 near-cube units. Each fixed24 formula contains this unchanged near base.

A guard is $g=(d,e,f)$, where the two positive units are

$$\operatorname{var}(18,16,d),\qquad \operatorname{var}(18,17,e),$$

and $f\in N\setminus\{d,e\}$ is the catalogue-arm colour. If $d\ne e$, $f$ is unique. If $d=e$, both alternatives are separate guards. The two U/T variants use the same guard and differ only in the 15-vertex template.

## 2. Exhaustive guard orbit calculation

`guard_gadget_audit.py` independently enumerates the 12 triples and applies all six permutations of $N$. The results are exact:

| orbit | guard indices | meaning | chosen representative |
|---|---|---|---|
| rainbow | `2,3,4,7,8,9` | $d,e,f$ all distinct | guard 2 $=(0,2,3)$ |
| equal sender colours | `0,1,5,6,10,11` | $d=e\ne f$ | guard 0 $=(0,0,2)$ |

The complete representative map is recorded in `audit_results.json`:

| source guard | $(d,e,f)$ | permutation to representative |
|---:|---|---|
| 0 | (0,0,2) | identity |
| 1 | (0,0,3) | $2\leftrightarrow3$ |
| 2 | (0,2,3) | identity |
| 3 | (0,3,2) | $2\leftrightarrow3$ |
| 4 | (2,0,3) | $0\leftrightarrow2$ |
| 5 | (2,2,0) | $0\leftrightarrow2$ |
| 6 | (2,2,3) | $0\mapsto3,2\mapsto0,3\mapsto2$ |
| 7 | (2,3,0) | $0\mapsto3,2\mapsto0,3\mapsto2$ |
| 8 | (3,0,2) | $0\mapsto2,2\mapsto3,3\mapsto0$ |
| 9 | (3,2,0) | $0\leftrightarrow3$ |
| 10 | (3,3,0) | $0\mapsto2,2\mapsto3,3\mapsto0$ |
| 11 | (3,3,2) | $0\leftrightarrow3$ |

For the equal-colour alternatives specifically, fixing $a=d=e$ and swapping the other two colours exchanges $(a,a,f)$ and $(a,a,b)$. Moving $a$ transitively through $N$ then joins all three pairs. Hence there is one size-six equal-colour orbit, not three ordered-pair orbits and not two critical-alternative orbits. Equality $d=e$ is invariant, so the rainbow and equal-colour orbits cannot merge under this group action.

The abstract guard quotient therefore has two representatives, or four formulas after retaining U and T separately. This statement concerns only the guard/gadget action; Section 5 explains why it is not a quotient of the exact near formula.

## 3. Exact gadget and representative replay

All 12 independently recomputed eligible-host lists are identical:

```text
H = 2,4,5,8,9,10,11,13,14,15,19,20,21,22,23,24,25,26,27,28,29,
    30,31,33,34,38,39,40,41,42,43,49,50,51,52,53,54,55,56,57
```

Thus the fresh variables can be written without reindexing as

$$M(i,H_j)=18030+40i+j,\qquad 0\le i<15,\quad0\le j<40,$$

with exact range `18030..18629`. These are disjoint from the near counter variables. For every guard and kind the added clauses are:

| region | clauses |
|---|---:|
| orientation units | 2 |
| local at-least-one | 15 |
| local at-most-one | 11,700 |
| host injectivity | 4,200 |
| $f$-arm membership | 600 |
| internal colour, both host orders | 163,800 |
| **total added** | **180,317** |

The checker verifies all 24 manifest records, all host lists and all counts. It also rereads accepted `near199_62_fixed00_U.cnf` and verifies:

```text
SHA256 cdbf4f28f95a3a374d513aeff46d11f94c3d40c1cea0148170f8884ab023f93f
p cnf 18629 350111
```

Its 169,794-clause near prefix agrees exactly with the independently reconstructed near base. Both orientation units and all 180,315 following gadget clauses agree in exact emitted order with the independent generator. The independently regenerated added-tail SHA-256 is

```text
791e0e7c03362fb8925fa1c6fea43327759a45bb67c7c0b3575f5b448d6b575a
```

No new full CNF was needed or written.

## 4. Explicit U/T model transfer, conditional only on base compatibility

Let $\sigma$ permute $N$ and fix colour 1. On physical edge variables define

$$\widehat\sigma(\operatorname{var}(u,v,c))=\operatorname{var}(u,v,\sigma c),$$

preserving signs. The two source orientation units map exactly to those of guard $\sigma g=(\sigma d,\sigma e,\sigma f)$.

The internal colour clause needs more than this renaming. For forbidden colour $f$, let $P_f$ be the increasing three-colour list $(0,1,2,3)\setminus\{f\}$. Define the induced local permutation

$$\tau_{\sigma,f}=P_{\sigma f}^{-1}\circ\sigma\circ P_f\in S_3.$$

For $t\in\{U,T\}$, let $A_t$ be the exact template matrix. `K58.palette_15` proves a vertex permutation $e=e_{t,\tau}$ satisfying, for all $i\ne j$,

$$A_t[e(i),e(j)]=\tau(A_t[i,j]).$$

It preserves the same $t$; U is never changed into T. The pinned source file `R4333Lean/CriticalTemplatePaletteSymmetry.lean` also supplies all 12 explicit vertex maps, which are independently transcribed and checked by the Python audit.

Suppose $\alpha$ satisfies a source guard and gadget. Its one-hot $M$ values determine an injection $h:\{0,\dots,14\}\to H$. Define the target fresh valuation exhaustively by

$$\beta[M(e(i),v)]=\alpha[M(i,v)],\qquad
  \beta[M(k,v)]=\alpha[M(e^{-1}(k),v)],$$

and recolour the physical edges by $\sigma$. All other target $M$ values are false; equivalently, the target image is $h'=h\circ e^{-1}$.

Every added clause is then satisfied:

1. **Orientation:** the two units are precisely the $\sigma$-images of the source units.
2. **At least/at most one and injectivity:** $e$ is a bijection, so $h'$ is an injection and each target local vertex inherits exactly one source map variable.
3. **All 600 arm clauses:** source membership gives colour $f$ on $(18,h(i))$. Recolouring gives colour $\sigma f$ on the same edge, which is the target arm colour.
4. **All 163,800 internal clauses, including both orders:** for target local indices $e(i),e(j)$ and images $h(i),h(j)$, the required colour is
   $$P_{\sigma f}(A_t[e(i),e(j)])
   =P_{\sigma f}(\tau(A_t[i,j]))
   =\sigma(P_f(A_t[i,j])).$$
   The last expression is exactly the recoloured source edge colour. Numeric host order only selects which of the two emitted clauses encodes this same undirected requirement; neither order is omitted.

Applying the construction with $\sigma^{-1}$ and $e^{-1}$ gives the converse. Thus the source and target **added portions** are existentially model-equivalent over the recoloured physical assignment, with explicit fresh-$M$ re-extension. This is not a raw clause-byte or DRAT-byte renaming theorem.

### Exact naïve-renaming counterexample

Take guard 0/U to guard 5/U by $0\leftrightarrow2$, with 3 and 1 fixed. The induced local permutation swaps local colours 0 and 1. Holding $M$ fixed gives **109,200** mapped gadget clauses not present in the target gadget. In the positive control it also leaves **70** target clauses false. The first structural mismatch is

```text
source:       -18030 -18071 457
naive image:  -18030 -18071 459   (not a target clause)
target needs: -18030 -18071 458   (false with naive M)
```

Using the certified nonidentity vertex permutation instead satisfies all 180,315 target gadget clauses. Deliberately changing one used internal host edge is rejected. This is why the fresh assignment in the construction is essential.

## 5. Decisive exact-near-base obstruction

The gadget theorem cannot be promoted to a near-formula quotient, because the required map $B\to B$ on models is unavailable for every nonidentity $\sigma$.

The checker verifies that each of the 57 root edges has exactly one positive root-colour unit in the frozen row. Representative units are:

| root edge | pinned colour | DIMACS unit |
|---|---:|---:|
| $(0,1)$ | 0 | `1` |
| $(0,16)$ | 1 | `62` |
| $(0,30)$ | 2 | `119` |
| $(0,44)$ | 3 | `176` |

In general the root colour is 0 on vertices `1..15`, 1 on `16..29`, 2 on `30..43`, and 3 on `44..57`.

For example, let $\sigma$ swap 0 and 2. Any model $\alpha$ of the near base has colour 0 on $(0,1)$, hence exact-one gives exactly physical literal `1` true on that edge. The recoloured assignment $\widehat\sigma\alpha$ has colour 2 there, so literal `3` is true and literal `1` is false. But the target near base still contains unit `1`. Therefore $\widehat\sigma\alpha$ is **not a target near model**. The audit records such a root-unit witness for each of the other four nonidentity permutations as well; e.g. $2\leftrightarrow3$ moves unit `119` to colour 3 at literal `120`, while the target still requires `119`.

This failure occurs before any sequential counter, support selector, cube pin or catalogue variable is considered. The 47 parent units, 365 Sinz clauses and 43 cube units use fixed colour 1 and cannot remove or repair a frozen root unit. Assigning fresh counter or $M$ variables also cannot change the physical root-edge colour.

The quantifier failure is exact. The accepted split says every near model extends to some source branch $F_{g,t}$. The proposed four-formula proof would recolour such an extension into a near model extending to $F_{\sigma g,t}$. The second occurrence of “near model” is false at a root unit. The gadget construction cannot recover the implication. Abstract existential equivalences obtained by also changing the base, or by some future unrelated argument, do not supply the required model coverage of the unchanged common near base.

This is an obstruction to the **specified simultaneous-colour permutation reduction**, not a claim that no logically different future split could ever exist, and not a claim that the near formula is satisfiable. Its SAT/UNSAT status remains untested here.

## 6. Executable and kernel checks

Run from this directory:

```bash
python3 guard_gadget_audit.py > audit_results.json

R=/workspace/nucleus/work/projects/p-764e12eeb9f34762ad544edb924f4680/repo
export LEAN_PATH="$R/lean:$R/lean/replay/.catalogue/lib:$LEAN_PATH"
lean PaletteAudit.lean > palette_lean.log 2>&1
```

Successful Python audit: about 9.9 s, 150 MiB maximum RSS, no solver invocation. It checks:

- exact row and near hashes, all 12 host lists and all 24 manifest records;
- all 1,260 ordered template-edge palette equations (six colour permutations for each U/T);
- all $3^6=729$ toy $K_4$ three-colourings against all 24 injections each: 450 positive colourings, exact agreement with direct embedding semantics;
- a negative toy template that is **not** closed under palette permutation, showing why the certified U/T property is needed;
- one complete positive source gadget valuation and its constructed target valuation for every one of the 12 guards and both kinds: 24 full 180,315-clause target replays, covering all six host permutations and all five nonidentity ones;
- the 109,200-clause naïve-map mismatch, a wrong-edge negative control, and all 57 root-pin obstruction premises.

`PaletteAudit.lean` restates the exact palette theorem used above and prints its axioms together with the underlying explicit-map theorems. The checked log contains only:

```text
[propext, Classical.choice, Quot.sound]
```

There is no `sorry`, `sorryAx`, `native_decide`, new axiom, tracked-root edit or existing-file modification. The Lean check validates the catalogue source lemma; it does not formalise the CNF near-base transfer and cannot override Section 5's direct root-unit obstruction.

## 7. Exact remaining gap and proof boundary

A sound four-formula reduction would require a new argument that every model of the **unchanged exact near base** extends to guard 2/U, guard 2/T, guard 0/U or guard 0/T. The standard $S_3$ orbit argument is disproved by the root-unit counterexample above. Any replacement must preserve the literal root pins, every guard and support/private auxiliary projection, parent prefix, Sinz extension and near cube—not just the catalogue gadget. No such argument is supplied, and construction of reduced CNFs is therefore not justified.

Even a future validated reduced cover would only be a prerequisite for possible proof-producing solves of the exact near record. It would not itself advance parent 1500, the frozen cover, or the Ramsey bound, and bounded UNKNOWN runs would remain non-evidence.
