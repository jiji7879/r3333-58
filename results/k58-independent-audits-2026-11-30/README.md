# Independent closure and cap audits (30 November 2026)

## Scope and totals

The two accepted reviews in this directory are verification work, **not new exclusions**. Current
certified totals therefore remain **65,786 exclusions**, **28,742 effective cases**, and **8,065 open
hard parents**, from the separate 81-node layer and the subsequent 45-case hard-parent audit
([45-hard-parent audit](results/k58-new-hard-parents-2026-11-30/README.md)). No row/profile/cover/Lemma L/Ramsey-bound result follows.

## m2: positive closure and cap checks

Independently recomputed positive evidence included in `m2/`:

- 18/18 direct-row formula hashes, trimmed proof hashes and `s VERIFIED` verdicts;
- all 378 pentagon cuts refuted with `row.cnf + negated cut`, all `s VERIFIED`;
- all 125,248 cases and 8,128 hard parents, A coverage 30,720, AC coverage 9,705, union exactly 40,425;
- the 15-literal no-good covering exactly case 1100;
- fresh case-1100 proofs in its 47-, 43- and 15-unit forms, using only Kissat with drat-trim;
- **335/651** direct cap-entailment DRAT results, with **316 correctly left open**—never interpreted as UNSAT
  or as a proof that the implications fail.

The judge reran the coverage script and got the same identities (`m2/coverage-review.log`).

### Why the proposed cap caveat does not reduce the certified floor

The report's concern was that the cap counters had encoding checks but not all direct SAT entailments.
That is only the direct-SAT picture. The pre-existing mathematical bridge is checked in `caps-axioms-full.log`:
`card_le_five_of_two_colours`, `cap_le_five` and `root_cap_le_five` each compile with dependencies only on
`propext`, `Classical.choice` and `Quot.sound`.

The retained exhaustive counter ledger `.ultramath/smx24rf10/m2/logs/s13_exhaustive.log` additionally gives:

- 651/651 components exactly at-most-$k$;
- $k+\mathrm{pre}=5$ and $p\ne q$ throughout;
- 1,177,447 subsets of size $k$ admitted and 1,813,541 of size $k+1$ rejected.

The root-cap theorem supplies the required at-most-five bound, and the exact counter encoding plus the
corrected forced-pin accounting completes every one of the 651 instances. Atoms already pinned to a
different colour only weaken a counter, harmlessly. Therefore the AC and later pin-node layers retain
exactly their earlier cap premise. **The proposed 58,772 floor is not adopted.** Direct DRAT is only an
alternative certificate, not a prerequisite for all 651 entailments.

## m5: bounded witness-first outcome

`m5/` retains the independent case-space/structure data and its no-solve reproduction. Independently
rerunning that script reproduced 125,248 cases, 8,128 hard cases, all 18 units/formula hashes,
40,425 A/AC cases, and no-good coverages 1/63/63/3008. Its bounded witness searches found no
semantically replayed model. Every timeout remains `open`, **not evidence of UNSAT**, and no new
exclusions result.

The additional case-1089 fresh solve is not promoted to a new retained certificate in this audit:
`runk.py` unlinks its DRAT after recording the successful checker verdict. This does not affect the
existing 18-case certificate for that same parent or the overall count.

### Correction to the neighbourhood test

The member's structure routine accidentally omitted vertex 0 from its `N1_16` list. The full set is

$$\{0\}\cup\{1,3,6,7,12\}\cup\{30,\ldots,34\}\cup\{44,\ldots,48\},$$

which has 16 vertices and 120 internal edges, not 15. The separate `16_colour1_nbrs` list includes this
root correctly. The judge's independent repair, `n16-full-check.log`, verifies all 120 pinned edges,
all palettes, all vertex degrees exactly 5 in colours 0, 2 and 3, and zero monochromatic triangles.
The partial member check was not accepted as the source of that full result.

## Recovered RUP ledger

Both reports say that the 58,754-case RUP ID list could not be located. It is now recovered:
`.scratch/review-smx2bfozl-m5/census.log` partitions all 125,248 cases into **58,754 conflicts** and
**66,494 OK cases**. It includes all 24,301 direct propagation proofs and yields exactly 3,594 new AC
cases. This corrects only the search-history statement and changes no totals.

## Files

- `m2/README.md`, `m2/summary.json`, `m2/reproduce.sh`, and `m2/logs/`: the member's bounded audit.
- `m2/coverage-review.log`: the judge's independent coverage replay.
- `caps-axioms-full.log`: the current kernel proof's axiom check.
- `m5/REPORT.md`, `structure.json`, `closed18_rebuild.json`, `cover_check.json`, `nogood_check.json`,
  `gaps1500.jsonl`, `reproduce.sh`, and `reproduction-review.log`: the bounded witness-first evidence.
- `n16-full-check.log`: the complete repaired check of `N1(16)`.
