Status: **The proposed gap-four sweep is unnecessary: every item-C row is already certified in
the 11-28 release.** Fresh pilot work was independently certified, but no new queue closes.
The remaining seven small profiles total 11,585 cases. Newer catalogue pinning does not
transfer to the one-critical weak-profile samples. No Ramsey bound changes.

# Revisit C: thin and under-resourced evidence

## 1. The current ledger, not the historical 20,166-row queue

The supplied ID list is exactly the Nov-22 historic open set (20,166 unique IDs). The
11-25 release leaves 1,288 open, 11-27 leaves 8 open, and the 11-28 index marks **all 20,166
as CERTIFIED**. Directly parsing `cases.jsonl-3.gz` gives CERTIFIED for every one.
All 83,440 cases of the `(15,15,15,12)` profile are closed.

`tools/audit_release.py .../b1128 --sample 12` independently passed:

* all 113,179 case identities, no duplicates, ledger SHA `d34e8b27…`;
* cover statuses **101,594 CERTIFIED / 11,585 OPEN**, with `(15,15,15,12) = 83,440/0`;
* 12/12 sampled rows rebuilt to their recorded input SHA-256.

The remaining rows are exactly the seven small profiles: 7,732 + 2,058 + 1,046 + 381 + 140 +
140 + 88. **Do not use the 20,166-ID file as a queue.** This correction is in force while
accepting that deleted DRATs cannot supply an all-row fresh replay; certified publication
and object identity were checked, not every original proof regenerated.

The old sample accounting also double counted: 183 batch records cover exactly 149 `UUU-`
IDs (34 repeats), not 182/183 distinct new rows. Those earlier rows do have 149/149
`s VERIFIED` logs; the 45 `UNSAT_UNCHECKED` labels are a carriage-return grep bug.

## 2. The ten independent pilot certificates

Ten stratified previously unsampled IDs were selected from that historic set. They are
useful solver evidence, **not new current coverage** and not a way to shrink the final index
(which already includes them).

* all ten CNFs rebuilt by the coordinator from dense formulas and filtered at |lit| <= 6612,
  byte-identical to the member's files;
* all ten fresh runs returned UNSAT, with each decompressed DRAT hash and byte count matching
  exactly, and strict `s VERIFIED` replay with identical core counts;
* `work/gap4pilot/summary.json` = `DONE 10 True` after removing an incidental duplicate
  dense-cost record from the comparison key.

Times: median 15 s, mean 17.9 s, max 39 s. Strict-replay times average another 13.559 s.
Projections from this ten-row pilot are solver-only 83–100 CPU-h versus a more appropriate
145–175 CPU-h including strict checks for the old 20,017-row hypothetical sweep. These are
labelled pilot extrapolations, not a measured total cost, and that sweep should not run.
Raw DRAT averaged 51 MB (median about 44 MB): 0.9–2.1 TB if an entire profile's proofs were
retained. Production would need per-case deletion after verification or a separately
costed trimmed certificate stream.

The actual final release index already records the real campaign cost: **780.3 GB of DRAT**
across item C's 20,166 rows (median 26.7 MB). Retry-tail medians are 126.2 MB, and the eight
closed-11-28 rows range 338–615 MB. First-tier median 5.19 MB vs later-pass median 26.7 MB is
a 5.1× selection bias: estimating remaining hard rows by first-tier size underestimates cost
substantially. The former 480 GB retry projection is therefore too low by roughly 1.6×.

## 3. The exact physical formula transfer

The units-only formula is not a fixed-size object. Over the historic 20,166 IDs, unit-pin
counts vary as 499,503,513, giving 135,494,135,498 or 135,508 clauses respectively; all
unit sets are distinct, so there is no deduplication shortcut.

A documentary correction was verified on six cases: `balance.py --dense` uses
`full_root=False` and lacks 826/874/886 clauses compared with the release's
`full_root=True` formulas. The **unfiltered** output is therefore not the certified formula.

Nevertheless, four independently re-run inclusion checks show the dense extra clauses are an
exact subformula of the release extras after an **injective auxiliary-variable renaming**:
38,195 vs 58,423, 48,549 vs 67,111, and case 00457a at 34,031 vs 53,805, with **0 missing
clauses each**. This makes dense a strict relaxation of release: a release model restricts
to a dense model, so **dense UNSAT implies release UNSAT**, without replaying the same DRAT
across the different variables/encodings. The first zero-argument invocation did nothing and
was discarded as no check.

And for six cases,

```
filter(full_root=True certified CNF) = filter(balance --dense) = host(58) + signed units
```

clause for clause, and the release encoder reproduces the six certified input shas. Thus a
units-only UNSAT also transfers to the final rows. A dense-SAT or a dense-form DRAT lacks
any such blanket semantic or replay shortcut.

## 4. pb-codegree audit

The inverted `d16` guard in the historical `0b1dd92` encoder gives y = (l AND d16), hence
under --all16 forces red>=16 and red<=15 on the same unary degree. Independently rebuilt
evidence shows:

* exact all-16 counterexample CNFs and proofs, including a 2,402,681-clause instance whose
  tiny replayed core has 1,408 clauses and whose CNF/proof hashes reproduce the ledger;
* repaired all-16 formula SAT instead;
* the root-degree entry uses arithmetic/Lean, no CNF, so is unaffected;
* the footprint theorem was fully re-derived: 492 candidate charts, 449 elementary conflicts,
  34 fresh strict DRATs, and 9 SAT models with exactly FULL or full-minus-one charts;
* the cover artifact regenerated byte-identically (`93829e89…`), with all 5,640 IDs,
  1,128 branch graphs and 29,120 choices independently read.

Only the already retraced/retracted all-16 batch was exposed. The three retained
PROVED+CHECK results remain valid. Their retraction note stating “degree laws plus
footprints 14/14 SAT” is still too strong: those runs force `d16` false, making the
footprint clauses vacuous. Only the degree-laws-only conclusion holds; the
footprint-strengthened version remains open.

## 5. Positive codegree witnesses: triangle-freeness is essential

Two SAT models were rebuilt on the 992,764-variable / 2,084,549-clause pb-codegree instances
and verified independently:

* every one of all 2,084,549 clauses per model accepted, matrices byte-identical;
* physical pins, cells, degree laws and codegree <= 14 hold by the independent matrix checker;
* exactly 1,607 and 1,549 monochromatic triangles, degree table `(13,14,14,16)` on u and v.

Hence (L1)+(L3)+(L4)+pins is satisfiable and cannot refute these two children: a closure
must use triangle-freeness (L2) essentially. These are SAT relaxations, not child models and
not closures. The old fast-footprint-SAT narrative remains unverified because corresponding
new runs were only UNKNOWN at 120 s; that's still not a verdict. Reverse-CEGAR starts cheap,
but two triangle-blocking rounds (1549 -> 1381 -> 1385 violations) do not show convergence.

## 6. Weak one-critical profile: applicability fails before solving

The population is 469 = 381 `(15,14,14,14)` + 88 `(16,14,14,13)`.
The 42-case 60 s sample reproduces exactly from sort by id and `Random(7).shuffle`; the nine
300 s rows have no recorded shuffle seed/identity. The pilot row 00457a253b04 is in the 469
but at shuffle 271, outside that earlier sample.

Two formula pairs, byte-exact by independent rebuild, show why the newer case-47 pins cannot
transport to release rows: their sender-guard variables are auxiliary to `full_root=False`
formulas, whereas the release adds the alternate auxiliary layers.

The canonical-support partition is also structurally specific to the pilot row:
its `case_list` size is exactly 125,248 and case 1634 matches, with pilot specials
`A17={1,3,6,7,12}`, C={30..34} and D={44..48}. The two independent sample rows instead have:

* vertex-16 colour-1 set {0,2,3,6,8,13} ∪ {30,31,32,33}: a 5/4/5 split;
* {1,4,6,8,15}: a 5/0/0 split.

So this canonical family is not a placement cover for those rows. Graph-level catalogue
completeness may still transfer as graph theory, but it does not yield this specific
support transport; each other row requires a fresh derivation of its own twin-orbit support.

The encoding barrier on the two-critical side is equally concrete: every one of the 125,248
case pins uses auxiliary literals above 6612, while every cover-row unit is an edge literal
at most 6503. No cover row therefore refines a case of the pilot row. All five profiles at
issue contain an arm <=13, whereas the catalogue-completeness argument is at orders 14–16;
the standalone catalogues do not supply the pin. Case 1634 comes from the one-critical
profile and is not in the two-critical sample.

**No additional small pin sweep is justified by these mechanisms**, and zero solver calls
were spent after applicability failed. That is not an UNSAT theorem about all weak rows and
does not erase the pilot's 8,061 remaining hard parents in its own row-specific cover.

## 7. What the old wall measurements actually implied

The hour runs used 41.6% of a core (~25 CPU-min each) and a 300 s checker cap.
The same row had already had a complete 2 h 8 m full-core run: **170,229,433 conflicts and
still UNKNOWN**, with 45.0 GB of unfinished proof. That proves neither impossibility nor
that deeper search will succeed; it says time and raw-proof storage dominate and no useful
capped-search verdict exists. A truncated or unverified DRAT never counts.

## 8. Conclusion

1. No gap-four sweep: already fully covered by the 11-28 release.
2. Do not revive weak-profile blind time caps as harder-or-not arguments.
3. Do not transfer case-specific catalogue pins across rows with different tail structure or
   different aux encodings.
4. Keep exact receipt, recipe and replay separation: a status index is not a fresh replay,
   and two log-only rows remain unchecked.
5. No bound change: the final cover is 101,594 CERTIFIED / 11,585 OPEN, with all remaining
   open commitments on the seven small profiles.

Evidence is in `notes.md`, `work/gap4pilot/`, `work/d16_audit.log`, `work/footprint_redrive.log`,
`checks/`, and the mirrored member reports in `checks/sources/`.
