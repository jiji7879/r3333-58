# m1 — full physical near-base palette audit

## Outcome

**No nonidentity permutation of the three non-root colours gives a model-preserving symmetry of the exact near base.** The obstruction is already in the frozen positive root units and does not depend on any assignment to sequential-counter, support-selector, catalogue, or other fresh variables. Consequently, the 24-formula split cannot be quotiented by these colour permutations merely by transporting guards and catalogue embeddings: every strengthened formula retains this same pinned base.

This is a precise counterexample to the required arbitrary-model palette transfer. It is **not** a SAT or UNSAT result, does not rule out an unrelated future case analysis, and is not a proof that no cleverly selected smaller cover could ever exist. It disproves the proposed $S_3$-orbit justification for this exact CNF object.

The clause audit is complete for the frozen row, all 47 parent units, all 365 appended Sinz clauses, and all 43 near-cube units. Every residual under the natural physical map is enumerated in `palette_residuals.jsonl.gz`. No long solver or nontrivial SAT instance was run.

## 1. Exact objects and conventions

The independently parsed frozen row is

```text
research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf
p cnf 17847 169339
SHA256 9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
```

The reconstructed near base has exactly 18,029 variables and 169,794 clauses, with SHA-256

```text
648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e
```

An early local transcription error in the final Sinz clause was caught by this hash and corrected before any result was retained.

The script also reparsed and hashed accepted guard0/U representative `near199_62_fixed00_U.cnf`, checked its 18,629/350,111 header and SHA-256 `cdbf4f28f95a3a374d513aeff46d11f94c3d40c1cea0148170f8884ab023f93f`, and verified that its complete 169,794-clause body prefix is byte-identical to the reconstructed near body. The next two lines are the independently computed orientation units `3173 = var(18,16,0)` and `3333 = var(18,17,0)`.

Internal colour 1 is the fixed root colour. The three permuted colours are internal $(0,2,3)$, corresponding to human colours $(2,3,4)$. Cycle notation below first uses internal colours, with human cycles in the summary table.

For a lexicographically zero-based edge index in `itertools.combinations(range(58),2)`,

$$\operatorname{var}(u,v,c)=4\,\operatorname{index}(\min(u,v),\max(u,v))+1+c.$$

The checker inverts this formula on all 6,612 host variables. The natural candidate map sends $(u,v,c)$ to $(u,v,\sigma c)$, preserves every literal sign, and initially leaves every auxiliary variable fixed. Clause membership is tested as a clause set by sorting literals; an ordered-list fixed result is recorded separately and is stronger.

## 2. Complete clause-region accounting

All indices are zero-based within the near body.

| region | exact extent | count | regeneration / palette behaviour |
|---|---:|---:|---|
| edge has a colour | within 0–11570 | 1,653 | all four-literal clauses, checked against every edge |
| pairwise colour exclusion | within 0–11570 | 9,918 | all six binaries per edge; these two families are interleaved seven clauses per edge |
| monochromatic-triangle exclusion | 11571–134994 | 123,424 | $4\binom{58}{3}$ clauses; permutes exactly within the region |
| frozen signed units | 134995–135307 | 313 | 272 positive, 41 negative; residuals are completely enumerated |
| 15 class-0 guarded counters | 135308–145052 | 9,745 | exact `CardEnc.atleast` regeneration for every block |
| 13 sender blocks | 145053–169271 | 24,219 | each has 797 threshold + 1,066 support clauses |
| global sender counter | 169272–169338 | 67 | exact at-least-4 regeneration |
| parent units | 169339–169385 | 47 | fixed pointwise |
| near Sinz counter | 169386–169750 | 365 | fixed ordered-list-wise |
| near-cube units | 169751–169793 | 43 | fixed pointwise |

The row accounting is

$$135308+9745+13(797+1066)+67=169339,$$

and appending $47+365+43$ gives 169,794. The disjoint region partition in the program covers exactly indices 0–169793.

### 2.1 Frozen units

The unit colour census is $(50,105,79,79)$ for internal colours $(0,1,2,3)$. In particular, all 57 root edges have a positive pin:

```text
var(0,v,0) for v=1..15   (15 pins)
var(0,v,1) for v=16..29  (14 pins)
var(0,v,2) for v=30..43  (14 pins)
var(0,v,3) for v=44..57  (14 pins)
```

Examples are 1 on edge $(0,1)$ in colour 0, 62 on $(0,16)$ in colour 1, 119 on $(0,30)$ in colour 2, and 176 on $(0,44)$ in colour 3. The three permuted palettes also occur in the many non-root template pins, so the obstruction is not an isolated unit omitted from another encoding audit.

### 2.2 Class-0 sequential counters

Each block was independently regenerated after constant simplification from the actual signed units. Five blocks have 31 candidates, bound 10, 209 counter variables after their guard, and 409 clauses; ten have 42 candidates, bound 14, 391 counter variables after their guard, and 770 clauses. Guard/candidate/auxiliary boundaries and all candidate literals are recorded in `palette_receipt.json`.

Under $(2\,3)$, colour 0 is fixed and all 9,745 clauses are fixed pointwise. Under every permutation moving colour 0, the fixed-auxiliary candidate map leaves 4,585 pointwise-fixed clauses and has 5,160 residuals. Per block the residual counts are:

- 220 for each of the five 409-clause blocks;
- 406 for each of the ten 770-clause blocks.

Thus $5(220)+10(406)=5160$. These are literal-map failures, not by themselves an existential argument. The separate root-unit proof below is what rules out every auxiliary re-extension.

### 2.3 Sender thresholds and private support selectors

For sender $v=17,\ldots,29$, the guard is

$$g_v=11598+478(v-17).$$

The first 797 clauses are exactly a guarded at-least-14 sequential counter on the 43 colour-1 indicators from $v$ to vertices outside class 1. It uses variables $g_v+1,\ldots,g_v+406$.

The following 1,066 clauses were also fully decoded. Variables $g_v+407,\ldots,g_v+477$ are 71 private selectors. Each has 15 binary clauses determining the signs of the colour-1 edges from $v$ to vertices $1,\ldots,15$; the final 72-literal clause is $[-g_v,s_1,\ldots,s_{71}]$. Across all senders, the same 71 supports occur. Reconstructing the pinned $K_{15}$ template directly from its 105 positive units (35 edges in each of colours 1,2,3), these are exactly the 60 four-sets with colour-2 path degrees $[1,1,2,2]$ and 11 five-sets with colour-2 degrees $[2,2,2,2,2]$, all colour-1-free.

Every physical sender-threshold and support-selector literal is either auxiliary or colour 1. Hence all $13(797+1066)=24,219$ clauses are fixed ordered-list-wise by every palette permutation. No support/private block is omitted.

The final 67 clauses exactly regenerate at-least-4 of the 13 sender guards with auxiliaries 17812–17847. Together the checks show that the row uses precisely every private variable 6613–17847, with no unclassified interval.

### 2.4 Parent, near counter, and cube

The four parent guards and 43 parent neighbourhood indicators, all 365 at-most-13 Sinz clauses on colour-1 inputs, and all 43 signed near-cube indicators are unchanged under every palette permutation. The Sinz list is fixed even in its original order and keeps variables 17848–18029. Therefore none of these accepted suffixes can remove or mitigate the frozen-row obstruction.

## 3. Exact residual census

The residual is the number of source near-base clauses whose image is absent from the whole target near-base canonical clause set. In this audit it equals the residual against the whole frozen row and also the sum over the disjoint same-region tests; no image is accidentally rescued by another region.

| internal $\sigma$ | human $\sigma$ | unit residuals | class-0 residuals | all other regions | whole near base |
|---|---|---:|---:|---:|---:|
| $(2\,3)$ | $(3\,4)$ | 158 | 0 | 0 | 158 |
| $(0\,2)$ | $(2\,3)$ | 129 | 5,160 | 0 | 5,289 |
| $(0\,3)$ | $(2\,4)$ | 129 | 5,160 | 0 | 5,289 |
| $(0\,2\,3)$ | $(2\,3\,4)$ | 208 | 5,160 | 0 | 5,368 |
| $(0\,3\,2)$ | $(2\,4\,3)$ | 208 | 5,160 | 0 | 5,368 |

The unit counts are exactly all units in the moved colours: $79+79=158$, $50+79=129$, or $50+79+79=208$. Every moved unit image is absent from the row. The complete 21,472-row residual ledger has SHA-256

```text
6fa1963e4e291bf33b2ff6ac7d6d6fe586077d408fa91658914a518c4e31adc2
```

Each record gives the permutation, zero-based source index, region, source clause, image clause, and whole-row/whole-base membership flags. The identity is a positive control: it fixes all 169,794 clauses pointwise.

## 4. Auxiliary-independent semantic obstruction

Let $B$ be the exact near base and let $\sigma$ be any nonidentity permutation of $(0,2,3)$ fixing 1. Choose a root edge $e=(0,v)$ whose pinned colour $c$ is moved. Such an edge exists for every nonidentity $\sigma$, using the fixed colour 0 for $(2\,3)$ and classes 2 or 3 otherwise. Write

$$u=\operatorname{var}(0,v,c),\qquad u_\sigma=\operatorname{var}(0,v,\sigma c).$$

The unchanged target $B$ contains $[u]$ and the exact-one binary $[-u,-u_\sigma]$, while $\sigma(B)$ contains $[u_\sigma]$. Therefore $B\wedge\sigma(B)$ is UNSAT on this one edge.

More directly, suppose hypothetically that $\alpha\models B$ and let $\beta$ be its palette relabelling on host-edge variables. Since $\alpha(u)=1$, the definition of the map gives $\beta(u_\sigma)=1$. But the target unit requires $\beta(u)=1$, contradicting $[-u,-u_\sigma]$. This argument uses only unchanged host-edge clauses. **No assignment to class-0 counters, sender counters, support selectors, Sinz variables, catalogue maps, or any other fresh auxiliary can repair it.**

Concrete witnesses checked for every permutation are:

| $\sigma$ | target unit | permuted unit | exact-one clause |
|---|---:|---:|---|
| $(2\,3)$ | 119 | 120 | $[-119,-120]$ |
| $(0\,2)$ and $(0\,2\,3)$ | 1 | 3 | $[-1,-3]$ |
| $(0\,3)$ and $(0\,3\,2)$ | 1 | 4 | $[-1,-4]$ |

A source colouring of this small pinned-edge subsystem already gives a concrete mapped assignment outside the target subsystem. The script runs 15 tiny SAT controls on just one edge's seven exact-one clauses plus one or two units: each original-pin-only control is SAT, each original-plus-permuted-pin control is UNSAT, and each permuted-pin-only control is SAT. The last control prevents a trivially inconsistent test harness. The mathematical clause argument above, rather than the solver result, is the proof.

### Scope of the projection statement

This disproves the needed total model transfer along the palette action, even as a hypothetical map. It also shows that no common host-edge assignment can satisfy both $B$ and $\sigma(B)$ with auxiliary extensions. It does **not** decide whether $B$ is satisfiable, and it does not assert or deny incidental equisatisfiability of the separate formulas $B$ and $\sigma(B)$: that weaker question is irrelevant to transporting an arbitrary near model into a retained strengthened formula. One must not turn a potential UNSAT-only situation into a claimed explicit symmetry of models.

## 5. Consequence for a reduced representative list

A branch-representative cover requires every model of the unchanged near base to extend to a retained strengthened formula. Palette quotienting would require the relabelled host model still to satisfy that same base. Section 4 shows that this fails for every nonidentity colour permutation, before any guard or $U/T$ gadget transport is considered. Thus abstract guard orbits and successful conditional catalogue-embedding transport do not supply a sound reduced cover here.

The exact remaining gap for any proposed palette-reduced list is therefore fundamental: supply a different, mathematically valid model transfer that also respects the frozen literal root/template pins, or prove coverage without that transfer. Merely re-extending auxiliaries, permuting ordered pairs $(d,e)$, joining the two common-colour alternatives by a swap, or renaming U/T local palettes does not address this gap.

## 6. Reproduction and limits

Run from this directory:

```bash
python3 palette_audit.py > run.log 2> run.err
python3 -m py_compile palette_audit.py
```

The script uses the frozen row and accepted representative read-only, writes only `palette_receipt.json` and `palette_residuals.jsonl.gz` here, and checks all data used in this report. It uses `python-sat` only for exact counter regeneration and the one-edge controls. There is no new Lean lemma and no Lean or tracked source edit.

No parent closure, frozen $F_{18}$ cover, near/far refutation, catalogue-branch SAT/UNSAT verdict, or Ramsey-bound advancement follows. The accepted 24 formulas remain a prerequisite for possible future proof-producing solves; this audit supplies no reduced replacement and no proof certificate.
