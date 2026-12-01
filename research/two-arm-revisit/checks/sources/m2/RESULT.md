# D1: the 19 arm-B-pinned cubes of L6 at 14+14 on the T^- template

Member m2, swarm smx4t4hl6, direction d4 ("D1 open pins, T^-").
Nothing outside this directory was modified; the repo's tracked files were not
touched.

## Result

**18 of the 19 one-arm-B models in the deterministic pool do not extend to a
two-arm model of L6.  Every one of those 18 non-extensions has a DRAT proof that
I replayed here with drat-trim to `s VERIFIED`, with 0 RAT lemmas in core.  One
model (idx 3) is still open at 260 s / 2 599 552 conflicts, and none is SAT.**

The record (`results/two-arm-interface/README.md` §4) had 10 of 19 dead, of
which exactly one had a retained proof and one had none; the 9 remaining pins
were open at 45 s.  The 9 former open pins are all now certified UNSAT
(idx 2,4,8,9,12,13,14,16,18) and 8 of the remaining 9 known-dead pins are now
certified too, so the table below is certificate-backed in 18 of 19 rows.

**This is not a decision of L6.**  Each row is a cube (arm B fixed completely:
14 words + 91 internal pair colours, 301 unit clauses on top of the 114 385
encoder clauses): UNSAT refutes that one arm-B model and nothing else, and SAT
would have produced a model of L6.  There is no SAT row, so L6 remains UNDECIDED
at 14+14 on T^-.  What the table quantifies is the arm-B/arm-C coupling: over a
pool of 19 one-arm models, obtained without reference to arm C at all, 18 admit
no two-arm completion whatsoever.

## Reproduction and independent checks

* `python3 makepool.py 19 45` → `glue2.one_arm_models(19, cap=45)`, kissat
  `--seed=1..19`: 19/19 models, 90 s.  Their deficiency sets reproduce the
  record's list exactly; the 10 record-dead fingerprints are exactly indices
  {0,1,3,5,6,7,10,11,15,17}, so the 9 pins open at 45 s were
  {2,4,8,9,12,13,14,16,18}.
* `python3 mkpin.py` builds each pin as `enc.build(14,14,all families)` plus
  14·15 cell units then the 91 internal pair-colour units, in `fixB.py`'s order.
  For idx 1 the result is **byte-identical** to the committed cube
  `results/two-arm-interface/fixB_m1.cnf`: sha256
  `02318e02d21cc302706611dfd9b936674b75bd7bd529b189d188fab605c358c7`,
  34846 vars / 114686 clauses — i.e. my pin builder reproduces m8's artefact
  and the pool is seed-deterministic across a different cap (40 vs 45).
* Cross-check against a recorded number: idx 0 refutes at 878 467 conflicts,
  which is exactly the conflict count the record quotes for the same deficiency
  set `{1,4,7,9,10}` — the same deterministic refutation, now certified.
* Only drat-trim's own verdict counts below.  No row is called closed unless
  the proof was written by that run and replayed to `s VERIFIED` in this
  directory (logs in `log/drat_*.txt`).

## The table

| idx | kissat seed | deficiency set | verdict | cap s | wall s | conflicts | proof bytes | proof sha256 | drat-trim | RAT | core/114686 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | {1,4,7,9,10} | **UNSAT** | 70 | 60.3 | 878467 | 95373861 | `a308cea67cb34e87` | **s VERIFIED** | 0 | 6654/114686 |
| 1 | 2 | {0,1,2,13,14} | **UNSAT** | 70 | 6.1 | 234769 | 25231529 | `aa20b3f5f538bfbc` | **s VERIFIED** | 0 | 4403/114686 |
| 2 | 3 | {1,4,8,11,14} | **UNSAT** | 200 | 7.9 | 148477 | 14989250 | `d421f3b93defda70` | **s VERIFIED** | 0 | 4239/114686 |
| 3 | 4 | {0,4,8,9,14} | UNKNOWN | 260 | 260.0 | 2599552 | - | `-` | — | — | — |
| 4 | 5 | {3,4,9,11,13} | **UNSAT** | 200 | 99.8 | 1021230 | 110584441 | `b7a84fc55ebafea5` | **s VERIFIED** | 0 | 7373/114686 |
| 5 | 6 | {0,6,8,12,13} | **UNSAT** | 70 | 28.7 | 671149 | 71548057 | `b46471ba29a2ffe1` | **s VERIFIED** | 0 | 6571/114686 |
| 6 | 7 | {3,8,11,13,14} | **UNSAT** | 70 | 3.9 | 161865 | 17145393 | `ebe3eb35a512e4d5` | **s VERIFIED** | 0 | 4358/114686 |
| 7 | 8 | {8,10,11,12,14} | **UNSAT** | 70 | 28.5 | 597525 | 60385205 | `569c7f581c73391e` | **s VERIFIED** | 0 | 5430/114686 |
| 8 | 9 | {4,5,7,10,12} | **UNSAT** | 200 | 64.3 | 841522 | 95379211 | `c577cb401fb84362` | **s VERIFIED** | 0 | 6300/114686 |
| 9 | 10 | {4,5,9,11,14} | **UNSAT** | 200 | 70.7 | 969766 | 118166379 | `f716646ff43d05e4` | **s VERIFIED** | 0 | 5481/114686 |
| 10 | 11 | {0,4,5,7,10} | **UNSAT** | 70 | 25.2 | 547687 | 57934548 | `b89f1a583576acf0` | **s VERIFIED** | 0 | 5638/114686 |
| 11 | 12 | {4,5,11,13,14} | **UNSAT** | 70 | 48.1 | 895239 | 103840675 | `6854cb2e4193a613` | **s VERIFIED** | 0 | 6576/114686 |
| 12 | 13 | {1,8,10,12,14} | **UNSAT** | 700 | 327.9 | 2767724 | 328188177 | `303072694bb48638` | **s VERIFIED** | 0 | 5747/114686 |
| 13 | 14 | {0,2,6,8,11} | **UNSAT** | 200 | 74.5 | 1055080 | 127624731 | `ca55492f58e8619c` | **s VERIFIED** | 0 | 6461/114686 |
| 14 | 15 | {2,3,5,8,12} | **UNSAT** | 200 | 185.9 | 2230708 | 253502688 | `5f38e5128e637ade` | **s VERIFIED** | 0 | 6397/114686 |
| 15 | 16 | {0,1,2,7,8} | **UNSAT** | 70 | 28.4 | 553516 | 58112285 | `583aae873b9c9496` | **s VERIFIED** | 0 | 4499/114686 |
| 16 | 17 | {8,9,12,13,14} | **UNSAT** | 200 | 53.0 | 1064332 | 117241186 | `26c904fe663ad8ab` | **s VERIFIED** | 0 | 5673/114686 |
| 17 | 18 | {1,5,10,11,12} | **UNSAT** | 70 | 16.5 | 375081 | 39960011 | `a94417f13644df1f` | **s VERIFIED** | 0 | 4440/114686 |
| 18 | 19 | {3,5,7,10,11} | **UNSAT** | 200 | 20.3 | 547140 | 56548620 | `3b9c9182938a5413` | **s VERIFIED** | 0 | 6328/114686 |

`cap` is wall seconds given to `cadical -t`; `wall s` the actual time; the
conflict count is cadical's own; `core/114686` is drat-trim's forward core size.
All 18 UNSAT proofs are pure-RUP cores (0 RAT lemmas in every one).

## Exact commands

```bash
cd .ultramath/smx4t4hl6/m2
python3 makepool.py 19 45                 # pool.json, 19 models, seeds 1..19
python3 mkpin.py                          # out/pin_00.cnf .. out/pin_18.cnf + sha256
python3 driver.py DEADLINE 12:700         # per pin: cadical -t CAP CNF PROOF,
                                          # then drat-trim CNF PROOF
# e.g. the single row for idx 12:
/opt/lean/bin/cadical -t 700 out/pin_12.cnf out/proof_12.drat   # exit 20, 2767724 conflicts
../../../.scratch/satcheck/bin/drat-trim out/pin_12.cnf out/proof_12.drat  # s VERIFIED
```

`driver.py` writes one JSON row per pin to `out/results.jsonl` as soon as the
pin finishes (and gzips the proof when ≤ 200 MB), so a killed run keeps its
evidence.  Solver invocation: `/opt/lean/bin/cadical` 2.1.2; replay:
`.scratch/satcheck/bin/drat-trim` (auto-detects cadical's binary DRAT).

## Honest scope

* Budgets are 70–700 s wall per pin, not the 900–1200 s the direction asked
  for: 9×900 s does not fit a 74-minute swarm window on a 4-core box shared by
  four members.  Every row states the budget it had, and idx 3 is reported
  open at 260 s (2 599 552 conflicts) — a timeout is not a verdict.
* L6 itself at 14+14 is still UNKNOWN (previously measured: kissat 1 999 507
  conflicts / 120 s).  UNSAT of these 19 cubes does not imply UNSAT of L6: the
  19 arm-B models are a sample of the arm-B space, not a cover of it.
* The pool is what it is: one-arm models found in isolation, which the record
  already identified as systematically hostile to the other arm.  18/19 dying
  is evidence about that sample, not about "all arm-B models".
* Storage: all 18 proofs were written and replayed here; the ≤ 25 MB ones are
  kept gzipped, the large ones were deleted after replay, with sha256 and size
  recorded in the table and in `out/results.jsonl`.  No multi-GB file remains.
