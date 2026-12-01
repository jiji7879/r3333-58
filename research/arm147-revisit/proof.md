Status: **DECIDED SAT on `T^-` at `(14,7)+XT`; `U^-` at `(14,7)` and `T^-` at `(14,8)` remain open.** No frozen row and no Ramsey bound changes. The two-arm UNSAT route at the old `k=7` rung is refuted on `T^-` by a verified model; higher rungs are not decided by that statement.

# Revisit A2: the first formerly undecided rung

Date: 2026-12-01. Swarms: `smx4ztpw5` (three accepted submissions), then
`smx51xxba` for the next rungs. Every reported SAT model in this file was checked
against its complete CNF assignment and against the definitions. The decisive `T` model
passed two independent definition checkers plus the original from-scratch pair-stage solver.

## 1. The decisive countermodel

The exact unpinned baseline is `p cnf 8993 33597`, sha256
`6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d`.
The retained witness is `checks/sources/m3/MODEL_Tminus_14_k7.json`; the raw DIMACS model is
`checks/sources/m3/plain_T_14_7.model`, sha256
`82c2487ea42ae14f19defffc30d18ce9e0ef813454a328f64d76782320d5ab49`.
The decoded witness hash is `65398cd6bad461a929def665f856f27fe7c01620d2906f6a104c9b987f33443c`.

Coordinator verification (`checks/T14_7-sat-verification.log`):

* 8,993 assigned variables, **0 of 33,597 clauses falsified**;
* exact five-zero words and ordinary-part independence;
* full-arm coverage five 4s and ten 5s, short-arm counts at most 5;
* all 210 pair colours present, legal under the inside-arm root-colour ban, and with
  disjoint parts at every template position;
* no monochromatic triple among all 1,330;
* E5, E6, and a separate optional E1/E2/E3 check all pass (E4 is vacuous here);
* the original m4 pair-stage solver independently re-finds a valid pair colouring, 0 failures.

Thus `(14,7)+XT` is **SAT on T**. A complete UNSAT cover of this rung's arm space cannot
exist at any arm-pinning depth. The model is a model of the two-arm projection only: the
third arm `D` and the untruncated tail `C \ C'` are projected out. It supplies neither a
`K_58` colouring nor a countermodel to the full 42-slot three-arm instance.

The new arm's deficiency set is `{0,10,12,13,14}`, the same as the sampled `T_5` arm whose
ordinary words did not complete. This is a concrete reason that coverage profiles and zero
positions miss the obstruction: the extension changes the ordinary letters.

## 2. What was checked about the older ladder evidence

* All 12 `(14,k)` witnesses, `k=1..6` on both templates, passed a new definition-only audit
  (`checks/witness-audit.log`) and a third member-written checker. The first version of the
  coordinator checker failed all known-good controls because of a reversed independence
  predicate; this was fixed before accepting any PASS.
* The separate ladder encoder lacks A1's invalid truncated-arm lower bound. It uses only
  `<=5` on the short arm, and its T `(14,7)` CNF reproduces byte-identically.
* The exact domain `S(B)` was recomputed from all 254,628 T and 254,088 U valid words for
  the T6 and U6 arms: respectively 13,463 and 14,685 words, exactly the stored lists
  (`checks/domain-audit.log`).
* The lex comparator matched direct tuple order on 240 random complete two-word assignments
  (`checks/sort-audit.log`). Sorting is not a universal optimisation: free-arm runs can be
  slower, and sort is unsound if unequal per-slot domains destroy slot symmetry.
* The two small exact-domain continuation certificates were regenerated and replayed to
  `s VERIFIED`, 0 RAT lemmas: T core 45,155 clauses and U core 58,429. These remain exclusions
  of their specific pinned cubes, consistent with the new SAT model being elsewhere.

## 3. The complete profile split, and why it is not enough

The 14-arm has 70 colour-0 incidences. With counts each 4 or 5, exactly five positions are 4,
so its deficiency set is one of `C(15,5)=3003` five-subsets. This partitions every model.
Direct verification of the stored colour-preserving automorphism generators, including group
closure, then canonicalisation of all 3,003 subsets gives:

| template | `|Aut|` | profile orbits | orbit-size census |
| --- | ---: | ---: | ---: |
| T | 2 | **1,527** | 51 fixed + 1,476 of size 2 |
| U | 10 | **327** | 3 fixed + 48 of size 5 + 276 of size 10 |

Every witness's own profile pin gives SAT in calibration. Four U profile-pinned `(14,7)`
instances were UNKNOWN at 180–300 s, so zero classes closed. A `327*300 s` timing is only a
naive extrapolation, not a lower bound or a proof of infeasibility. On T, the new witness
proves that no complete UNSAT can result regardless.

## 4. The load-bearing family is the joint pair colouring

Seven additional stored models satisfy every clause of their own relaxation CNFs, and all
six literal subset inclusions were checked:

* removing `T` alone leaves SAT on both templates;
* removing `XT` alone leaves SAT on both templates;
* the degree/coverage-strengthened T instance without both remains SAT.

Each of those seven decoded 21-word sets independently fails the joint `T+XT` pair-stage
problem. Therefore a rung refutation needs both consistency modules, not only words,
profiles or degree caps. (`RE_U` was not run.) E1 is redundant because every template colour
class has alpha 5. At `k=7`, E4's total floor `k-5=2` is already implied by full-arm coverage
at least 4.

## 5. Additional sound constraint E7

For `c in C'` and `f in {0,2,3}`, at most five `b in B` can have cross colour `f`; and for
`b in B` and `f in {0,1,3}`, at most five `c in C'`. Any such same-colour cross set has only
two remaining colours for its same-arm edges, so `R(3,3)=6` bounds it by five. The new T
model satisfies E7 with maximum exactly 5; all 12 earlier witnesses pass as well. This is an
optional strengthening, not evidence against the witness.

## 6. Remaining gap

* SAT at `k=7` implies SAT at smaller rungs by deletion; it does **not** imply SAT at `k=8`.
  The accurate conclusion is that the old “decisive `k=7`” claim is false, not that all higher
  two-arm projections are SAT. An UNSAT at any higher rung would still close the projection.
* **T at `(14,8)` is undecided** after exact plain CaDiCaL 600 s, Kissat 1200 s and C'-sorted
  400 s (`p cnf 9770 36860`, sha256 `07faa31d…216977`). Separately, all 15 local extensions
  around the T7 witness were rebuilt and DRAT-replayed here: direct addition of an eighth
  short word is impossible, as is changing only one B word while keeping the seven short
  words. Any repair needs at least two B changes or a rebuilt short arm.
* **U at `(14,7)` is undecided.** The verified U6 model has no one-word extension: a rerun
  enumerated 254,088 valid words, reduced them to 5,674 candidates and found 0 whose exact
  21-word pair stage is satisfiable. Seven pin proofs, covering 14,12,11,10,9,8,7 pinned
  B words, were all rebuilt and replayed to `s VERIFIED`, 0 RAT lemmas. Strongest reading:
  no U model with `k >= 7` carries the first seven B words of that known arm. Other B arms
  remain entirely possible.
* A1's scope remains: even a future higher-rung UNSAT on T would reach only the uniform
  children of rows 0–6, with all `some_six` children open; U has no emitted-row reach.

## 7. Files and evidence limits

* `notes.md` entries 1–12: exact individual checks and reproducibility notes.
* `checks/sources/`: member reports and the decisive witness. The final unaccepted m4 report
  contains a stale “no model found” statement finalised concurrently with the accepted T
  witness; it is preserved only as an audit trail and is superseded here.
* Solver logs, raw witness evaluation, definition audits, domain tests and two small DRATs
  are in `checks/` and `work/`. The complete U extension scan is `work/u7extend/out/recheck.log`;
  the seven U pin replays are `work/u7check/`; the fifteen T8 local replays are
  `work/t8check/`. Member reports from both swarms are mirrored under `checks/sources/`.
  Large incomplete CDCL proofs were deleted and never used as evidence. No Lean result was
  developed in this revisit, and no marking-lemma or `some_six` argument was attempted.
