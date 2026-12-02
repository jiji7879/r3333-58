1. Item E has a three-member read-only swarm `smx5hv156` (deepseek-v4.1-flash,
   max reasoning, 70 steps each, 45 minutes). Bounds: exact artifacts only,
   existing small checkers <=60 s each at most three per member; no new queue.
2. Source edits are restricted to three tracked lenient DRAT invocations, the two
   identical bundled cover_evidence implementations and their current counterpart
   in `.scratch/k58`, `tools/admission`, the candidate guarded controller, and
   `lean/{order.txt,K58/Check.lean}`. No original statements or physical formulas are changed.
3. The combined Lean build exposed a genuine name collision: `GapFamilies.lean`
   defined `K58.arm`, already defined in `ArmPinned.lean`. The local helper was renamed
   `gapArm` (including all its uses, documented by `git diff`). All six public gap-family
   theorem statements retained their meaning; no aliases, new hypotheses or new axioms.
   Its errors were fixed, and `lean-build-expanded-third.log` validates the whole combined
   Check import graph with standard axioms. `Checks` now also imports all three and prints
   17 added theorem/lemma targets, including the trivial `mem_nb` previously left unprinted.
4. The two producer bundles and working `.scratch/k58` copy are byte-identical after edits:
   `inspect_case` gives `CERTIFIED_METADATA_ONLY` unless it really invokes a checker;
   `verify` requires `--checker`; CaDiCaL secondary receipts need a permitted exit and a
   real matching executable (version+hash). The latter is version/identity validation,
   NOT a new solve of the historical input. `receipt-regressions` has 11/11 PASS:
   0-byte attack rejected, fake/mismatching executable rejected, genuine replay accepted,
   vacuity marked, corruption controls strict, unsafe `-w` deliberately control-only.
5. `tools/admission` now supports checker-specific success exits (DRAT 0, LRAT-trim 20),
   requires per-case checker/log/exit bindings, rejects bare solver `UNSAT`, and reads the
   baseline verification (`a["verify"]`) rather than the solver's process exit. 30/30 unit
   checks and all 6/6 previous bank decisions reproduce. Mutated baseline exit codes
   1,None,124,137,-9,-15 are all non-opt-in. Old records lacking per-case bindings must
   be rebuilt through the adapter rather than accepted silently. Policy explicitly keeps
   the gate as an evidence-record audit, not itself a native proof checker; UP-vacuity is separate.
6. `tools/cached_controller/conquer.py` adopts the previously independently verified
   cache/controller guard, full SHA f3f47cc8edd05c4c…d2fb4c04496. Only recognised direct
   statuses can be cached; terminal proof/model is always checked, and OPEN-only
   replay-at-budget is honoured. 4/4 adoption tests passed twice. This changes one explicit
   controller; it does not rewrite historical exports, `frontier.py`, `cheap.py` or other copies.
7. Item E finite evidence so far: m2's category (2)-(4) audit accepted, with direct
   Lean elaboration of `classified_15`, `classified_16`, and `deg_le_sixteen`
   (`checks/e2-lean-axioms.log`). Categories (1),(5),(6) and E3 were independently
   checked because m1/m3 ended without usable reports. The direct pair witness
   satisfies all 861 pairs with exact coverage (`checks/e1-pair-construction.log`),
   while bearing 4,914 monochromatic triangles inside X: it is a relaxation, not K58.
   Eight named corpus queries u00000–u00007 each have 200 vars/1575 clauses and
   fresh strict DRAT replay (`checks/e1-k50-eight.json`); historical 'eight known K50'
   cannot become a classification, and the much larger cited corpus is no K51 cover.
   K14 is a computation: 651 representatives pass independent validation, there are
   332 typed arm rows, and 115 is the all-colour quotient, never the arm alphabet.
   The full 178,836 proof replay and the 115 quotient were not rerun here
   (`checks/e2-k14-witnesses.json`). The two positive PB witnesses have exactly 1607/1549
   monochromatic triangles despite all 2,084,549 clauses passing in the retained checker,
   so triangle-freeness is essential and degree/codegree-only counting cannot close.
8. The incremental combined build passed, but the first cache-free run failed at
   `EmittedBridge`: it imports `PhysicalBridge`, which the original `order.txt`
   only listed later (`lean-full-fresh-failure-import-order.log.gz`). This was a true
   import-order metadata defect, not a proof error. Move just `TargetParent` and
   `PhysicalBridge`, in that order, immediately before `EmittedBridge`. The complete
   113-module DAG now has every K58 import point earlier in the list. The fresh
   `jmx5j8h9v` run uses zero K58 olean/ilean caches; do not treat it as complete until
   its log was checked: completed job `jmx5j8h9v` has exit 0.
   All 113 modules built in the validated order. The gzip is whole, not merely a live prefix.
   There are 844 axiom records over 579 distinct names and 528 `Check.lean` targets;
   all targets resolve, every axiom set is allowed by the existing project convention,
   and there is no `sorryAx`, `Lean.ofReduceBool`, or `native_decide`.
   `checks/lean-full-fresh-summary.json` records these values. Optional generated replay
   and a clean upstream catalogue rebuild remain outside this validation.
9. Separated ordinary receipt metadata from an explicitly requested independent solve.
   `--require-cadical` now calls the real CaDiCaL on every exact regenerated CNF,
   after all primary strict certificates exist, with `--cadical-seconds` (default 60,
   positive finite), exit 20 and `s UNSATISFIABLE`. Ordinary inventory is still tagged
   `CERTIFIED_METADATA_ONLY` and `cadical_evidence = receipt-metadata-and-binary-identity-only`.
   `cadical_execution_regressions.py` has 5/5 real execution controls: unit UNSAT,
   nonexistent binary, SAT exit 10 rejected, timeout unknown/rejected, and retained K58
   formula solver-confirmed at matching SHA. No secondary whole-cover sweep was run.
