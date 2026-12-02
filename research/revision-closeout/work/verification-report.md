# Hygiene closeout patch: changes and bounded verification

## Changes actually landed in this item

1. **DRAT warning handling.** The three tracked replay invocations blindly using
   `-i -w` now use `-i` only: `tools/run_wall_300.py` and the two replay helpers in
   `results/wall-closeout-2026-11-26/`. Negative controls that demonstrate `-w`
   accepting an altered binary prefix remain in tests only. `-W` is not substituted.
2. **Bedrock receipt checking.** Both bundled copies of `cover_evidence.py`, which
   started byte-identical with the working pinned copy, now:
   * require an external checker for `verify`;
   * return `CERTIFIED_METADATA_ONLY`, not `CERTIFIED`, on inventory without a checker;
   * replay existing certificates during legacy import;
   * permit only recognised CaDiCaL exits, exercise the named executable for version and
       hash identity, and no longer accept a fabricated `/nonexistent/bin/cadical` receipt.
   A solver's own exit is not a substitute for semantic proof checking. The CaDiCaL
   identity check is a small `--version` call—not a new solve of the archived case.
   By contrast, `--require-cadical` performs a real solve with `verify_cadical_unsat`
   on every exact regenerated input, with a positive finite cap (`--cadical-seconds`,
   60 s default) and requires exit 20 alongside `s UNSATISFIABLE`. It requires every
   primary certificate first. SAT, UNKNOWN or a cap never increments that count.
   Inventory itself still carries the explicit label `cadical_evidence: receipt-metadata-and-binary-identity-only`.
   `.scratch/k58/cover_evidence.py` was updated in lockstep, and the three sources still
   compare byte-identically.
3. **Admission termination semantics.** `gate.py` uses checker-specific exits
   (`drat-trim: 0`, `lrat-trim: 20`), validates case-enumerated checker/log/exit
   bindings, and no longer accepts bare solver `UNSAT` as a checked-refutation status.
   The baseline adapter uses the actual `armA_drat.verify` result and actual logs,
   not CaDiCaL's exit. Old records without the bindings fail closed instead of posing
   as upgraded certificates. The policy still says explicitly: this gate checks records
   and available evidence, and is not itself a native proof checker. A zero-proof
   probe distinguishes `VACUOUS_INPUT`.
4. **Guarded cached controller.** `tools/cached_controller/conquer.py` adopts the exact
   previously verified guarded code, SHA-256 `f3f47cc8edd05c4c…d2fb4c04496`. Unrecognised
   cached terminal statuses are refused; terminal SAT proofs are replayed and SAT models
   checked; OPEN is reused only with sufficient time and the matching backend.
5. **Lean registry.** `GapFamilies`, `TicketBudget` and `WallDelimitation` now appear
   in `lean/order.txt` and all 17 of their theorem/lemma declarations, including `mem_nb`,
   appear in `K58/Check.lean`. Joining imports exposed an actual name collision: the gap
   helper `arm` was already defined by `ArmPinned`. It was renamed `gapArm`, including every
   call. No public proof was weakened, no statement assumption was added, and the new
   gap-family proof declarations use exactly the old mathematical content. Documentation
   that previously said `Classified` was not proved was corrected at both places without
   inventing a K14 theorem.

## Regression receipts

* `tools/admission/tests/test_gate.py`: **30/30 PASS**. Includes valid DRAT success 0,
  rejection of DRAT exit 20, bare-solver status rejection, and wrong-log binding.
* Full published receipt audit with the current adapter: **6/6 decisions reproduce**.
  These are the old decisions and scopes, not new proof or speedup endorsements.
* Actual baseline exit mutations `{1, None, 124, 137, -9, -15}`: **0/6 opt-in**.
* `work/receipt_regressions.py`: **11/11 PASS**: metadata-only empty proof; its actual
  strict rejection; missing secondary executable; genuine-executable hash mismatch;
  mandatory checker in `verify`; true replay accepted if and only if the explicit checker
  is supplied; input-vacuity; corrupt binary tag rejected; good minimal DRAT accepted.
  The unsafe `-w` control shows why these changes are necessary—it is used **only as a control**.
* Real secondary-solver checks: **5/5 PASS** at `work/cadical_execution_regressions.py`:
  unit UNSAT, absent binary, SAT rejected, timeout not certified, and a fresh CaDiCaL
  return 20 + `s UNSATISFIABLE` on a retained K58 CNF with matching input SHA.
  No full secondary-cover sweep was executed.
* Adaptive-wall cache regressions: **17/17 PASS**, with a **semantic replay**, not hash-only reuse.
* `tools/cached_controller/guard_test.py`: **4/4 PASS** on two independent invocations:
  unknown status rejected, valid cached OPEN, real small-model check, and proof-less
  terminal receipt rejected.
* Native engine integration: finite SAT, real DRAT, corrupt-proof rejection, conflict-capped
  OPEN, unknown/invalid policy, resume binding, flag rejection and unchanged default
  behaviour. The correct standalone entry point is `python3 test_native_leaf.py`;
  `python3 -m unittest test_native_leaf.py` legitimately discovers zero tests and was not used
  as a passing result.
* Combined current tree: `bash lean/build.sh` imports all three missing modules and the
  expanded `Check`, after resolving the `arm` versus `gapArm` collision, with only the
  allowed axioms in its output.
* The first cache-free run found a separate `order.txt` bug: `EmittedBridge` imports
  `PhysicalBridge`, which was placed later. This was a metadata ordering failure, not a
  proof failure. Move `TargetParent` and `PhysicalBridge`, in that order, directly before
  `EmittedBridge`. All 113 modules then satisfy the complete import-order DAG check.
  A second fresh build with **113** sources and **no K58 `.olean`/`.ilean` caches**
  finished with exit 0: **844 axiom prints / 579 names / 528 Check targets**, all
  using only the permitted foundational axioms and none containing `sorryAx`,
  `Lean.ofReduceBool` or `native_decide`. Logs: `checks/lean-full-fresh.log.gz`
  (complete CRC-valid gzip) and `lean-full-fresh-summary.json`. No target is unresolved.
  The earlier dependency-order failure is retained separately.

## Deliberate boundaries

* The patches affect one explicit guarded controller and the two named bundled verifiers.
  They do not rewrite every historic ad hoc extractor, `frontier.py`, `cheap.py`,
  old `.patch` text, or external work directory. Freshly generated binaries/bundles must
  explicitly adopt the changed sources rather than assuming they inherited them.
* The two producer-code files are source-code-generator fingerprints, so an old manifest
  that pins the prior code hash must not be re-pinned blindly. The actual CNFs and
  certificate hashes get no free upgrade into new certificates: every claim requires its
  exact input and semantic replay. A genuinely new release must recompute and check its
  provenance rather than preserving an obsolete generator digest.
* The admission policy is not a solver replay engine. `OPT_IN_EVIDENCE_BACKED` is still
  only its evidence-record label. Trivially unit-refutable formulas can be UNSAT with
  no interesting proof body; they are marked `VACUOUS_INPUT`, not presented as nontrivial
  DRAT validation.
* The fresh Lean build covers the ordinary core and `Check`. It does not check the optional
  generated `--replay` tree, rebuild the imported catalogue from scratch, or establish the
  higher-order semantic K58 marking/cover bridge.
* No case counts, solver defaults, theorem statements (aside from the local helper name),
  encoded formulas, or $R_4(3)$ bounds were changed. Untracked and unrelated files remained unstaged.
