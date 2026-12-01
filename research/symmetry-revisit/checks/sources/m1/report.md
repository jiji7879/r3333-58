# D1 — paired matched-transposition lex on closing bare gap-four rows (negative result)

Member m1 of swarm smx54v3b8. Everything here is inside
`.ultramath/smx54v3b8/m1/work/`. No tracked repo file was touched, no row status, no
Ramsey bound.

## Question

On the `(15,15,15,12)` gap-four UUU rows that **close bare**, does the cheapest
corrected disjoint-transposition ("matched") lex symmetry break make kissat close them
faster, or slower?  The bare instance is the trusted physical-units relaxation

    host(58) [134,995 clauses] + units(family, placement) [503 signed units]
    = 135,498 clauses over 6,612 variables (4*C(58,2)), all |lit| <= 6612.

Verified identity: for row `0684ba38…`, this formula is **exactly** the
`|lit| <= 6612` filter of the archived pilot `.scratch/k58par/campaign/gap_four_UUU_442.cnf.gz`
(171,455 clauses): the 135,498-clause multisets are equal (`pairlex.py pilotcheck`), and the
pilot's build note (`results/gap4-2026-11-25/README.md`) says the pilot is
`host + units + charge counters`.  So the baseline is the certified relaxation with the
threshold machinery dropped, not a re-derivation.

## The symmetry actually present

The exact stabilizer of the **signed units** under transpositions on the 58 vertices is
computed combinatorially (`stabilizer`): for all 16 rows it is one cell

    {51,…,57}   (7 vertices, 21 transpositions; the tail of colour class A3 = 46..57),

and nothing else.  The cheapest matching is `(51,52),(53,54),(55,56)` — 3 disjoint
transpositions, generated group of order 8.  Added family: one exact lex constraint
`M(row u) <= M(row v)` per pair (encoder `lex_clauses` from
`.ultramath/smwzxq4fl/m4/work/symmetry_pilot.py`, re-validated here).

Formula inflation per row: **+6,045 clauses (4.46 %)** and **+504 variables (+7.6 %)**;
the lex block is byte-identical across the 16 rows (same sha of the appended lines), since
it mentions only physical edge variables, not the units.

## Why the added family is sound (each obligation, checked)

1. **Explicit permutation and canonicity order.**  q = (51 52), (53 54), (55 56); the rows
   compared are the colour words `(M(u,w))_{w ∉ {u,v}}` in increasing vertex order, with
   integer colours from the one-hot host encoding.
2. **q stabilizes all frozen physical data.**  `stabilizer` re-maps all 503 signed unit
   literals by q and requires set equality (checked per row, per pair).  The host clause set
   is checked separately: its image under each q, computed literal by literal, equals it
   (set equality on 134,995 clauses).  No auxiliary semantics is used, because no auxiliary
   physics is present (the charge counters are dropped).
3. **Strict lex decrease / orbit argument.**  For every model M of the bare formula and
   H = <q1,q2,q3>, some element of the orbit {hM} satisfies all three constraints: take the
   H-orbit element M* minimal in the flat order on edges `(a,b)`, `a<b`, lexicographic.  Let
   q = (u v) be a matched transposition with d = min(u,v), e = max(u,v) and suppose
   `row_d(M*) >_lex row_e(M*)`, i.e. there is a first w0 ∉ {u,v} with M*[d][w0] > M*[e][w0]
   and equality at every smaller coordinate.  By symmetry of the matrix the same equality
   holds at M*[a][d] = M*[a][e] for every a < w0, a ∉ {u,v}; and M*[d][e] is unchanged by q.
   So every edge touching u or v and lexicographically before `(d,w0)` carries equal colours
   on both sides, and at `(d,w0)` the q-image is M*[e][w0] < M*[d][w0]: the first
   flat-order difference between M* and qM* is a decrease.  This needs q's two swapped
   vertices to be disjoint from the other matched pairs, which they are.  Hence the
   flat-order minimum of the orbit satisfies all three constraints, so SAT and UNSAT are
   both preserved: the added family cuts the orbit but never removes a class.  (Nothing here
   depends on 58 or on the colour count.)  The encoding of each comparison is exact with
   existential auxiliaries: exhaustive check over all 256 pairs of two-witness four-colour
   one-hot rows and all 6 auxiliary assignments.
4. **Ordinary strict DRAT.**  Every UNSAT reported below was replayed by
   `.scratch/satcheck/bin/drat-trim <cnf> <proof>` (no `-i`, no `-w`) to `s VERIFIED`:
   **64 of 64** proofs (16 rows × 2 seeds × 2 arms).  Proofs were deleted after replay;
   sha256, byte size, core-clause and lemma counts are kept in `cnf/runs.jsonl`.

Independent semantic controls (`controls/controls.json`, all re-run here):

* encoder exact on 256/256 two-witness pairs (existential aux exhaustive);
* **model retention**: all twelve triangle-free 2-colourings of K5 (R(3,3)=6), matched lex on
  the cell {0..4}: bare SAT, lex SAT, 4 orbits of the 2-transposition group, 4 orbits keep a
  model, 4 of 12 colourings survive;
* **UNSAT + proof pipeline**: K6 with colours 2,3 forbidden and the *full* 15-transposition
  lex → UNSAT, strict DRAT `s VERIFIED` (31 KB proof).

## Paired measurement

16 rows (distinct placements, historical pilot times 3–41 s), 2 seeds, both arms
`kissat 4.0.4 -s --time=120 --seed=S <cnf> proof.drat`, one solver at a time.  **Every run
closed** — no arm hit the 120 s cap, so all 32 pairs are complete-run comparisons, not
capped trajectories.

Per-pair table: `work/pairs.md`.  Aggregates (`work/summary.json`), lex/bare ratios:

| metric | n | geo-mean | median | min | max | lex better | lex worse |
|---|---|---|---|---|---|---|---|
| wall | 32 | 0.989 | 1.033 | 0.529 | 1.490 | 14 | 18 |
| CPU | 31 | 0.995 | 1.017 | 0.530 | 1.441 | 13 | 18 |
| conflicts | 32 | 0.984 | 1.009 | 0.502 | 1.428 | 12 | 20 |
| decisions | 32 | **1.017** | **1.041** | 0.556 | 1.407 | 9 | **23** |
| propagations | 32 | **1.032** | **1.049** | 0.624 | 1.363 | 8 | **24** |
| DRAT core clauses | 32 | 1.013 | (5204 → 5239) | — | — | 13 | 19 |

Per seed: conflicts geo 0.993 (seed 0) / 0.975 (seed 1); decisions 1.018 / 1.017;
propagations 1.034 / 1.030.  The sign of the conflict ratio is not stable across seeds:
row `a5d302b2` is 1.43× (seed 0) and 0.50× (seed 1); row `d0c32fbe` is 0.55× then 1.20×.
Seed-to-seed variation of the *same* bare formula reaches 2.1× (a5d302b2: 360,342 vs
770,608 conflicts), i.e. far larger than the lex effect.

## Verdict

**No improvement, and a small but consistent penalty.**  Matched disjoint-transposition lex
over the only stabilizer present (3 pairs, an 8-fold orbit cut) leaves wall time and conflict
count a wash and makes decisions (+1.7 % geo) and propagations (+3.2 % geo, worse on 24/32
pairs) consistently worse; DRAT core sizes are unchanged (geo 1.01).  On these closing
instances the added 6,045 clauses buy back less than they cost, which is the closing-row
counterpart of the m4 case-7 OPEN finding (matching 1.45× slower) — now measured on
complete runs where proof length and conflict counts are meaningful, and with paired seeds
so the effect is separated from search noise.

Consequences for the campaign: (i) the matched-lex static break is not a route to cheaper
closure of the 13,154 gap-four rows; (ii) any future claim of a static symmetry gain on this
family must be seed-paired, because single-seed ratios here span 0.50–1.43 on the same
formula; (iii) this says nothing about full sb* (D2) or dynamic SMS (D3), and the withdrawn
historical comparator remains withdrawn (`results/hailmary-lex/README.md`).

## Files

* `work/pairlex.py` — encoder, exact stabilizer, matching, build, paired runner, controls,
  `pilotcheck`.
* `work/cnf/receipts.json` — per row: family/placement, units count, exact transpositions,
  cell, matching, and both formula sha256s, variable/clause counts.
* `work/cnf/runs.jsonl` — every run: status, wall, CPU, conflicts, decisions, propagations,
  proof sha256/bytes, full drat-trim output (core clauses, lemmas, RAT lemmas, steps).
* `work/summary.json`, `work/pairs.md`, `work/aggregate.py`, `work/analyze.py`.
* `work/controls/` — control CNFs, `controls.json`.
* `work/cnf/*.cnf` — the 32 formulas (82 MB total).  All 64 DRAT proofs (2.48 GB
  generated in total) were replayed and deleted; no proof files and no multi-GB leftovers
  remain.  Slowest run 23.2 s of a 120 s cap, largest 770,608 conflicts.

## Not claimed

No Ramsey bound or ledger row is advanced: all 16 rows were already known UNSAT and their
bare formulas are re-verified here from scratch.  No full-sb\*, dynamic-SMS, or
placement-quotient claim is made.
