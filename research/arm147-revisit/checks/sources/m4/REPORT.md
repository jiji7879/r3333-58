# m4 / smx4ztpw5 — D4 countermodel search for (14,7)+XT: report

**Verdict: no model found; the rung is not decided by this direction.** Everything
below is a machine-checked structural fact, a measured negative, or an exact record of
what was run. Nothing here is a claim of UNSAT. Nothing here is a model.

## 0. Baseline re-verified locally

* `cnf/A_T_14_7.cnf` copied byte-identically from `.ultramath/smwrmwgf7/m4/cnf/`:
  sha256 `6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d`,
  `p cnf 8993 33597`, matching the coordinator's figure.
* Rebuilding from my copy of `tools/enc.py` with `enc.build(T,[14,7],xt=True)` gives
  exactly 8993 vars / 33597 clauses, so the baseline CNF is the encoder's base family.
* Both K15 templates re-checked from scratch: 3-colourings of K15, **0 monochromatic
  triangles**, each colour class has **35 edges**, and every colour class has
  independence number **exactly 5** (exhaustive over all 5- and 6-subsets). Hence `E1`
  (`|M_f(x)| <= 5`) is sound and every word has `|M_f| <= 5` for f=1,2,3 summing to 10.

## 1. Facts that constrain the analytic (UNSAT) routes

**F1. Pairwise counting cannot prove |F(B)| <= 6.** T-template word census, 254628
words, by sorted size multiset `(|M1|,|M2|,|M3|)`: `(3,3,4):162306`, `(2,4,4):63504`,
`(2,3,5):25020`, `(1,4,5):3780`, `(0,5,5):18` (only 18 words have a free colour).
Over 300 random word pairs 83.1% are pair-rule compatible (median compatible degree
251/299).

**F2. Explicit counterexample to any pairwise bound.** For the T (14,6) witness
`wit/Tminus_14,6.json`, `|S(B)| = 13463`, and a greedy maximal clique of the
pairwise-compatibility graph inside `S(B)` has **size 62**. So the set of mutually
compatible extension words has size at least 62. Any `|F(B)| <= 6` claim must be about
the no-monochromatic-triangle condition, which is strictly stronger than pairwise
compatibility.

**F3. New sound family E7** (`tools/add_e7.py`, 63 cardinality constraints). Cross-arm
pairs may use all four colours — `enc.py`'s `allowed` removes the arm colour only
*inside* an arm. For `c` in the short arm and `f in {0,2,3}`,
`#{b in B : lambda(b,c)=f} <= 5`: for `b,b'` in that set the triangle `b,b',c` forbids
`lambda(b,b')=f` and `lambda(b,b')!=1` (both in the 14-arm), so the pair colouring on
that set is a 2-colouring of a complete graph with no monochromatic triangle, hence at
most 5 vertices by R(3,3)=6. Symmetrically for `b in B` and `f in {0,1,3}`,
`#{c in C' : lambda(b,c)=f} <= 5`. Colours 1 and 2 on the cross are unbounded. E7 is
not implied by E5/E6 (those are intra-arm) and is consistent with all 12 k<=6
witnesses. **Withdrawn claim:** my earlier guess that the c-side split is forced to a
permutation of (5,5,4) is wrong, for exactly this reason.

**F4. The 14-arm zero-set design is nearly forced.** A design is a 14x15 0/1 matrix
with row sums 5 and column counts ten 5s + five 4s; any such matrix automatically has
the required coverage profile `[4]*5 + [5]*10`, and all 3003 zero-set classes are
non-empty. Fixing a design leaves only the split of each word's ten non-zero positions
into three template-independent parts plus the whole short arm. Measured on T, exact
domains, base families only: **0/80 uniformly random designs are (14,6)-feasible**
(all decided UNSAT in <1 s); **1/300 random 3-row-switch neighbours** of a
(14,6)-feasible witness design are (14,6)-feasible; **12/12 recorded 1-switch
neighbours are (14,6)-SAT**, none decided (14,7) within 150 s.
Also: **0/200 random 7-subsets of S(B) admit a valid pair colouring** for a witness B
(consistent with the coordinator's 19/19), while F2 shows the pairwise graph is dense.

**F5. Unsound combination to avoid.** `SORT` (the lex sort of neighbouring slots
inside an arm) is a valid symmetry break only if permuting those slots is an
automorphism. It is **unsound together with `restrict_slots`**, which gives different
slots different domains. Concretely: a design-restricted (14,7) instance with
`sort=True` was reported UNSAT in 7 conflicts with a 280-byte DRAT, and UNKNOWN at
380 s / 5.09 M conflicts with `sort` removed. The coordinator's baseline is unaffected.
Whole-arm `restrict` (same list for all slots of the arm) remains compatible with sort.

## 2. Runs (all UNKNOWN; one solver at a time; kissat 4.0.4, cadical)

| run | instance | flags | cap | result |
|-----|----------|-------|-----|--------|
| r1 | `cnf/strong2_T_14_7.cnf` base+SORT+E1+E4+E5+E6, 12998 v / 45923 c | `--seed=1` | 280 s | UNKNOWN, 7 359 560 conflicts |
| r2 | `cnf/strong3_T_14_7.cnf` = r1 + E7, 14363 v / 48611 c, sha256 `d0fe15c0…` | `--seed=3` | 250 s | UNKNOWN, 6 583 822 conflicts |
| r3 | same as r2 | `--sat --seed=7` | 235 s | UNKNOWN, 6 526 363 conflicts |
| r4 | `cnf/design113_T_14_7_nosort.cnf` (design fixed, E1+E4+E5+E6+E7) 15207 v / 60734 c | cadical, DRAT | 380 s | UNKNOWN, 5 092 925 conflicts (702 MB partial proof deleted) |
| r5 | `cnf/strong3_U_14_7.cnf` (U template, same families as r2) 14363 v / 48611 c | `--seed=11` | 545 s | UNKNOWN, 14 256 818 conflicts |

Soundness of each strengthening: SORT alone (no per-slot domains) — slot permutation
is an automorphism; E1 — checked here (§0); E4, E5, E6 — coordinator-audited as
implied by the uniform fully-sending branch; E7 — F3. So a SAT answer from any of
r1–r4 would have been a valid model; a UNSAT answer would have needed all of these
plus a replayed DRAT.

Pipeline validation (the reason I trust the runs): pinning the 14 words of the T
(14,6) witness gives SAT in 0.4 s at k=6 and **UNSAT in 54 s at k=7**, reproducing the
known block; pinning those zero sets and giving each slot 2 words stays SAT at k=6.

## 3. Exact remaining gap

The rung `(14,7)+XT` is undecided on both templates. The countermodel route is
exhausted at these caps: four CDCL configurations on max-soundness strengthenings
reached 5.1–14.3 M conflicts in 235–545 s without a verdict, a design-fixed instance
reached 5.1 M conflicts in 380 s, and the coordinator's pinned-7 instance needs 2318 s.
Negative measurements are consistent with UNSAT but are **not** evidence of it: random
sampling over arm-0 word sets (F4) and over 7-subsets of `S(B)` cannot cover the space.

## 4. Files

* `tools/` — the coordinator's `enc.py pairsearch.py check.py fresh.py genfree.py
  sweep.py`, plus mine: `add_e7.py` (E7 post-pass), `cyc.py` (cyclic-design probe),
  `designs.py` (random design sampler), `walk.py`, `rigid.py` (design neighbourhood
  measurements).
* `wit/` — copies of the 12 k<=6 witnesses used for the consistency checks.
* `cnf/` — `A_T_14_7.cnf` (baseline copy), `strong2_T_14_7.cnf`,
  `strong3_T_14_7.cnf`, `strong3_U_14_7.cnf`, `cyc_T_0.cnf`,
  `design113_T_14_7.cnf`, `design113_T_14_7_nosort.cnf`.
* `log/` — `r1_strong2_T.log`, `r2_strong3_T.log`, `r3_strong3_T_sat.log`,
  `design113*.log`, `cyc_T_0.log`.
* `out/` — `design113_rows.json` and 12 (14,6)-feasible single-switch design
  neighbours `rigid_open_T_*.json`; `start_design_T.json` is the witness design.
* `out/M_T.npy`, `out/type_T.npy` — T word pool masks and size types.
* `out/REPORT_v1.md` — superseded earlier draft.
