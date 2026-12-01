# A3 notes

1. A3 concerns two separate actions: the signed-unit stabilizer of a bare physical K58 CNF
   and the proved-free action of shape-555 placement twins. Only the second has an exact
   full placement census (251,444 placements -> 1,120 twin orbits). They must not be
   conflated, and a free placement action alone does not prove one-clause CNF closures.
2. Test infrastructure: `.ultramath/smwzxq4fl/m4/work/symmetry_pilot.py` has the corrected
   bidirectional comparator, stabilizer enumeration and strict tiny controls. Bare rows use
   only variables <=6612 = 4*C(58,2), so the host is fully permutation invariant and only
   the signed units restrict the stabilizer. Augmented parent auxiliaries remain out of scope
   unless a separate invariance argument is produced.
3. Swarm `smx54v3b8`: four directions, paired matching lex, full/compact static lex,
   restricted dynamic SMS, and placement quotients. Positive and negative timings both count
   only when formulas and decisions are independently checked. Deadlines/caps are in the
   swarm task; no result is inferred from a timeout.
4. Coordinator's closing control, row 0684ba38...: physical host+503 signed units,
   `p cnf 6612 135498`, sha256 `b4c5ff12…09bf59d07a`. Kissat refuted in 26 s and
   drat-trim returned `s VERIFIED` in 21.9 s (`work/row0684/`). The signed-unit stabilizer
   has 21 transpositions forming one S7 cell; a disjoint matching was checked on the whole
   physical formula, clause by clause: (51,52),(53,54),(55,56), all invariant
   (`checks/stabilizer0684.log`).
5. Reran `symmetry_pilot.py validate` on the corrected comparator: all 256 row-pair checks,
   3x4096 integer matrices, canonical orbits 276/1216/816 and accepted matrix counts
   331/1376/816 (`checks/static-validation.json`). This is a non-vacuous SAT-preserving
   encoder; performance on actual closing rows remains the open question, not established
   by these semantics tests.
6. Swarm `smx54v3b8` m3/d2 (shape 555 quotient), coordinator reran the full ~68 s
   `run_all.sh` successfully, including exact formula invariance, no-aux-action witness,
   all 1,024 case units and 1,207 placement receipts.
   - Physical part of capped.cnf: 135,966 clauses exactly invariant as a multiset under
     generators of S(TC)xS(TD), also under B1 twins. Case units: 0 violations over 3,136
     own-group generator applications. Sensitivity control (30 31) fails on units+72 clauses,
     so the invariance test is not vacuous.
   - All 1,024 reconstructed C/D choices match count555.jsonl; 36 trivial-group cases,
     1,120 orbits with histogram 960/41/16/6/1. Explicit union-find placements/|T| on seven
     cases matches 1/1/1/1/2/2/3 residual orbits respectively.
   - Auxiliary machinery: thousands of clauses cannot be images under twin swaps, and the
     necessary clause-profile condition R(alpha z)=q(R z) fails for 3,411 TC / 2,995 TD aux
     variables on capped. Direct witness aux 6637 on row.cnf. Hence NO auxiliary variable
     permutation repairs the full formula's symmetry, not merely failure of identity-on-aux.
   Consequence: placement quotient and static lex are sound on the physical formula, but not
   on capped/color-final as shipped; no timing/UNSAT/row closure was claimed. This also
   independently justifies restricting bare-methodology benchmarks to physical formulas.
7. Swarm `smx54v3b8` m2/d3 (restricted orbital branching), independently checked:
   - semantic controls rerun: SAT retention, UNSAT with symmetry, a load-bearing non-invariance
     trap, and a two-model orbit all behave as reported (`work/controls.py`).
   - `check_receipts.py` on 6ff2487f: 2 splits, 23 orbit-word witnesses, 6 distinct
     generators rechecked against units+full host, 0 problems. Coordinator freshly solved and
     replayed all three UNSAT leaves to `s VERIFIED`, including 121,050 conflicts on leaf 3.
   - both bare CNFs rebuilt/solved here: 6ff2487f rc20 in 2.81 s, sha256 d03cea33…e21d79,
     4,511 core clauses, 68 RAT lemmas, `s VERIFIED`; 099c4fec rc20 in 11.82 s,
     sha256 697eaa26…f6745, 5,119 core clauses, 66 RAT lemmas, `s VERIFIED`.
   - paired measurements: 6ff2487f bare 3.61 s / 103,362 conflicts; solve-first 8.55 s /
     222,100; split-first 4.57 s / 121,071. 099c4fec bare 18.10 s / 389,544;
     solve-first 20.17 / 478,564; split-first 19.26 / 386,169. Orbital splitting gives
     no advantage (1.06x..2.37x wall, 0.99x conflict ratio at best). 099c orbital tree
     leaves were not independently replayed by the member and are not called certified.
   - Scope correction: transposition/slot-permutation checks certify the named S7 generating
     subgroup used by the splits, but do not by themselves enumerate every higher-cycle
     element of the full stabilizer. The branching proof needs only the verified subgroup,
     so this does not affect soundness; “exact full stabilizer” is not accepted on the
     present evidence. Two rows do not justify a full-family performance verdict.
8. Swarm `smx54v3b8` m4/d4 (measurement methodology), independently checked:
   directly compared all stored shuffled and literal-shuffled variants to their units CNFs:
   identical clause multisets; both +20% duplicates variants deduplicate to exactly the same
   formulas (`checks/metrology-equivalence-controls.log`). Independently re-ran the 0684ba38
   units formula with seed 0 and a conflict cap: **exactly 536,240 conflicts, 1,338,912
   decisions and 66,344,180 propagations**, identical digit-for-digit to the member's two
   runs, UNSAT; coordinator wall 16.57 s against the member's 48.59 s and 21.23 s,
   reinforcing that wall time tracks load, not semantic work (`checks/metrology-bare-repeat.log`).
   Raw 18-run table inspected: same-file OPEN at 120 s versus UNSAT at 240 s is a host-load
   effect, with counters 278,828 to 389,544. Equivalence-change counter spreads max
   1.480x conflicts, 1.339 decisions, 1.331 propagations and 4.79 wall. Published static
   full sb*'s 4.753 propagation ratio is outside this barrier; 3.010 and 1.450 wall ratios
   are not informative at this environment's noise level. The pooled log-SD 0.134 and
   paired detectability estimate are treated as empirical guidance, not universal Gaussian
   error bars or guaranteed significance thresholds.
   Protocol consequence: use deterministic counters at fixed conflict budgets and completed,
   DRAT-replayed decisions; never compare two OPEN wall-capped runs as a proof-length test.
9. Swarm `smx54v3b8` m1/d1 (paired static matching lex), independently fully verified:
   archived 442 pilot and regenerated host+units have the exact same 135,498-clause multiset.
   Controls rerun: encoder exact 256/256, 4/4 K5 orbits retain models, K6 strict proof
   `s VERIFIED`. The declared orbit-minimum argument for disjoint transpositions is correct.
   Coordinator reran every one of the 64 runs (`work/verify_static_all.py`, two workers,
   860.7 s solving + 623.4 s strict trimming). All 64 CNFs match recorded hashes;
   all 64 fresh solver runs return UNSAT and **exactly reproduce conflicts, decisions and
   propagations**; all 64 regenerated raw DRAT files match the recorded raw hashes; all 64
   independent strict replays return `s VERIFIED`. **Zero unchecked closures.**
   Independently recomputed 32 complete pairs: conflicts geo 0.9838, decisions 1.0174,
   propagations 1.0321, wall 0.9887. Lex is worse on 20/32 conflict ratios, 23/32 decision
   ratios and 24/32 propagation ratios; DRAT core geo 1.013. Formula cost +6,045 clauses
   (+4.46%) and +504 vars for a nominal 8-fold orbit reduction. Same-formula seed spreads
   change ratios from 1.43x to 0.50x, so only paired complete runs justify the verdict:
   no material improvement, with a small consistent decision/propagation penalty. This is
   not a full-sb* or general dynamic-SMS result and does not close/open any new row.
