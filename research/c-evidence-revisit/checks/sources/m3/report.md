# D2 (board d3): small, independently certified gap-four pilot — profile (15,15,15,12)

Member m3, swarm smx57vvk2. Base measurement only: no lex/degree cap, no added family,
one seed, one solver process, 120 s cap. Nothing here is a Ramsey bound or a ledger
closure; it is 10 rows out of 20,017.

## 1. Coverage precondition (computed, not quoted)

`results/gap4-2026-11-25/open-row-ids-15151512.txt`: 20,166 distinct OPEN rows, all arm 0.

| batch | data rows |
| --- | ---: |
| `.scratch/k58par/campaign/gap4_UUU_149.tsv` | 149 |
| `bare_C` / `bare_D` / `bare_E` / `bare_F` | 60 / 60 / 13 / 3 |
| `cert_A` / `cert_B` / `verdicts` | 25 / 20 / 2 |
| **union (distinct)** | **149** |

So the 183 recorded runs cover 149 distinct rows, i.e. **34 runs are repeats**
(bare_C∩bare_D 25, bare_D∩bare_E 4, bare_C∩bare_F 2, bare_C∩verdicts 2, bare_D∩bare_F 1,
bare_E∩bare_F 1, bare_F∩verdicts 2). Every batch is a subset of the 149 UUU ids.

Ledger cross-tab of the 20,166: charge 11 → 13,154 (`TTT-` 13,005 + `UUU-` 149),
charge 9 → 5,982 (`TTU-`), charge 3 → 1,030 (`TUU-`). All 149 `UUU-` rows are closed,
so **every unswept charge-11 row is `TTT-`**. Unswept = **20,017**
= 13,005 + 5,982 + 1,030. `attachments/look-through-this-and-sb7r/hard.txt` is not a
difficulty screen: it holds 20,165 of the 20,166 open ids, so listing there carries no
information and the sample below is not preselected-hard.

Sample drawn once with `random.Random(20261125)`, stratified 6/2/2
(`work/sample.json`), one seed per row, no re-draws.

## 2. What my own code verified (independent of the campaign's filter script)

`work/pilot_build.py` (mine; `tools/gap4/run_units_bulk.sh` was not reused):

1. **Host rebuild.** `host(58)` written from the definition: for each of the 1,653 edges
   1 at-least-one + 6 at-most-one clauses, plus 4 no-monochromatic-triangle clauses per
   3-set: 7·1653 + 4·30856 = **134,995**. For every row, **0 host clauses missing** from
   the `balance.py --dense` row CNF.
2. **The physical filter is exactly host+units.** Keeping clauses with all |lit| ≤ 6612
   leaves 135,494–135,498 clauses; subtracting my host leaves **0 non-unit clauses** and
   499 or 503 units. Every dropped clause has a literal of magnitude ≥ 6,614 (max-abs
   range 6,614–24,624), so no clause straddles the 6,612/6,613 boundary.
3. **No vacuous closure.** In all 9 retained units CNFs: positives are edge-distinct
   (0 edges pinned twice), 0 positive/negative clashes on the same edge-colour, and
   **0 monochromatic triangles among the pinned positive edges**. The pins are a
   consistent triangle-free partial colouring; the refutation needs the host clauses over
   unpinned edges, so "the frozen units alone are contradictory" is a genuine statement.
4. **Row identity recomputed.** `sha256(json(family,placement,charge))` with sorted keys
   and `(',',':')` separators reproduces **all 10** ids exactly. The frozen
   `results/ledger-2026-11-22.tsv.gz` independently agrees on id/profile/kinds/arm/branch/
   status = OPEN for all 10 (it carries no placement/charge columns; the id hash is what
   ties family+placement+charge to the row).

## 3. Results — 10 fresh rows, units CNF, cap 120 s, kissat 4.0.4

`UNSAT_VERIFIED` = `drat-trim CNF DRAT` (no `-i`, no `-w`) printed `s VERIFIED`.
`work/receipts.tsv` is the machine record; `work/cnf/*.units.cnf` are the exact formulas.

| row | charge | kinds | clauses | units | s | proof MB | core | verdict |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- | --- |
| 0356e2ed | 3 | TUU- | 135,494 | 499 | 11 | 33.3 | 9,340/135,494 | UNSAT_VERIFIED |
| a2d7a07e | 3 | TUU- | 135,498 | 503 | 17 | 51.3 | 5,316/135,498 | UNSAT_VERIFIED |
| 9efd4b5b | 9 | TTU- | 135,498 | 503 | 11 | 35.4 | 12,225/135,498 | UNSAT_VERIFIED |
| c4e8a184 | 9 | TTU- | 135,498 | 503 | 14 | 40.4 | 5,122/135,498 | UNSAT_VERIFIED |
| 0c300b89 | 11 | TTT- | 135,498 | 503 | 27 | 75.0 | 5,394/135,498 | UNSAT_VERIFIED |
| 3a19892e | 11 | TTT- | 135,498 | 503 | 14 | 41.8 | 5,153/135,498 | UNSAT_VERIFIED |
| 4de3c855 | 11 | TTT- | 135,498 | 503 | 16 | 46.4 | 5,216/135,498 | UNSAT_VERIFIED |
| 7f14e82c | 11 | TTT- | 135,494 | 499 | 39 | 103.9 | 8,422/135,494 | UNSAT_VERIFIED |
| a790b7c8 | 11 | TTT- | 135,498 | 503 | 15 | 41.8 | 4,950/135,498 | UNSAT_VERIFIED |
| d7ae40c2 | 11 | TTT- | 135,498 | 503 | 15 | 44.4 | 5,062/135,498 | UNSAT_VERIFIED |

10 / 10 UNSAT, 10 / 10 strictly replayed, **0 OPEN, 0 timeouts, 0 unchecked**.
seconds: min 11, median **15**, mean 17.9, max **39**. Proofs hashed then deleted
(514 MB written, 0 MB kept; hashes in `receipts.tsv`).

**One like-for-like cost point** (same row `0356e2ed`, full `--dense` row CNF instead of
the units subset, 196,724 clauses): UNSAT in **33 s**, 37.7 MB DRAT, `s VERIFIED`
(7,015/196,724 in core), i.e. ≈ 3× the 11 s of its units CNF.

## 4. Is the old ~45 s/row estimate a fair pilot?

For the objects this campaign would actually use, yes — and it is conservative:

* **units CNF (135.5k cl)**: median 15 s, mean 17.9 s, max 39 s over 10 stratified fresh
  rows. The historical 17–44 s / "median 33–46 s" band is reproduced and slightly beaten.
* **row CNF (196.7k cl)**: 33 s on the single row measured here against the README's
  ~44 s for row 0684ba38 — same order, so the historical 40–60 s figure is fair, not
  optimistic.
* The earlier 269 s `TTT-` outlier does not recur: the 6 fresh `TTT-` rows took 27, 14,
  16, 39, 15, 15 s. The kind (`TTT` vs `UUU`) is not what costs time.

**Projection (labelled, from 10 rows, not a bound and not a ledger claim).** At median
15 s and mean 17.9 s, 20,017 rows is ≈ 83–100 CPU-hours on the units object, ≈ 555 CPU-hours
on the row CNF at the 3× ratio (the campaign's ~250 CPU-hour figure sits in that band and is
consistent). Worst case if every row needed the full 120 s cap: 667 CPU-hours — but 0/10 hit
the cap, so the central figure is the relevant one. Storage: 33–104 MB per DRAT, mean 51 MB,
median 44 MB ⇒ 0.9–2.1 TB if proofs were kept for the whole profile; the pilot kept hashes
and deleted proofs, which is what a real sweep should do.

## 5. What this does NOT establish

* **Not a bound.** 10 rows of 20,017; no Ramsey statement, no ledger closure, no aggregate.
* **No timeout counted as evidence**, because none occurred. Any future `OPEN` is `OPEN`.
* **One gap remains open in the transfer.** `units ⊆ row` is definitional and confirmed by
  construction (the units CNF is the |lit| ≤ 6612 filter of the `balance.py --dense` row
  CNF: 0 non-host non-unit clauses survive). What is *not* independently confirmed is that
  `balance.py --dense` reproduces the campaign's **certified** clause set for these 10 ids:
  no stored per-row formula hash exists in the repo for them, so I could not compare against
  a receipt. This is the same encoder the campaign itself hands to its batch recipe, so the
  gap is inherited from the campaign, not introduced here — but it is unverified for these
  rows and should not be described as checked.
* The clause counts differ from the README's 196,994 (row 0684ba38, `UUU-`): 196,724 here,
  and 135,494 vs 135,498 units CNFs within my own sample. The counts are row-dependent
  (499 vs 503 unit pins), so clause count alone is not a fingerprint.

## 6. Reproduce

```sh
M=.ultramath/smx57vvk2/m3/work
python3 $M/pilot_build.py ROW $M/cnf .            # units CNF + host audit + hashes
bash $M/run_row.sh "$PWD" "$M" ROW 120            # kissat --time=120, then drat-trim
.scratch/satcheck/bin/drat-trim $M/cnf/ROW.units.cnf ROW.drat   # no -i/-w
```

`drat-trim` writes its verdict as `\rs VERIFIED` — grep only after `tr -d '\r'`
(this is the campaign's own `UNSAT_UNCHECKED` grepping bug; it bit me once here).

Files: `work/receipts.tsv`, `work/cnf/*.units.cnf`, `work/cnf/*.drat.log`,
`work/cnf/pilot.jsonl`, `work/unit_audit.json`, `work/sample.json`,
`work/pilot_build.py`, `work/run_row.sh`.
