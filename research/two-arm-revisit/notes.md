# A1 notes

1. Status at start (2026-12-01, repo HEAD 8040e78): `L6` at `14+14`, `T^-`, is UNKNOWN.
   `L3` (no triangle modules) is SAT with verified witness `results/two-arm-interface/rung3.wit`.
   One pinned cube `fixB_m1` is certified UNSAT (DRAT replayed). Of 19 one-arm-B models,
   10 provably do not extend, 9 were open at 45 s, 0 extend. `U^-` never run.
2. The encoder `.ultramath/smwrmwgf7/m8/tools/enc.py` hardcodes `twisted=True`; `U^-`
   requires a template parameter plus independent re-verification of the encoder.
3. Solvers: `/opt/lean/bin/cadical` (2.1.2, `-t SEC`, exit 20 UNSAT, writes DRAT when given
   a proof path), `.scratch/satcheck/bin/kissat` (4.0.4), `.scratch/satcheck/bin/drat-trim`.
4. What counts as done: a decision of `L6` on either template with the evidence above,
   or an explicit open list with exact budgets. Never convert a timeout into a closure.
5. Coordinator baseline, re-established 2026-12-01 at HEAD 8040e78:
   - `enc.py --selftest` (copy in `work/base/`): cardinality selftest OK.
   - `verify.py cnf results/two-arm-interface/fixB_m1.cnf`: base rebuild 114,385 clauses
     identical, 301 pin units, header `p cnf 34846 114686` — OK.
   - `verify.py witness rung3.wit`: 28 words, 378 pairs, failures exactly
     {in-arm triangle 107, cross-arm triangle 242}, 0 unexpected — OK (so `L3` is SAT).
   - Re-ran CaDiCaL 2.1.2 on `fixB_m1.cnf`: exit 20 (UNSAT). CNF sha256
     `02318e02d21cc302706611dfd9b936674b75bd7bd529b189d188fab605c358c7`;
     fresh DRAT `work/base/proofs/fixB_m1.drat` (25,231,529 bytes).
   - `.scratch/satcheck/bin/drat-trim` replay: `s VERIFIED`, 4,403 of 114,686 clauses in core,
     122,287 of 357,178 lemmas in core, 4,793,240 resolution steps, 0 RAT lemmas,
     15.866 s. (The record's "479,324 resolution steps" differs by a factor of ten from this
     replay; core count and RAT count agree exactly. Not material to the verdict.)
6. Swarm `smx4t4hl6` m4/d2 (D4 audit), re-run by the coordinator:
   - `audit/diffenc.py` re-run: 55,776 literal clauses identical as multisets, 0 mismatches;
     202 cardinality bounds identical; 7 gadget shapes. `audit/cardaudit.py` re-run: all 7
     shapes exact in both directions (exhaustive soundness except the two 28-literal shapes,
     which use 3,000 random violating sets plus a general propagation lemma). 12 s.
   - `audit/covlaw.py` re-run: mixture <=5 calibrated on all 15 artifacts (max exactly 5),
     count identities and truncation table as reported.
   - CORRECTION (verified against `enc.py` lines 132-147 and by hand): for an `(nB=14,nC=k)`
     projection with `C'` a k-subset of `C`, the valid bounds are
     `s_B+s_C' >= 14-5-(14-k) = k-5` and `s_C' >= k-10`, NOT `14-min(5,k)`. But `enc.py`
     emits `at_least(4)` on every arm of size >= 4 (`lo = max(0,4) if size >= 4 else 0`),
     which for k<14 is stronger than the truth. Therefore any `enc.py` run at
     `(nB,nC) != (14,14)` is NOT a relaxation of the branch: its UNSAT proves nothing about
     the branch, its SAT still yields a model of the true (weaker) projection.
     `C1sum` is correctly guarded to 14+14. The certified `fixB_m1` cube is at 14+14 and is
     unaffected; so are the D1 pins and the D2 target.
   - SCOPE (agrees with the previously accepted `.ultramath/smwrmwgf7/m11/w/obligations.md`
     section 5, re-derived here from the frozen ledger): `L6` UNSAT on `T^-` closes the
     uniform child of exactly 7 of the 381 rows (rows 0-6, charge 15, marked class 15);
     on `U^-` it closes 0 rows. "U^- = 73/381" is a stratum size, not a reach. Both
     templates are still needed for the branch *statement*; no emitted obligation needs `U^-`.
     The some-six children are untouched either way.
   - CONSEQUENCE FOR A2 (to check before any spend): the `(14,k)` ladder must not carry
     `at_least(4)` on the truncated arm. The §51 instances came from a different encoder
     (`.ultramath/smwrmwgf7/m4/ladder.py`), which needs its own audit for the same defect.
7. Swarm `smx4t4hl6` m3/d3 (D3 design-cubed exclusion), independently re-proved here:
   `work/verify_d3.py` regenerated ALL 441 design cubes from the logged designs alone
   (encoder `enc.build(14,14,ALL_FAM,design,None)`, already audited in #4), compared hashes,
   solved each fresh with CaDiCaL `-t 60` and replayed each fresh proof with drat-trim
   (no `-i`/`-w`). Result: 441/441 legal designs, 441/441 CNF sha256 match the member logs,
   441/441 exit 20 UNSAT, 441/441 `s VERIFIED`, 441/441 `0 RAT lemmas`, every cube
   `p cnf 7546 64456`, core sizes 64..182 clauses. Log: `work/d3check/verify.jsonl`.
   So: none of these 441 legal designs admits an L6 model; in particular none of the 362
   sampled genuine L2/L3 two-arm models extends to L6. NOT an UNSAT of L6 (no design cover).
   File-hygiene defect found here: the five perturbation batches reused tags b7_0..b7_14, so
   60 of the 75 logged perturbation proofs were overwritten on disk; only 380 proof files
   survive for 441 claims. The independent regeneration above recovers every verdict.
   m3's report section 3 also repeats the withdrawn truncation caveat `14-min(5,k)`;
   entry #6 supersedes it (its own cubes are all 14+14 and are unaffected).
8. Swarm `smx4t4hl6` m1/d1 (the U^- template), checked here:
   - `cnf/L6_T.cnf` sha256 `3c266dc0…e28fd2` (identical to the audited T^- L6), `L6_U.cnf`
     `995e1219…8f3026`; the two files differ in exactly 336 lines, all G3_I_part, so the
     `--template T|U` port changes only the 12 swapped template pairs x 28 slots.
   - `wit/L3_U.wit`: m1's from-scratch evaluator reports 0 of 104,557 clauses falsified;
     m8's `model.check_two_arm` (a second checker) reports exactly 98 in-arm + 268 cross-arm
     failures and nothing else. L3@U^- is SAT (kissat 30,340 conflicts), as expected.
   - `fixB_U.cnf`: verified line by line as the L6@U encoder output plus exactly the 301 pin
     units reconstructed from `fixB_U.pin.json` (`work/verify_d2_pin.py`).
   - The member's retained proof was decompressed and replayed by the coordinator with strict
     drat-trim: raw 223,173,519 bytes, sha256 `a05eefd1…9249` (matches), `s VERIFIED`,
     6,367 of 114,686 clauses in core, 47,926,725 resolution steps, 0 RAT lemmas, 172.3 s.
     So this particular U^- arm-B model does not extend; a restriction, not an L6 verdict.
   - L4/L5/L6@U^- remain UNKNOWN (budgets only; L6 25,297,108 conflicts / 1076.6 s CPU).
     The deleted 7.9 GB incomplete proof is correctly treated as certifying nothing.
   - Correction to m1's section 6: by #4 an L6@U^- UNSAT closes 0 emitted ledger rows; the 73
     is the U--- stratum size. The U^- measurement still settles the previously untouched
     template and shows the same armT wall.
9. Swarm `smx4t4hl6` m2/d4 (the 19 arm-B pins), all 18 claimed closures verified here:
   `work/verify_d1.py` rebuilt every CNF from `out/pool.json` and the audited encoder,
   replayed the 8 retained proofs, and regenerated the 10 deleted proofs with CaDiCaL at
   up to 700 s before strict drat-trim replay. All 18 rebuilt CNFs match both the member's
   files and its logged sha256; ALL 18 proof hashes match the member's logged raw-DRAT
   sha256 (including the deleted ones); all 18 fresh solves return exactly the member's
   conflict counts; all 18 replays give `s VERIFIED` with 0 RAT lemmas.
   Slowest: idx 12 at 2,767,724 conflicts / 376.5 s here (member 327.9 s), proof 328,188,177 B,
   hash `30307269…` verified both times. Per-pin JSON and trim logs are in `work/d1check/`.
   Therefore 18 of the 19 isolated one-arm models admit no two-arm L6 completion; all nine
   pins left open at 45 s in the old record are now certified. idx 3 alone is open at 260 s
   in the member's runs (a timeout). This is still a sample, not a cover: L6 is undecided.
   I additionally launched idx 3 myself at 700 s with proof logging (`work/verify_idx3.py`).
10. Coordinator follow-up on the sole surviving pin: idx 3 (`{0,4,8,9,14}`), CNF sha256
    `d088edb903f18fb423dd40bc7bd9007624e4478aa456fc85a08f1f4d09abcf6c`, was rerun with
    CaDiCaL `-t 700`: exit 20 after 3,031,205 conflicts / 346.3 s. Strict drat-trim replay:
    `s VERIFIED`, 5,727 of 114,686 clauses in core, 0 RAT lemmas, 301.4 s
    (`work/d1check/idx_03.cadical.log`, `pin_03.trim.log`, `idx_03.json`). The proof was
    deleted after the replay, so no proof hash was recorded for this last run; the verdict
    and complete checker log are retained, and the run is deterministic from the CNF.
    Combined with #9 this upgrades the certified statement to **19 of 19** isolated one-arm-B
    models not extending to an L6 model. It is still not a cover of arm-B space and not an
    UNSAT of L6.
11. Final open gap: UNSAT of the whole uncubed L6 on T^- (and, for the branch statement, U^-)
    would require covering the design/arm-B space, not this finite sample. Direct L6 runs
    stay UNKNOWN; the design-cube evidence indicates that controlling that dimension is the
    missing ingredient. The 7 uniform-child rows on T^- remain open, as do all some-six
    children. A2's truncated-rung route must first remove or correct enc.py's invalid
    truncated-arm lower bound described in #6.
