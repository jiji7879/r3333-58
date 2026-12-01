# Scoped unit-propagation screening for row 00457a253b04

**A certification-pruning tool, not a new exclusion and not a general DRAT
checker.** This package preserves accepted Ultramath `smx51s2by` direction d5
(m1), together with a separate coordinator sample. No hard-parent, frozen-cover,
Lemma L or Ramsey count changes.

## Measured result

On the named frozen row (17,847 variables, 169,339 clauses; SHA-256
`9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`),
`rupcheck --upscreen` loads the formula once and screens all **125,248**
listed cases after their four sender guards and 43 signed colour-1 indicators.
It reports **58,754 propagation conflicts**, set-equal in both directions to
`rup58754.json`.

The producer reported **1.47 seconds** for this scan. An independent coordinator
compilation and run reported **0.94 s wall / 0.92 s user / 13,364 KiB maxrss**;
these are two runs under different load, not a promised speed. Because the
screen is restricted to the named formula and the precise case-pin input,
there is no assertion here of being an arbitrary-CNF solver.

For a genuinely UP-refuted case, certificate `0\n` is two bytes and directly
checks the contradiction; a non-conflict is **not SAT**. The supplied producer
validation checked **64 cases**, stratified over all four shapes and both
outcomes, using actual `drat-trim -p -U -W -I` empty-proof calls, with 64/64
agreement and mean 0.230 s per case.

The independent coordinator selected another **16 cases, disjoint from those
64**, two in every shape/outcome cell. It rebuilt the targets itself, verified
the certificate byte sequence is really `b"0\n"`, rejected warnings/errors and
required both `s VERIFIED` for propagation-conflicts and `s NOT VERIFIED` for
non-conflicts. A separately coded naive fixpoint agreed in every case. This
comparison exposed and corrected a bug in the comparison helper: unassigned
negative literals must not be treated as false-valued. After that correction
all 16 cases passed; the intermediate false-comparison was not used as an
exclusion. See `out/fresh-sample.json` and `logs/verify-fresh.log`.

The screen lets a candidate be checked cheaply before spending 20–30 seconds
on a more expensive DRAT replay. **Each newly admitted exclusion must still
have its exact target and the actual proof replayed with drat-trim.** This
package advances no exclusion simply because the fast C screen prints one.
The old 58,754-layer is not a new set of parent closures.

## Important scope corrections and limitations

* **Whole-proof mode is not accepted.** The source includes
  `rupcheck CNF PROOF`, but it falsely rejects four of six otherwise valid
  retained proofs (1189, 1198, 1281, 1285), as the member explicitly records.
  A direct drat-trim oracle confirms one reported failing clause is genuinely
  RUP. Only the separately exercised `--upscreen` mode on the named formula is
  supported here. `verify.sh` never invokes the whole-proof mode and prints its
  limitation explicitly.
* The report's union **65,796** and residual **7,042 = 65,796 − 58,754** are the
  baseline at that submission. The independently accepted bare-base expansion
  subsequently raised the listed union to **66,750**. This package does not
  apply an unsubtracted 28,732 effective-case figure to the current state and
  does not recount parent or cover totals.
* The donor scan explicitly left case 1100's large proof unscanned when
  submitted. It was never sound to treat that as all possible donor coverage.
  The separate accepted m2 audit later included 1100, and separately derived
  954 exclusions from a weaker 135,308-clause bare base. Those are different
  object sets; the older 54-certificate/full-row scan here must not be mixed
  with that 222-node bare-base expansion.
* Sibling merging on one pinned indicator gives no larger case coverage
  precisely because every listed case fixes all 43 indicators. The ≤12-core
  suggestion for future non-UP work is a heuristic selection target, not a
  guarantee about attainable cores or wall closure.
* The earlier summary's 62,630 figure is not reproduced **on this exact full-row
  plus 47-pin object set**. The measured set here is 58,754; this is not a claim
  to have located or invalidated a figure belonging to a different object set.
* Six compacted certificates total **136,540,611 → 124,818,092 bytes** on
  repeated `drat-trim -l` measurements (−8.6% aggregate), but two individual
  proofs grow. All baseline, trimmed and replay checks pass. Timing comparisons
  are shared-load observations only; this is not a uniform byte- or CPU-win.

## Reproduce

The external frozen row `research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf`
is gitignored and is required, as elsewhere in this campaign. The frozen case
encoder, six original target records and the real drat-trim binary are pinned
by the script. Path changes on packaging are relative-path/local-binary changes
only, not changes to the screening algorithm, pins or inferences.

From this directory:

```sh
# Rebuild the case pins, compile the screen, re-run all 17 record assertions.
# Runs in a few seconds, without any solver search or full-proof C checking.
bash verify.sh

# Also run the fresh 16-case exact two-byte proof and independent-UP tests.
# About 35 s on this VM; the slow part is the deliberate naive propagation.
bash verify.sh --fresh
```

`verify.sh` compares the full 125,248-output partition to the recorded layer
using the actual C implementation, then rechecks the frozen source and six
original target identities. It removes temporary CNFs, generated pins, compiler
output and the two-byte proof on completion. Receipt JSON for the original
core/trimming data is kept under `out/`; no large proof file is committed.

`REPORT.md` and `proof.md` preserve the original member account with its
contemporaneous base count and acknowledged whole-proof bug. This README is
the scope-controlled entry point for the accepted result.
