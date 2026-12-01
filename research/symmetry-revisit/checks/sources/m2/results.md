# D3 — restricted dynamic SMS (orbital branching) on closing bare gap-four rows

Member m2, swarm smx54v3b8.  Everything below is regenerated and replayed here;
nothing is inherited from a receipt.

## 1. The exact signed-unit stabilizer (new, decisive)

`work/ksym.py` builds the **bare** instance of a row exactly as the trusted
physical-units filter does: `gluing.host(58)` (134,995 clauses) plus
`gluing.units(family, placement)` (503 signed unit clauses) = 135,498 clauses on
6,612 variables.  It then searches **all 1,653 vertex transpositions x all 24
slot permutations** (39,672 candidates) and keeps only those that preserve the
signed unit literal set *and* the full host clause set.

For both measured rows — `6ff2487f...` (placement [2,5,0]) and `099c4fec...`
(placement [4,3,0]), both profile (15,15,15,12), kinds UUU- — exactly **21**
candidates survive, and they are exactly the 21 transpositions of

    S_7 on the seven unmarked vertices {51,...,57} of the 12-vertex block.

No slot-permuting element survives: every one of the 23 non-identity slot
permutations fails on the units for every vertex transposition.  The "raw host
is permutation invariant" group S_58 is therefore wrong by 58!/7! here, and a
lex/SMS encoder that uses vertex permutations outside this S_7 is unsound on
these rows.  Verified group order 5,040; the search costs 34-37 s per row
(offline, one-off).

## 2. The directed method (dynamic, not static lex)

`work/orbital.py` — Ostrowski-style orbital branching.  A node is a cube.  Its
stabilizer is the *subset* of verified generators that fix the cube pointwise;
that subset generates a subgroup of the pointwise stabilizer, hence of Aut(F).
Take the largest orbit O of that subgroup on the free variables (union-find over
the generator actions), let x = min O, and split

    A: cube + [x]                      B: cube + [-u for u in O]

Soundness: any model beta of F extending the cube either falsifies some u in O
(child B) or has beta(u)=1 for some u, and then the witness g of the orbit maps
beta to a model with g(beta)(x)=1 that still extends the cube (child A).  So
both children UNSAT => no model extends the cube.  **No canonicity is ever
claimed**, no representative is called canonical, and no clause is added.

`work/bench.py` measures the paired arms with `--time` caps and records kissat's
conflicts/decisions/propagations.

## 3. Semantic controls (`work/controls.py`, brute-forced)

* C1 SAT retention: models of the tiny CNF = 4 by brute force; driver verdicts
  [SPLIT, SAT, SAT] and every returned model satisfies the CNF.
* C2 UNSAT with a verified symmetry: brute models = 0; split on orbit [1,2],
  both children UNSAT.
* C3 non-invariance trap (load-bearing): CNF [[2],[-1]] has one model by brute
  force; swap(1,2) is **not** an automorphism and the checker rejects it, while
  the same driver run *with* the unverified swap reports UNSAT
  ([SPLIT, UNSAT, UNSAT]).  This is exactly why the invariance check cannot be
  skipped.
* C4 two-model orbit: brute models = 2; verdicts [SPLIT, SAT, UNSAT] — the
  all-false branch loses nothing that child A does not recover.

## 4. Measured comparison (bare vs orbital, one solver at a time)

| row | arm | verdict | wall s | conflicts | decisions | propagations | nodes |
|---|---|---|---|---|---|---|---|
| 6ff2487f | bare | UNSAT | 3.61 | 103,362 | 306,609 | 14,735,128 | 1 |
| 6ff2487f | orbital, solve-first (2 s slices) | UNSAT | 8.55 (2.37x) | 222,100 (2.15x) | 690,591 | 33,947,805 | 5 |
| 6ff2487f | orbital, split-first | UNSAT | 4.57 (1.27x) | 121,071 (1.17x) | 346,153 | 17,126,207 | 5 |
| 099c4fec | bare | UNSAT | 18.10 | 389,544 | 998,538 | 48,265,464 | 1 |
| 099c4fec | orbital, solve-first | UNSAT | 20.17 (1.11x) | 478,564 (1.23x) | 1,287,514 | 63,673,491 | 5 |
| 099c4fec | orbital, split-first | UNSAT | 19.26 (1.06x) | 386,169 (0.99x) | 975,491 | 48,128,823 | 5 |

Split orbits: 21 variables at the root (the pairs {51..57} x slot 3 with the
root vertex), then 2.  Bare CNF sha256: 6ff2487f = d03cea33a0d4f665...,
099c4fec = 697eaa265eaf677f....

**Verdict: no advantage.**  The split is sound and does prune (child B of the
root buys a 21-literal restriction), but on these rows the two extra kissat
builds and the lost root search cost more than the restriction saves: 1.06x to
2.37x slower in wall time, 0.99x to 2.15x in conflicts.  The most favourable
reading is row 099c4fec split-first, and it is a wash, not a win.

## 5. Proofs actually replayed here

* 6ff2487f bare: fresh DRAT, 9,310,643 B, sha 030dbeb7ed424e0f..., strict
  `drat-trim CNF DRAT -c` -> `s VERIFIED`.
* 099c4fec bare: fresh DRAT, 34,955,537 B, sha 70c913f35dbe5c8d..., `s VERIFIED`.
* 6ff2487f split-first tree: all three UNSAT leaves rebuilt as CNF+cube, fresh
  DRAT each (7,163 B / 10,567,953 B / 817,363 B), all `s VERIFIED`
  (`work/r6ff2487f.split_first.receipts.check.json`).
* 099c4fec orbital trees: per-leaf solver verdicts UNSAT, **leaf DRAT not
  replayed** (time box); those two trees are reported as solver-verified only.

## 6. Receipt stream (regenerable / re-checkable)

`work/orbital.py` writes one JSON line per split: cube, stabilizer generator
names, orbit, chosen x, and a **word witness** for every orbit member (the
single-generator witness does not exist in general; a product does).
`work/check_receipts.py ROW GENS.json RECEIPTS.jsonl [LEAVES.json]` rebuilds the
bare formula, re-verifies every distinct generator against the unit literal set
and the whole host clause set, composes every witness word and checks it maps x
to its member, and re-checks every factor fixes the cube pointwise.  On
6ff2487f split-first: receipts=2, witnesses=23, generators verified=6,
problems=0 — plus the three leaf replays above.

## 7. Limits of the claim

Two rows, one profile, one placement each.  The group is S_7 (order 5,040), the
orbits are small (21 and 2), and no claim is made for other rows, for the capped
or pentagon families, or for a production rollout.  This is a soundness-verified
dynamic prototype with a measured negative result, not a symmetry-breaking win.
