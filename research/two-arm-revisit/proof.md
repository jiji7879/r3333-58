Status: **NOT YET** — the exact two-arm instance `L6` remains undecided at 14+14 on both
`T^-` and `U^-`. What is settled is a certified 19-of-19 isolated-arm sample, a certified
441-design sample, the encoder's soundness at 14+14, a newly found truncation defect, and
the exact (small) ledger reach of any future `L6` refutation.

# Revisit A1: the exact two-arm level

Date: 2026-12-01. Repository HEAD at the start: `8040e78`.
Swarm: `smx4t4hl6` (four accepted, individually scoped submissions). Every certificate
below was rebuilt or replayed independently by the coordinator with strict `drat-trim`
(no `-i` or `-w`). A timeout is never treated as a verdict.

## 1. The withdrawn “dead” verdict

The old `14+14` SAT witness belongs to the pair level with arm triangles but **without**
cross-arm triangle-freeness, and it violates the exact coverage law once. The object
heredity delivers, `L6`, includes both `armT` and `crossT` and the law
`s_B(a)+s_C(a) in {9,10}`. Hence the record was right to withdraw “the two-arm level is
SAT, that route is dead”; it was not right to leave the 45-second pins or `U^-` untouched.

## 2. What is now certified

| statement | evidence independently checked here |
| --- | --- |
| `L6` at 14+14 on `T^-` is a genuine relaxation of the uniform fully-sending branch | independent encoder: 55,776 literal clauses and 202 cardinality bounds identical; all 7 gadget shapes exact in both directions; mixture bound calibrated on all 15 artifacts |
| all **19/19** deterministic isolated one-arm-B models on `T^-` fail to extend to `L6` | all CNFs rebuilt; 8 retained + 10 regenerated proofs for the first 18; idx 3 solved separately; all 19 replays `s VERIFIED`, all 0 RAT lemmas |
| all **441/441** sampled legal two-arm designs admit no `L6` model | every cube regenerated from its logged design, every CNF hash matched, every fresh proof replayed: `s VERIFIED`, 0 RAT lemmas |
| `L3@U^-` is SAT | 0 falsified clauses out of 104,557; two checkers agree that only omitted `armT`/`crossT` fail (98/268) |
| one pinned `U^-` arm-B model fails to extend | CNF shown to be `L6@U^-` + exactly 301 pin units; retained 223,173,519-byte proof replayed: 6,367 core clauses, 0 RAT lemmas |

The 19-pin pool is the deterministic Kissat-seeds-1..19 pool. Eighteen CNF/proof pairs
also match the member's logged hashes exactly. For idx **3** the fresh
refutation used **3,031,205 conflicts / 346.3 s**, then verified in **301.4 s** with
**5,727 core clauses**; its proof was deleted after replay and no proof hash was recorded.
All other non-retained proof hashes from that run match the member's recorded raw hashes.

The design sample is 361 models of `L2`, the verified `L3` witness design, 4 random legal
designs and 75 margin-preserving perturbations: 441 distinct designs, none a cover of the
design space. Full details are in `work/d3check/verify.jsonl`.

## 3. The two durable corrections

### 3.1 Truncated two-arm instances were over-constrained

For a projection with full arm `B` and a `k`-subset `C'` of `C`, a genuine branch object
satisfies only

```
s_B + s_C' >= 14 - 5 - (14-k) = k - 5,
s_C'       >= k - 10.
```

But `enc.py` lines 132–147 emit `at_least(4)` on every arm of size at least 4. For `k < 14`
this is stronger than the true projection. Therefore an **UNSAT obtained from that encoder
at `(nB,nC) != (14,14)` proves nothing about the branch**. SAT there still gives a model
of the true weaker projection. `C1sum` is correctly restricted to 14+14, and all results
accepted here are at 14+14, so none is invalidated.

This warning must be carried into revisit item A2: the separate `(14,k)` ladder encoder
needs its own audit before any further compute.

### 3.2 Ledger reach

Re-derived from the frozen 381-row ledger and consistent with the previously accepted
`obligations.md` reach proof:

* `L6@T^-` UNSAT would close the **uniform child of exactly rows 0–6** (7 rows);
* `L6@U^-` UNSAT would close **0 emitted rows**; “73/381” is a stratum size, not a reach;
* all `some_six` children remain open either way.

## 4. What remains open

* `L6` itself at 14+14 on `T^-`: undecided. Old best measurement 1,999,507 conflicts/120 s.
* `L6` at 14+14 on `U^-`: undecided after 25,297,108 conflicts/1076.6 s CPU.
* Consequently rows 0–6's uniform children and every `some_six` child stay open.
* No bound moved: `51 <= R_4(3) <= 62` in this repository's accepted record; no
  triangle-free four-colouring of `K_51` and no proof of `R_4(3) <= 58` is claimed.

The strong experimental conclusion is not “UNSAT is near”. It is that fixing a design makes
refutation preprocessing-cheap (441/441), while the solver left to search the design
dimension does not decide the instance. Any next attack must cover or structurally control
that dimension rather than draw more isolated models or lengthen direct CDCL timeouts.

## 5. Evidence and reproduction

* `notes.md` entries 5–11: checks, corrections and exact measurements.
* `work/verify_d1.py`, `work/verify_idx3.py`: the 19 arm-B cubes and strict replays;
  per-pin verdicts and checker logs in `work/d1check/`.
* `work/verify_d3.py`: all 441 design cubes; `work/d3check/verify.jsonl`.
* `work/verify_d2_pin.py`: the pinned `U^-` clause reconstruction and proof replay;
  `work/d2check/`.
* `work/base/`: copy of the original encoder/checkers and the baseline `fixB_m1` replay log.
* Source reports, design logs, pin pools and audit scripts are mirrored under
  `checks/sources/`; their original locations are `.ultramath/smx4t4hl6/{m1,m2,m3,m4}/`.

The large DRAT files are deliberately not committed. The retained member files remain in
`.ultramath/smx4t4hl6/`; deleted ones are deterministically regenerable from the recorded
CNFs and commands. No incomplete proof is used as evidence.

## 6. Checks skipped or limited

* Soundness of the two 28-literal cardinality gadgets uses exhaustive completeness,
  3,000 random violating assignments and a general propagation argument, not exhaustive
  enumeration of all violating assignments.
* The Lean development itself was not rebuilt in this revisit; previously integrated
  kernel theorems were read, and the hand arithmetic was independently re-derived.
* `K58.Classified 15` was not reproved; the two template representatives, their
  non-isomorphism, automorphism orders and word censuses were checked computationally.
* No `some_six` plan was attempted.
