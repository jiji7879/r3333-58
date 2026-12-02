# m6 — constructive forced-core split

## Outcome and proof boundary

This directory contains a **kernel-checked forced-catalogue-arm theorem and two exact CNF split constructions** for parent 1500, $x=18$, open record `199.62`. It contains no SAT/UNSAT verdict, DRAT proof, near/far closure, $F_{18}$ cover, or parent-1500 closure.

The stronger exact-support construction has **24 strengthened formulas**: 12 colour guards at vertex 18, each with the U and T $K_{15}$ catalogues. Every model of the unchanged near formula satisfies at least one of them, by the argument below. They are not claimed to be disjoint. Refuting all 24 with complete independently replayed proofs would refute record `199.62`, and only that record. The rotating 36-formula construction is also retained because it follows from the more general 20-point-union theorem.

No exploratory solve was run: the authorized near and far jobs were active concurrently. All CNFs here are formula artifacts, not proof evidence.

## 1. Exact target and fixed sets

The generator independently reads the frozen row, verifies SHA-256

```
9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
```

and reconstructs parent 1500 and record `199.62`. The untouched near formula has:

```
18029 variables, 169794 clauses
SHA256 648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e
```

The fixed colour-1 neighbourhoods, including root 0, are

```
Z16 = {0,1,3,6,7,12,30,31,32,33,34,44,45,46,47,48}       (size 16)
Z17 = {0,1,3,6,7,12,32,34,35,36,37,44,45,47,48,49}    (size 16)
Z18 = {0,1,3,6,7,12,32,35,36,37,44,45,46,47,48}       (size 15).
```

Thus $U=Z_{16}\cup Z_{17}\cup Z_{18}$ has exactly 20 vertices, and $Z_{17}\setminus Z_{18}=\{34,49\}$. The generator checks all external unit signs and derives the absence of colour 1 inside class 1 from the pinned root units and frozen triangle clauses. It also checks that exactly 49 of the 154 JSON records have $Z_{18}\subseteq Z_{16}\cup Z_{17}$; the construction generated here is specifically for `199.62`.

As a separate encoding audit, `selftest` verifies the exact-one-colour clauses on all 1,653 edges and all $4\binom{58}{3}=123,424$ monochromatic-triangle exclusions in the frozen CNF. The near-base byte identity caught and rejected an initial transcription error in the last Sinz clause; the final formula matches the independent m2 artifact byte-for-byte.

## 2. Kernel-checked forced arms

File `ForcedCore.lean` imports the current `K58.Marking` and `K58.RefinedRainbow` and proves four corollaries.

### Rainbow centre, general union bound

Let $x$ see partners $p,q$ in distinct non-$c$ colours $d,e$, and let $f$ be the fourth colour. The existing theorem `lemmaD_refined_pair_slack_58` gives

$$35\le |Z_x|+\deg_x(f)+|O|,\qquad O=(Z_p\setminus Z_x)\cup(Z_q\setminus Z_x).$$

The file proves $Z_x\cup O=Z_x\cup Z_p\cup Z_q$ and disjointness of $Z_x$ and $O$. Consequently

$$\deg_x(f)\ge 35-|U|,\qquad U=Z_x\cup Z_p\cup Z_q.$$

Theorem `fifteen_of_union_twenty` concludes $\deg_x(f)\ge15$ when $|U|\le20$. The degree cap gives $\deg_x(f)\le16$, so `pinnedArm_of_union_twenty` returns

$$\exists t:\mathrm{Bool},\quad \mathrm{PinnedArm}\ G\ x\ f\ (\deg_x f)\ t.$$

This is a literal-host-colour catalogue arm: no colour permutation remains. It does not require the partner-partner edge colour.

The three sender edges are pairwise non-colour-1 and cannot form a monochromatic triangle. Therefore some centre is rainbow, giving the rotating construction. At `199.62`, $|U|=20$.

### Equal colours at 18

For the exact record, if the two sender edges at 18 have common colour $d$, the endpoint bound and $|Z_{17}\setminus Z_{18}|=2$ yield

$$\deg_{18}(d)\le11+2=13.$$

Since $|Z_{18}|=15$, the other two non-1 degree sizes sum to at least $42-13=29$. Hence at least one is at least 15. Theorems `critical_disjunction_of_equal_colours` and `pinnedArm_disjunction_of_equal_colours` verify this numerically and convert either alternative to `PinnedArm` using the degree cap and `critical_arm_pinned`.

The compile log `forced_core_lean.log` reports only

```
[propext, Classical.choice, Quot.sound]
```

for all four theorems; there is no `sorryAx`. This was a focused local compile against current imported oleans, not a full rebuild of the concurrent Lean tree.

### Sharp boundary of the union argument

If $|U|=21$, the inequality alone gives only degree 14. The numerical assignment

$$|Z_x|=16,\quad (\deg_x c,\deg_x d,\deg_x e,\deg_x f)=(16,13,14,14),\quad |O|=5,$$

with endpoint parts $2+3=5$, satisfies every inequality used here and the degree sum 57. This is an **arithmetic boundary witness, not a $K_{58}$ colouring or SAT model**. The other 105 records cannot be covered merely by widening the union-20 theorem.

## 3. The exact fixed-centre 24-formula cover

Every branch fixes $q=18$, $p=16$, $r=17$, with two positive orientation units for $\chi(18,16)=d$ and $\chi(18,17)=e$, where $d,e\in\{0,2,3\}$.

- If $d\ne e$ (six ordered pairs), the unique remaining non-1 colour $f$ is forced critical by the 20-point union theorem.
- If $d=e$ (three choices), two separate branches choose either of the other colours as $f$. At least one choice is critical by the equal-colour theorem.

These are $6+3\cdot2=12$ guards. The manifest lists every guard explicitly, including `same-colour (0,0,2)` as guard 0.

Within a guard, the arm in colour $f$ has size 15 or 16. Choose any 15 of its vertices. These 15 vertices induce a triangle-free 3-colouring using the colours other than $f$, so `named_15`/`classified_15` gives either U or T in literal host colours. Taking U and T for each guard therefore gives a sound 24-formula cover; there is no need to size-split 15 versus 16.

The optional `rotated36` manifest instead uses all three possible rainbow centres and six ordered active-colour pairs, then U/T. It follows from the general theorem alone and does not use the special two-point equal-colour bound.

## 4. Catalogue embedding gadget

For a fixed guard and template kind, `forced_core.py` does **not** enumerate arbitrary $K_{15}$ supports. It introduces one-hot variables $M_{i,v}$ for 15 local template vertices and eligible host vertices and imposes:

1. every local vertex has exactly one host image;
2. distinct local vertices have distinct host images;
3. each image is an $f$-neighbour of 18;
4. every internal host edge has the template colour under the literal palette `f.succAbove`.

Both host orders $(i\mapsto u,j\mapsto v)$ and $(i\mapsto v,j\mapsto u)$ are encoded. No order-preserving embedding is assumed. Candidate pruning removes only $v=18$, a directly prohibited $f$-edge, or an edge fixed to another colour; the latter is justified by the checked exact-one-edge-colour clauses. Thus no embedding required by the completeness argument is removed.

At `199.62`, all fixed-centre branches have 40 eligible hosts and 600 map variables. Per branch the gadget has:

```
15 at-least-one clauses
11,700 local at-most-one clauses
4,200 injectivity clauses
600 arm-membership clauses
163,800 internal-colour clauses
```

With two orientation units this adds 180,317 clauses. Map variables are exactly 18030..18629, immediately after the Sinz range 17848..18029 and disjoint from every parent/guard variable. Each complete fixed24 formula has top 18629 and 350,111 clauses.

For any selected 15-subset of an arm, `classified_15` supplies an injection satisfying precisely these clauses. Conversely, a satisfying valuation explicitly exhibits an injective colour-preserving 15-vertex template inside the $f$-arm. This is a necessary strengthening of the original branch, not an unsupported assertion that a whole near case is one fixed placement.

## 5. Computational checks and representative artifacts

Run all commands from this member directory.

```bash
python3 forced_core.py selftest > selftest.json
python3 forced_core.py manifest > manifest.json
python3 forced_core.py manifest --scheme fixed24 > manifest_fixed24.json
python3 audit_emitted.py > artifact_audit.json
python3 audit_emitted.py --fixed > artifact_fixed_audit.json
```

Checks in `selftest.json` include:

- exact frozen-row and near-base hashes;
- complete exact-colour and triangle-free row semantics;
- 280 exhaustive small Sinz projection assignments;
- all 24 nonmonochromatic three-colourings of the sender triangle: at least two rotating orientation guards hit;
- all nine colour pairs at 18 in the fixed-centre scheme, with six rainbow guards and two possible $f$ choices for each common colour;
- all $3^6=729$ three-colourings of $K_4$: gadget satisfiability agrees with the direct injection definition for every colouring and all 24 injections;
- positive identity embeddings for actual U and T $K_{15}$ templates and rejection of a deliberately wrong internal edge for that map.

Two representative full CNFs were emitted and independently reparsed by `audit_emitted.py`, which compares the original 169,794-clause near prefix against m2's untouched formula and then replays every added clause:

| scheme / guard / kind | SHA-256 | bytes | top / clauses |
|---|---|---:|---:|
| fixed24 0 (d=e=0,f=2) / U | `cdbf4f28f95a3a374d513aeff46d11f94c3d40c1cea0148170f8884ab023f93f` | 6,956,448 | 18,629 / 350,111 |
| rotated36 12 (d=0,e=2,f=3) / U | `0c607cf4ef782e6e9f68fb3b7f008c0752fe774169cad8deed0f71bf26a0aaa5` | 6,956,448 | 18,629 / 350,111 |

The manifests supply deterministic specifications and counts for all remaining branches. Generate any one with, for example:

```bash
python3 forced_core.py emit-one --scheme fixed24 --orientation 0 --kind U --out near199_62_fixed00_U.cnf
```

The two representatives are not a cover by themselves. All 24 (or all 36 for the rotating scheme) are required.

## 6. Remaining obligations

1. No solver was run on these strengthened formulas and no DRAT exists here. Their practical difficulty is unmeasured.
2. Complete verified refutations of all 24 fixed-centre formulas would exclude only record `199.62`. The other 153 open records still stand; only 49 satisfy the particular 20-point-union premise.
3. The older reported refuted branches and their raw verified proofs are not supplied in the attachment. They must be accounted for separately before any complete $F_{18}$ cover is asserted.
4. Transfer from a complete $F_{18}$ refutation to parent 1500 additionally needs the exact symmetry/provenance chain or sufficient independent $x=19/20$ refutations. No such transfer is proved here.
5. The Lean theorem-to-CNF connection is independently checked by the scripts above, not embedded as a new verified Lean-CNF bridge. The local Lean corollaries are kernel checked; their use against the frozen CNF rests on the explicit row/unit/hash audits documented here.

The main files are `ForcedCore.lean`, `forced_core_lean.log`, `forced_core.py`, `selftest.json`, `manifest_fixed24.json`, and the two `artifact_*audit.json` logs. Exact file hashes are in `SHA256SUMS`.
