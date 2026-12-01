# Baseline metrology for the gap-four `(15,15,15,12)` closing rows (member m4, direction d4)

Question: the campaign's rule is that symmetry breaking is judged on sound constraints and
time-to-UNSAT on instances that actually close. This is the missing half of that rule: what
measurement noise does the closing test bed itself carry, and therefore which published
ratios are evidence and which are not.

Formula (the campaign's trusted pipeline, unchanged):
`python3 tools/pb/balance.py ROWID out.cnf --dense`, then keep exactly the clauses whose
literals all satisfy `|lit| <= 6612` (host(58) + 503 signed units). All three rows give
`p cnf 24750 135498`, 2,580,669 bytes — identical size, different content. CNF hashes in
`work/cnfs.tsv`. Solver: `.scratch/satcheck/bin/kissat` 4.0.4. Checks:
`.scratch/satcheck/bin/drat-trim CNF DRAT` with **no** options (`-i`/`-w` never used), i.e.
backward strict mode; every replay below printed `s VERIFIED`.

## 1. Verified bare baseline (seed 0, closed, strict DRAT)

| row (units CNF) | status | conflicts | decisions | propagations | proof bytes | drat-trim |
|---|---:|---:|---:|---:|---:|---|
| `0684ba38…f01` | UNSAT | 536,240 | 1,338,912 | 66,344,180 | 47,666,743 | **s VERIFIED** |
| `099c4fec…251` | UNSAT | 389,544 | 998,538 | 48,265,464 | — (see 3) | — |
| `ee712609…54d` | UNSAT | 334,069 | 866,013 | 39,387,248 | not retained | closed |

These three are the paired bare reference any arm can use; the counters are load-free
(see 2), so re-running bare under a different machine load cannot change them.

## 2. Wall clock is not a measurement on this VM; counters are

Same file, same seed, same binary, byte-identical counters, re-run minutes later:

* `0684ba38`: 536,240 conflicts in **48.59 s** vs **21.23 s** (2.29x).
* `099c4fec` (isomorph of 3): 383,517 conflicts in **24.78 s** vs **12.39 s** (2.00x).

So kissat's counters are deterministic in (formula, seed) — identical to the digit — while
throughput on the shared 4-core VM drifts by ≥2x within one session and by up to 8.9x
(3). Wall-clock ratios below ~4-5x on a single run therefore carry no information.

## 3. A verdict flips with zero semantic change

`099c4fec` bare units CNF, seed 0, **identical file**:

* `--time=120`: **OPEN** (rc 0) at 120.03 s having done 278,828 conflicts;
* `--time=240`: **UNSAT** at 389,544 conflicts in **18.94 s**.

Throughput 2,323 vs 20,567 conflicts/s = **8.85x**. The 120 s "OPEN" is the same instance
that closes in 18.9 s; nothing about it changed but the host load. Further, on
`0684ba38` the same file at **seed 1** is OPEN at 120 s after 385,677 conflicts while
seed 0 closes at 536,240. Any design that counts OPEN-vs-OPEN at a wall cap is therefore
measuring the machine, not the encoding — the exact error the campaign set out to remove.

## 4. Equivalence-class noise floor (what a null result looks like)

Perturbations that leave the formula's semantics *identical* (`work/variants.py`,
`work/dup.py`): clause-order permutation; literal-order permutation inside clauses; a
random bijection of all variable indices (exact isomorphism); and 20% duplicated clauses
(+27,099 inert clauses, i.e. what "formula inflation" costs before any symmetry content).

| row | conflict spread | decision spread | propagation spread | **wall spread** |
|---|---:|---:|---:|---:|
| `0684ba38` (n=6) | 1.145x | 1.134x | 1.146x | **4.67x** |
| `099c4fec` (n=4) | 1.122x | 1.112x | 1.124x | **4.79x** |
| `ee712609` (n=5) | **1.480x** | 1.339x | 1.331x | **1.61x** |

Pooled SD of log conflict-ratio over the equivalence class: **0.134** (n=12), so a paired
arm-vs-bare design at n=16 has a 2-sigma detectable ratio of **1.069** in conflict counts —
counters are a *sensitive* metric — while the same design on wall clock cannot detect
anything below ~2x. Note also that 20% inert clause padding *lowered* conflicts by 6-10%
on both rows tested: formula inflation is not even monotone in the harmful direction, so
"arm has more clauses, so it is slower" is not a valid inference either.

## 5. Reading the published numbers against this floor

From `results/duggan-paper-2026-11-28/symmetry/work/duggan-symmetry-assessment.md`
(case 7, 200,000-conflict cap, all arms OPEN):

* full partition `sb*`: **propagation ratio 4.753** — outside the 1.15-1.33x
  equivalence-class spread, and propagations are deterministic. This one is a real effect:
  the static full encoding does have a propagation-cost barrier on that row.
* full `sb*`: wall ratio **3.010**, corrected matching wall ratio **1.450** (bare 4.239 s,
  arm 6.215 s, delta 1.8 s). Both are *inside* the 1.61-4.79x wall spread measured here on
  semantically identical formulas, and the 1.45x arm differs by ~2 s on a machine whose
  throughput moved 8.85x during this session. Neither is evidence.

## 6. Concrete protocol consequences

1. Compare **conflict / decision / propagation counters at a fixed `--conflicts=` budget**,
   never a wall cap: the counter budget is reproducible, the wall budget is not.
   `kissat --conflicts=N` is deterministic; `kissat --time=T` is a random conflict budget.
2. Publish the equivalence-class null band next to any ratio: ×1.48 counters, ×4.8 wall.
   A 1.45x counter ratio is at the edge of it; a 3.0x counter ratio is outside it.
3. A verdict may be counted only from a completed run whose proof replays to `s VERIFIED`;
   an OPEN at a wall cap is a fact about the machine and must never enter a ratio.
4. Seed must be fixed and reported, and seed choice is itself a source of verdict flips
   (§3), so a single-seed OPEN/UNSAT statement about a cap is not a statement about the
   instance unless it is reproduced at a completed larger cap.

No symmetry arm, no Ramsey bound and no ledger row is claimed here; this is measurement
methodology only.
