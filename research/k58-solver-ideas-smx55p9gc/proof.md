# Solver-improvement review: checked outcome

**Status: PROVED #2, settling goal #1. Model reading, independent computation, native proof replay, and focused Lean checks passed. This is not a solved parent, a decided T(14,8) instance, a faster solver theorem, or a changed Ramsey bound.**

## Exact checked results

| direction | outcome | explicit boundary |
|---|---|---|
| m1, selective re-pivot | A monochromatic local K4 star has exactly two rainbow pivots. A fresh D3 guard/counter layer preserves physical models in both directions. | Exactly 72 fully coloured K4 counterexamples have no rainbow pivot. No coverage of the 21 former non-rainbow branches and no closure. |
| m4, base-15 D2/D3 | At case 14352, exact base 15 yields D2 outside-union >=4 and rainbow D3 >=9. Both helper Lean theorems compile with only standard axioms. | Root adds no physical literal. There are 29 live candidates; direct activation needs 26 further false inputs (D2) or 21 (D3). Four native trials stay UNKNOWN. |
| m3, four-sender selector | Actual guards force four distinct senders to >=14 incidences each. Q>=13 over 43 slots selects a pair with at least three common outside neighbours. Six exact selector outputs preserve models in both directions. | Case 1500's exact neg40 is unchanged as a prefix. Selected (18,19) branch is UNKNOWN. No old physical propagation and no parent refutation. |
| m5, degree-slack aggregate | Physical root caps give degree 15 for 17 and 14+h for the other three senders. At degree total 57+H, Q>=14+H, encoded as Q+sum(1-h)>=17. No unsupported degree premise. | Every one of the eight h-branches is UP-unrefuted with no new original literal. No PARENT VERDICT and no speed claim. |
| m2, design repair | Retaining the verified seven short-arm words forces at least six B-word replacements. All C(14,5)=2002 native cube refutations pass. | This is exact only within T(14,8) projection with the incumbent short arm. It does not decide T(14,8), does not prove distance six sufficient, and says nothing about U, rows or Ramsey bounds. |

## The best finite certificate

At every one of $\binom{14}{5}=2002$ choices of five B slots, the exact T(14,8) base has 240 positive cell units appended. Nine B words are kept and all seven short-word cells are fixed; the new short slot remains free. Slot relabelling in this encoder preserves the base constraints. A model at replacement distance at most five therefore picks one such cube after padding the changed positions. All cubes are unsatisfiable, so every such model needs distance at least six.

The coordinator independently regenerated the accepted T(14,7) and T(14,8) CNF bases, with the exact SHA identities `6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d` and `07faa31dc347e3b167f8ee4e5a2543df6260afa5ffd5e8988653a9084f216977`. Each base prefix, each physical unit and each core hash was read and matched before replaying **all 2,002 binary cores** to `s VERIFIED`, with zero warning lines. Their total size is **202,216,423 B**. The stated cross-core control instead reports `RUP check failed` and `s NOT VERIFIED`. Audit replay plus these byte/identity checks took 189.095 seconds. See [compact native receipt](checks/m2-radius5-coordinator.json), [review script](checks/m2_radius5_audit.py), and [cross-core log](checks/m2-cross-core-control.log).

The completeness does **not** use the unfinished radius-six run (1,989/3,003). The fully-free-B branch is also still UNKNOWN, not SAT or UNSAT. None of those is silently upgraded by this finite neighbourhood proof.

## What the other computations actually demonstrate

- m1's independent orientation enumeration covers 450 triangle-free K4 colourings; 306 have a non-rainbow star at vertex 0, and exactly 72 without any rainbow pivot. All 27,764 small input/auxiliary counter states pass. No underlying solver speedup is inferred from that finite census.
- m4's 28 small counter families cover all 1,538 inputs; all 469 real-size boundary patterns validate 64 below-threshold UP refutations and 405 canonical extensions. Its exact parent and all sixteen formula files (base + fifteen variants) are hash-consistent. The two base-15 bridge outputs contain only `[propext, Classical.choice, Quot.sound]`.
- m3's recreated neg40 is byte-equal to the archived exact reduction. The encoder-only no-witness counterexample has a valid two-byte `0\n` proof. Its sharp Q=13 incidence model is SAT with all clauses evaluated. Those are **encoder controls**, not parent models or parent proofs.
- m5's exhaustive 1,749,108 counter states and 4,000 aggregate incidence matrices pass, including the boundary six-slot negative control. The negated-aggregate micro proof replays `s VERIFIED`, zero warnings/errors and zero RAT. Its use is deliberately bounded to the stated abstract microhost.

A supplementary coordinator enumeration confirms that naive K5 re-pivoting is not universal either: 17,136 triangle-free three-colourings of K5 contain **36 with no rainbow pivot**. No larger pivot search is being sold as a solution. See [orientation source and log](checks/check_orientation.py).

## Mechanistic conclusion and remaining gaps

The new encodings are sound—not merely consequences of already-UNSAT parents—but they are not yet an operational solver improvement for a remaining parent. They repeatedly leave the plaintext incidence structure unchanged at root: no new original-variable assignment, no reduced 40-literal placement clause, and no early common-support restriction.

The next necessary object is therefore a **physical incidence/common-neighbour decomposition**, particularly the split between the centre-outside slots and outside-D candidates at case 1500. Replacing this with more identical counters, longer timeout panels or naive K5 pivot searches is not supported by the measurements.

The concurrent case-1500 counter portfolio in `results/k58-case1500-counter-portfolio-2026-12-01/` is independently reported to give 8.44% fewer conflicts and 9.08% smaller proof bytes on an already-certified positive branch. That could be combined with a future physical split. Its other residual runs remain OPEN, and this review has not independently replayed its 768,673,216-byte certificate, so no extra closure is inferred from it here.

The accepted Ramsey/campaign status is unchanged. No production parent, frozen encoder, solver flag, global cover, exclusion ID, or campaign ledger was modified by this bounded review. Source data and native evidence remain under `.ultramath/smx55p9gc/`; coordinator replay data remains under `.scratch/review-smx55p9gc/`. Only compact reports, receipt summaries, helper sources and small native logs are committed.
