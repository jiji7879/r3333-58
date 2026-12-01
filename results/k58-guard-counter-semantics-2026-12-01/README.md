# Complete counter semantics: 31 guarded counters plus both final native counters

**Status: VERIFIED.** All 31 guarded sender counters have now been shown, by independently replayed DRAT proofs, to imply their physical input counts when their guards are true. The two final native totals `AtLeast(15,6)` and `AtLeast(31,6)` have also been proved to imply at least six inputs when satisfied. Every original counter remains satisfiable in a positive control.

This closes the counter-semantics obligation at all 31 guarded steps and both final native steps of `targetSuffixSteps`. It does **not** by itself finish sequential `ChainReady`, the physical threshold/coded-set equalities, the `expandKey`/palette bookkeeping, a full parent proof, or any Ramsey bound.

## Exact results

For each guarded step, let $C$ be its exact emitted clause list from `targetSuffixSteps`, $g$ its emitted guard and $x$ its complete physical input vector. The certified statement is

$$\operatorname{FormulaSat}(w,C)\land w(g)=true \Longrightarrow \#\{i:x_i=true\}\ge\text{the step's required floor}.$$

For each final unguarded native step at index 46 or 47, the certified statement is simply

$$\operatorname{FormulaSat}(w,C)\Longrightarrow \#\{i:x_i=true\}\ge6.$$

The direct contradiction premise is a fresh `SequentialCounter.regular` encoding that allows one fewer true input:

| family | steps | source positions | required floor | fresh contradiction bound |
|---|---:|---|---:|---:|
| retained sender counters | 15 | `16+2*k`, `k=0..14` | 14 | at most 13 |
| earlier guarded counters, 30-input form | 4 | `k=0,2,6,11` | 10 | at most 9 |
| earlier guarded counters, 41-input form | 12 | remaining `k=0..15` | 14 | at most 13 |
| final native `AtLeast(15,6)` | 1 | 46 | 6 | at most 5 |
| final native `AtLeast(31,6)` | 1 | 47 | 6 | at most 5 |

Each complete query is the exact original formula, plus the positive guard unit where applicable, plus a freshly allocated direct at-most counter over precisely the same physical inputs. Query UNSAT proves the required finite soundness statement; no unproved general reverse-counter lemma is assumed.

The physical interpretation of individual guards and coded sender sets is deliberately not assumed in the CNF contradictions. It remains a separate obligation, not something this package smuggles into the proof.

## Exact source binding

The families and input atoms come from direct Lean exports:

- `extracted.txt`: 15 retained counters at `16+2*k`;
- `extracted-critical.txt`: all 16 earlier guarded counters;
- `extracted-final.txt`: both final native counters at positions 46 and 47.

The export scripts are in `tools/`. No variable number was guessed: the original counter clauses are Lean's, and the later direct at-most counters use disjoint fresh auxiliary allocations. `certification.json` stores the source hashes and per-record query, control and proof hashes.

Every control (the exact original formula with the guard unit where applicable) returned SAT. All clauses of every returned model were independently checked. Thus none of the contradiction proofs rests on a base formula that was accidentally already inconsistent.

## Rebuild and replay

From the repository root:

```sh
python3 results/k58-guard-counter-semantics-2026-12-01/verify.py
```

The verifier uses `cadical` and the existing trusted `drat-trim` at `.ultramath/smx2ohdb1/m6/bin/drat-trim`. For portability, pass `--drat-trim /path/to/drat-trim` or `--cadical /path/to/cadical`.

Latest completed result:

```json
{
  "source_sha_match": true,
  "controls_SAT_models_validated": 33,
  "drat_proofs_rebuilt_and_VERIFIED": 33,
  "corrupt_query_rejected": true,
  "status": "PASS"
}
```

For each of the 33 records, `verify.py`:

1. re-reads the exact Lean-exported counter, checks the source hash and builds its positive control and contradiction query;
2. requires byte-identical agreement with the recorded hashes;
3. checks the returned control model against every clause of that control;
4. checks the packaged proof's SHA-256 and replays the rebuilt query against that proof, requiring exit 0 and `s VERIFIED` from native `drat-trim`;
5. rejects an altered-query control.

The exact source families are in `queries/`, `critical-queries/`, `final-queries/`, with the corresponding positive controls and DRAT proofs alongside them. Total package size is about 3.3 MB.

## What remains open

The counter/encoding semantics are now settled at all 33 relevant steps. The remaining obligations are structural and sequential, not another assertion that the emitted counters count correctly:

1. identify the coded sender sets with physical witness sets, including the forced sender;
2. compose the physical catalogue-mask construction through every later `ChainReady` valuation and its preservation bounds;
3. finish `expandKey` / `ColourUnit.ofEdge`, palette coherence and exact plan/encoding bookkeeping;
4. use the two adjusted guard-count equalities to instantiate the final totals without losing the distinction between a guard, its physical input count and a physical critical sender.

A bare `.ready (realizedValuation G e p)` statement remains vacuous wherever the emitted auxiliary guard is false. These DRAT certificates concern valuations where the guard is true and the emitted clauses are satisfied (and, for the unguarded final steps, all satisfying valuations); they do not assert existence of a physical colouring.

## Files

- the three exact source exports and three matching Lean export scripts;
- `queries/`, `critical-queries/`, `final-queries/` and matching `controls/`, `proofs/` directories;
- `certification.json`: all 33 records with source, query, control and proof hashes;
- `verify.py` and `VERIFY.LOG`: the complete replay and the passing receipt above.

No full parent, cohort, wall, sequential-chain or Ramsey-bound closure is claimed. The accepted global status remains $51\le R_4(3)\le62$.
