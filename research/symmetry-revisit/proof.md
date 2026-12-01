Status: **MEASURED, with no advantage found for the tested symmetry methods.** Corrected
matched static lex is slightly more expensive on 32 complete seed-pairs; restricted orbital
branching has no advantage on two closing rows; shape-555 placement quotients are sound on
the physical formula but cannot be repaired on the auxiliary cap formula as shipped. No
Ramsey bound or ledger-row closure changes.

# Revisit A3: symmetry breaking after the broken measurement

Date: 2026-12-01. Swarm `smx54v3b8` (all four scoped submissions accepted).
The evidence level is stronger than the earlier OPEN-vs-OPEN comparisons: every counted run
actually returned UNSAT and every proof was independently replayed by the coordinator.
The missing verdicts are limited to untested full-`sb*` variants, larger row classes and
canonical auxiliary encodings; no universal statement that symmetry cannot help is made.

## 1. The closing-row protocol is now sound

The bare physical formula is `host(58) + signed units`, all literals at most
`4*C(58,2)=6612`. On 0684ba38 it is exactly the physical filter of the archived gap-four
pilot: 135,498 clauses, identical as a multiset. The coordinator independently refuted it in
26 s and replayed its proof to `s VERIFIED`.

Corrected static encoding was rerun through all 256 two-witness comparator controls and all
3x4096 integer-matrix cases (`checks/static-validation.json`). Every counted solver result
is a completed decision, not an OPEN trajectory.

### Metrology

* Across 16 rows and two seeds there are 32 complete bare/lex pairs, not a single timeout.
* Counters are deterministic in formula and seed. Independently rerunning the 0684ba38
  seed-0 formula gave **exactly** 536,240 conflicts, 1,338,912 decisions and
  66,344,180 propagations. The three observed wall times were 48.59, 21.23 and 16.57 s.
* Equivalence-only perturbations span up to 1.48 in conflicts and 4.79 in wall time; the
  shuffles were independently checked as identical clause multisets and the padding as the
  same formula after deduplication.
* Consequently fixed-conflict completed decisions and proof metrics are appropriate;
  fixed-time OPEN-vs-OPEN is not. The old full-static 4.753 propagation ratio is a real cost
  barrier, whereas 3.010/1.450 wall ratios are not informative under this load noise.
  Those spreads are empirical, not universal statistical error bars.

## 2. Matched static lex: complete paired negative evidence

The exact signed-unit stabilizer on the 16 selected UUU rows contains one seven-vertex cell
with 21 transpositions. The cheapest matching is `(51,52),(53,54),(55,56)`, generating a
group of order 8. Each added constraint compares the two colour words outside the swapped
pair in ordinary lex order. The flat-order orbit minimum proves SAT preservation, and the
complete physical formula was verified invariant under the chosen action.

Model-retention holds on all four small K5 orbits; the K6 UNSAT control replays strictly.
Per formula the added machinery is 6,045 clauses (+4.46%) and 504 variables.

| lex/bare over 32 complete pairs | geometric mean | median | lex worse |
| --- | ---: | ---: | ---: |
| conflicts | 0.984 | 1.009 | 20/32 |
| decisions | 1.017 | 1.041 | 23/32 |
| propagations | 1.032 | 1.049 | 24/32 |
| wall | 0.989 | 1.033 | 18/32 |
| DRAT core clauses | 1.013 | — | 19/32 |

**The nominal eight-fold orbit reduction does not pay for the added clauses.** Conflicts and
wall are effectively a wash; decisions and propagations carry a small consistent penalty.
Seed reversals up to 1.43x versus 0.50x show why an unpaired single-seed comparison would
be noise. This is not extended to every UUU row or to full-`sb*`.

### Unusually strict verification

The coordinator independently reran all **64/64** runs (two workers, 860.7 s solving and
623.4 s strict trimming). All 64 CNF hashes match; every fresh run returns UNSAT and exactly
reproduces conflicts, decisions and propagations; every regenerated raw DRAT hash matches;
all 64 strict replays return `s VERIFIED`. See `work/static-replays/` and
`work/verify_static_all.py`.

## 3. Restricted dynamic orbital branching: sound, no two-row advantage

The prototype uses only verified generators fixing each cube pointwise. For a free-variable
orbit it branches into one chosen true variable versus all orbit variables false. This is a
genuine dynamic, sound orbital construction, not a static lex workaround and not a claim of
a full canonicity implementation.

* Controls: SAT retention, UNSAT with symmetry, non-invariance trap and a two-model orbit.
* Receipts: 2 splits, 23 orbit-word witnesses, 6 generators, 0 problems.
* The coordinator independently replayed all three UNSAT leaves of the first tree and both
  bare proofs. The 099c4fec orbital leaves were solver-only, as the member acknowledged.

| row | bare | orbital solve-first | orbital split-first |
| --- | --- | --- | --- |
| 6ff2487f | 3.61 s / 103,362 conflicts | 8.55 s / 222,100 | 4.57 s / 121,071 |
| 099c4fec | 18.10 s / 389,544 | 20.17 s / 478,564 | 19.26 s / 386,169 |

No advantage. These are two rows, not a general dynamic-SMS impossibility result. The
transposition tests certify the generating S7 subgroup used by the split; they do not prove
there are no higher-cycle automorphisms. Orbital soundness needs only that subgroup.

## 4. Shape-555: the physical quotient works, the cap formula kills it

The complete `run_all.sh` was independently rerun:

* the 135,966-clause physical part of `capped.cnf` is exactly clause-multiset invariant
  under the twin generators; all 1,024 case-unit systems have 0 violations;
* all 1,024 reconstructed C/D choices match the census: 36 trivial-group cases and
  exactly 1,120 placement orbits, with 1,207 explicit orbit receipts on seven examples;
* the `(30 31)` sensitivity control fails on actual units/clauses, so the invariance test is
  not vacuous.

The negative result is sharper than failure of identity-on-aux: a decidable necessary
profile identity `R(alpha z)=q(R z)` fails for 3,411 TC and 2,995 TD auxiliary variables on
`capped.cnf`. Hence **no auxiliary variable permutation** makes the capped formula symmetric
under those twin swaps; direct row.cnf witnesses and synthetic controls reproduce.

So the placement quotient/static lex is sound on the physical formula, but not on
`capped.cnf` or `color-final.cnf` as shipped. A canonical, isomorphism-invariant auxiliary
encoding is required. Existing proofs relying on the shipped twin-order symmetry clauses
therefore need independent review; the auxiliary finding is not itself a refutation of any
underlying row. No timing advantage is asserted for the physical placement quotient.

## 5. Decision for the campaign

* Do not revive the withdrawn comparator or compare two wall-capped OPEN trajectories.
* Matched static lex tested here earns no deployment recommendation; future static claims
  need paired completed runs on actual closing instances with the noise band published.
* Orbital branching is now tested and locally unhelpful, not globally ruled out.
* Restrict placement quotients to the physical formula or rebuild auxiliary variables from
  canonical data; never assume identity-on-aux makes an augmented formula symmetric.

## 6. Files and limits

`notes.md` entries 1–9 have the exact checks. Member reports are mirrored in
`checks/sources/`; semantic control logs and replay transcripts are in `checks/` and
`work/static-replays/`. Large proofs were deleted after exact hash reproduction and replay.
No full-sb* production variant was tested, no dynamic-SMS impossibility theorem was proved,
and no new K58 parent was closed by this methodology work.
