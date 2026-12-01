# B notes

1. Several candidates do not belong on a generic host+units BARE row: the 116-cell pattern
   cut and independent-set selector encoding require the 42-slot uniform-branch object.
   Use the same fully pinned fourteen-B-word cube on that object for like-for-like closed
   counterparts. The pinned refutation certifies the base family; every strengthening used
   must have its extension proof stated. Degree caps use physical UUU formulas whose bare
   proofs/counters were fully reproduced in A3.
2. Static lex is answered in A3: 32 complete seed pairs and all 64 exact proof replays.
   RoundingSat/direct PB and maximal-colour normal form are separate backend/model-transform
   questions, not ordinary added-clause strength tests; their untested pieces must be
   named explicitly rather than inherited as settled no-speedup verdicts.
3. SBVA 2 on the closing 0684ba38 bare CNF: output file has the same 6,612 variables and
   identical 135,498-clause multiset as input, with only file metadata/ordering differing
   (`checks/sbva0684.log`). Therefore no clause reduction exists on this formula; the old
   applicability verdict holds structurally, not just because two searches stayed OPEN.
4. Compact all-colour degree cap on eight UUU closing rows: kmtotalizer 57-at-most-16
   control gives 15/16 SAT and 17 UNSAT as required. Every capped arm completed UNSAT and
   was independently replayed (`work/degreecaps/`): +136,880 clauses and +48,488
   auxiliary variables vs bare (55,100 total variables). Aggregate cap/bare geo: conflicts 1.139,
   decisions 1.581, propagations 1.625, DRAT bytes 1.389, wall 1.162. One row (d0c32fbe)
   improves sharply to 0.588 conflicts and 0.827 decisions and 0.539 raw proof bytes;
   every row's propagations rise, so no universal "degree caps are useless" nor a general
   deployment recommendation follows. All eight proofs are independently certified.
5. The same fully pinned 42-slot base was independently reconstructed from retained
   `results/hailmary-3/source.wit` by inverting the stated Lean-to-file point map; every B
   word has 5 zeros and valid independent parts. Base: `p cnf 45381 179528`, sha
   `fb0f619e…f11d`, UNSAT at 620,924 conflicts / 2,078,545 decisions / 43,469,811
   propagations, core 7,271 and 2,009 RAT lemmas (exactly the historical certificate
   counts), strict replay `s VERIFIED`. Hall: +220,912 clauses exactly, UNSAT at 648,934 /
   2,293,500 / 41,175,917, proof 54.10 MB vs 52.11 MB, core 6,056. Independent-set
   selectors: final formula 85,197 vars / 340,304 clauses, UNSAT at **1,012,054** conflicts /
   3,112,309 decisions / 68,389,788 propagations, proof 88.47 MB, core 11,096, 3,257 RAT.
   First 1,000,000-conflict cap stopped at UNKNOWN and was discarded, not used as inertness
   evidence; raising the cap completed it in 16.8 s and replayed the 88 MB proof. Hence Hall
   costs 1.045x conflicts and 1.103x decisions with 0.948x propagations (mixed, no practical
   gain); selectors cost 1.630x conflicts, 1.496x decisions, 1.573x propagations and a
   1.697x proof — a real completed-run penalty, not an OPEN-vs-OPEN artefact.
6. Scope of items not decided by this revisit:
   - RoundingSat's old OPB attempt (both runs UNKNOWN) made per-edge equalities native but
     translated every ticket/counter CNF clause independently. The direct-reified native
     PB experiment is still untested and needs its own certificate pipeline (VeriPB/CakePB,
     not DRAT). The earlier throughput is a backlight, not a general PB impossibility result.
   - The full/pinned maximal-colour normal form's old arms both stopped at 1M conflicts, so
     they decide neither performance nor satisfiability. The accepted configurable-normal
     form Lean theorem is an existential equisatisfiability result, not full/pinned MCF nor
     an exact-row DIMACS bridge or performance theorem. No new positive or negative MCF
     performance verdict is issued here.
   - The cheap-clause caveat survives: mixed Hall effects and the 0.588x degree-cap case
     warn against a blanket "all implied clauses hurt" reading, even though aggregate
     measurements favour the bare engines on these test beds.
