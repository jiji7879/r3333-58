# `smx55p9gc`: solver-improvement review

**Status: four directions independently accepted; all bounded, none a parent/branch closure.** No new native UNSAT verdict, no measured improvement over a native baseline, no production encoding/solver change, no row/cohort or Ramsey-bound change. Two-arm design-control direction is still running. This document records only what was independently checked; it does not infer failure of a whole method, family or row.

## What is genuinely new and useful

### m1 — Selective K4 re-pivot, exact but not exhaustive

At a monochromatic star in a triangle-free 3-coloured local \(K_4\), the partner triangle uses only the other two colours. Its repeated colour occurs on two adjacent edges, so **exactly two partner vertices are rainbow pivots**. At each such pivot, the existing D3 union bound applies, including outside-neighbourhood classes whose cardinality is not already pinned.

The extension makes those pivots moving: it guards six D3 counters on the actual star colour conjunctions and asks at least two of them to assert their outside bound. Projection forgets fresh variables; canonical counter assignments extend every physical parent model. This is a genuine conditional strengthening, not another fixed-literal RUP shadow.

Independent review:

- Checked 450 triangle-free 3-colourings of \(K_4\), 306 with a non-rainbow star at vertex 0, and **exactly 72 with no rainbow pivot**. The theorem therefore does not finish the 21 old non-rainbow cases.
- Replay of the exact guard/counter semantics passed with all **27,764** small input-and-auxiliary states. The 27,764 figure is exactly derivative bits, not a new parent closure count.
- Case 1553 remains outside the accepted 65,796+954 exclusion IDs. Plain parent SHA `faac1b7f…8721d`, strengthened `cd7c2aa6…bbc86` matched. Five native runs were all OPEN (largest 1M conflicts / 41.22 CPU s). No incomplete trace was counted.

### m4 — Base-aware D2/D3 with exact tile offsets and Lean bridges

Case **14352** (shape `455`) has exact \(|Z_{17}|=15\), not merely at most 16. Its unconditional pair bound improves **outside-union \(\ge3\) to \(\ge4\)**, and its guarded rainbow-triple bound improves **\(\ge8\) to \(\ge9\)**. These are precise uses of existing `K58.triple_union_bound_58` and `K58.lemmaD_three_58`, not a new global theorem.

The two local helper theorems compile, with only `[propext, Classical.choice, Quot.sound]` in both axiom outputs. See [Lean source](checks/Shape15.lean) and [log](checks/m4-lean.log).

The parent SHA `59b176cb…2351` was independently rebuilt from the frozen row plus 47 explicit case units; case 14352 is absent from the current exclusion unions. Fifteen extension variants plus the base matched the manifest hashes. Replay covered all **1,538** small-family input assignments over 28 counter layers and all **469** real-size boundary patterns: **64** UP refutations and **405** canonical constructions. The four-clause counter implications were independently read in both directions.

The decisive limitation is now precise:

- no additional physical literal at root;
- the same **29 live outside vertices** remain in both layers;
- direct D2 activation needs **26 further false inputs**, and direct D3 activation needs **21**. These are sufficient direct-input conditions, not a claim about all CDCL mechanisms.

Four native 60 s real-time trials remained OPEN, with unequal CPU grants. This is new, exact, useful delimitation, but not an argument to repeat those budgets.

### m3 — The four-sender overlap becomes an actual finite selector

The exact case-1500 `neg40` residual has four genuinely instantiated sender guards. Each of 17, 18, 19 and 20 has 797 literal-identical counter clauses forcing ≥14 colour-1 neighbours outside its 14-vertex root arm. The support clauses are not discarded as if they were merely guards.

Across 43 outside slots there are at least 56 incidences, so

$$Q\ge13 > 12=2\binom42.$$

Some pair therefore has ≥3 common colour-1 neighbours outside the arm. This is not merely an existential remark: the encoder selects all six moving pairs and their ≥3 common incidences using fresh AND and threshold variables. Its preserved neg40 prefix makes projection direct; physical incidence plus counted suffixes constructs all fresh states, so every model of the exact residual retains an extension.

Review checks:

- Rebuilt bytes are exactly the archived neg40, SHA `32ae94fd…b2d`; the four positive guard units occur in it. R2-all and chosen `18,19` pair hashes match the report.
- Fresh semantic replay checked all AND/threshold states on small exhaustive domains, sharp and random real-size incidence matrices, and every selector's allocation.
- The all-zero encoder-only control has a **two-byte** `0\n` proof: fresh native `s VERIFIED`, zero warnings and zero RAT. The sharp \(Q=13\) control is SAT with all 4,325 clauses evaluated. Neither validates or refutes the parent, and no such claim is allowed.
- The selected \((18,19)\) branch is still UNKNOWN at 60 s. The selector does not force an old physical literal or the reduced 40-literal placement clause.

This is useful non-vacuous encoding, but now the next exact step is to split common incidences between the 15 central outside slots and the remaining 28 outside-D candidates, rather than re-running the isolated selector.

### m5 — Degree-slack aggregate on OPEN case 1149

For selected senders 17–20 in a 14-arm, genuine units/root triangles give outside degree 15 for 17, and degree in {14,15} for the other three. The cap uses the root triangle plus the two-colour \(R(3,3)=6\) bound for each outside root-arm component.

Writing \(h_v\in\{0,1\}\) and \(H=h_{18}+h_{19}+h_{20}\), incidence degree total is exactly \(57+H\). With \(\binom{k}{2}\ge k-1\) and 43 slots,

$$Q\ge 14+H,\qquad Q+\sum_v(1-h_v)\ge17.$$

This is exact aggregate second-moment content, not a new existential pair and not a guessed degree hypothesis. The CNF uses **only fresh asserted units** beyond the parent. The four units include each at-least-14 output and the global aggregate output.

Independent checks:

- **1,749,108** small input-and-auxiliary counter states, including the five-input extremes, have precisely the canonical satisfying extension.
- **4,000** degree-compatible three-sender/over-five-slot incidence models construct valid counter/aggregated assignments.
- The negated-aggregate microcertificate replays `s VERIFIED`, zero warnings/errors and zero RAT. Its ordered CNF `d3642b22…8192a` and DRAT `1824d0f6…3611a` are retained here for direct replay. Its stronger boundary-six-slot counterpart has a full six-slot SAT control, independently satisfying all 609 clauses. Both prove only their specified abstract incidence claims.
- The strengthened target has SHA `0abe0de3…2fa0` and preserves the exact parent prefix. Parent `b521d40d…5ee17` is absent from the current 66,750-ID exclusion union.
- All eight degree-slack branches extend every model under the stated physical degree bounds, yet **every branch remains UP-unrefuted and produces no new original-variable assignment**. The two native parent diagnostics remain UNKNOWN.

The corrected inequality matters: at degree total 57 the exact balanced minimum is 14, whereas at total 56 it is 13. m5 uses the exact degree sum, not a rounded result. No reviewer-side concern about that bound remains.

## Coordinator’s K5 delimitation

m1's pivotless K4 cases cannot simply be repaired by moving to K5. An independent exhaustive pass finds **17,136** 3-coloured K5 assignments with no monochromatic triangle, and **36 without any rainbow pivot**. The explicit first counterexample and all counts are in [K5 receipt](checks/k5-orientation.json). No larger orientation search was launched, and this is not a claim that no wider orientation strategy exists.

## The solver-level verdict

The tested ideas are now more than plausible clauses: they have correct physical hypotheses and proved extension semantics. They **do not currently open a row** or establish a faster solver. A recurrent, independently measured obstruction has emerged:

> Correct aggregate or moving-existential constraints can fix only their own auxiliary variables. Without coupling common incidences to existing placement/support/D candidates, root propagation leaves the actual search geometry untouched.

The right successor is therefore a physical incidence/common-neighbour decomposition, especially the centre-outside/outside-D split at case 1500, rather than more copies of the same counters, longer identical timeout panels, or larger K5 pivot searches. That decomposition has not yet been proved useful.

## Evidence locations

The source reports are under `.ultramath/smx55p9gc/{m1,m3,m4,m5}/`. They include full CNF/JSON/command receipts. Coordinator replay scratch remains under `.scratch/review-smx55p9gc/`. This commit includes the helper Lean module, native micro **log**, K5 receipt and coordinator repeat-check script. The tiny micro CNF and DRAT themselves remain in the source swarm directory rather than violating the repository ignore rules; large parent formulas and incomplete search traces stay out of Git.

For the micro host only:

```sh
tools/color-resolved-wallcc/bin/drat-trim \
  .ultramath/smx55p9gc/m5/out/micro-n5-negated-aggregate.cnf \
  .ultramath/smx55p9gc/m5/out/micro-n5.drat -p -U -W -I
```

`m4-coordinator.py` can recompute m4's small semantics, target identity and hashes (its duplicate bookkeeping in the receipt filenames does not double-count physical files). No native parent run is needed or implied by these commands.
