# D notes

1. `tools/adaptive_wall/test_campaign_cache.py` initially failed because its drat-trim path
   assumes execution from `tools/adaptive_wall`; from that directory all 17 unit tests PASS
   in 1.725 s. They include corrupt/missing proofs, alpha-inconsistent identities, unchecked
   statuses and an unchecked augmented OPEN path. The production callback uses only -i.
   The test's negative control also proves drat-trim -i -w incorrectly accepts X-corrupted tag
   that strict -i rejects in its semantic replay. This is a regression test, not a claim its
   IDs are actual old families.
2. Source archive `release/2026-11-21-checkpoint/verify.json` reads `79264 checked, replayed
   79264, failed 0, unknown 0`, with `proof_sha256` in case index. Its evidence closes the
   availability gap only if a fresh direct replay of a sample succeeds or if an exact checker
   invocation is recoverable. It is not itself an all-row semantic replay, and STATUS flags
   here must not be conflated with -w cache fixes.
3. Minimal live reproducer of the producer-receipt loophole: `.scratch/k58/cover_evidence.py`
   (sha `11911dba…`, same hash as the release generator) accepts an empty 0-byte DRAT
   compressed with its own `evidence/certificate` entry and a CaDiCaL receipt whose path is
   `/nonexistent/bin/cadical`. `inspect_case` output: status CERTIFIED, cadical_unsat=true,
   without validating solvability, checking the DRAT or verifying the secondary binary at all.
   Supplying an explicit nonexistent checker rather than omitting it then causes the expected
   invocation error, confirming semantics are outsourced only when --checker is passed.
   See `work/receipt_loophole.py` and `checks/receipt-loophole.log`. This is not an artifact
   of the helper's metadata parser; the real inspect_case accepts it directly with valid hash.
4. Independent DRAT flag control (`work/dratfixture`): valid proof of XOR clauses 1 v 2 -> 1:
   a valid binary chain [unit 2, empty] gives 4/4 clauses in core, 2/3 lemmas and s VERIFIED
   in all four modes. Replacing its first byte with 'X' changes the input to the checker;
   default and -i print WARNING wrong binary prefix, ERROR no conflict, s NOT VERIFIED and
   exit 1; -w and -i -w instead report VERIFIED with exit 0, no warning and 0 RAT lemmas.
   Full transcripts are in `work/dratfixture/binary-results.json`. An initial one-variable
   unit-propagation shortcut was deliberately discarded because it verifies independently
   of the corrupted lemma, not used to claim default always accepts corruption.
   -w therefore suppresses the distinguishing parse error itself, not just log verbosity.
5. Reproduced cached-status fail-open independently (`checks/cache-shipped.log`,
   `cache-guarded-meta.log`, `guard-shipped.log`, `guard-fixed.log`):
   shipped `.scratch/wall983774/base/K58_wall_campaign/conquer.py` sha 61b4d7a2… returns
   status VERIFIED_UNSAT_BY_COVER with no proof or model. Its answer.json hash daabfc33…
   matches the member's exact record. With real base_sha injected, guarded f3f47cc8 instead
   raises ValueError `unsupported direct receipt status`, isolating status whitelist as the
   sole difference. Four control rows: shipped 3/4 (bad status accepted), guarded 4/4.
   `conquer.py:43` reuses any status with sufficient cached seconds; fix is OPEN-only reuse.
   The guarded code is present in two working copies, not in dist controller ZIP shipment.
   Current adaptive campaign cache is independently fixed: all 17 tests pass (notes#1).
   Reachable production receipts are only OPEN or VERIFIED_UNSAT, answers all OPEN, so no
   demonstrated historical closure arrived through this fail-open cache. The 3,066-parent
   ledger and 1.1M receipt corpus outside repo are not cleared by this small scan.
6. Termination/admission audit m4/d4 verified by rerunning its three reproduction scripts and
   the full guard suite. V1 drat-check failure still OPT_IN_EVIDENCE_BACKED; actual drat
   rc 0 success -> INCOMPLETE; bare UNSAT also OPT_IN; timeout/SIGKILL -> INCOMPLETE; treatment
   failure -> REJECT. Guard candidate: 11/11, including H7 native-LRAT VERIFIED and elaborated
   LRAT rejection at byte 533276 exactly matching the original receipt.
   N14/R11 verify with zero-byte proof through unit-propagation cores of 5/39 steps; this is
   formula VACUOUS_INPUT, not a checked DRAT proof. H7 empty proof correctly errors. The
   formulas are truly UNSAT, so there is no false UNSAT theorem here, only an evidence-level
   status/vacuity problem. Proposed narrow fix: use a["verify"] with rc 0 + s VERIFIED,
   classify by checker identity and log, drop bare UNSAT from CLOSED_STATUS, require log hash
   binding plus a zero-proof vacuity probe. H7/H8 native LRAT remains valid; H7/H8 DRAT
   evidence is pruned and cannot be replayed. 56 run_wall_300 records are OPEN, not CERTIFIED;
   case_queue uses strict -i and a checker timeout does not create closures.
7. m1/d1 accepted after independent reruns. `checks/checkpoint-identity.json` derived the
   boundary directly from the original 21-Nov index and raw certificate bytes: 87
   checkpoint-CERTIFIED cases locally available, 82 with both regenerated input and proof
   matching, five with `full_root=false -> true` mismatches, and 0 receipt-file matches.
   `checks/checkpoint-replay-82.log` gives 82 checked / 82 replayed / 0 failed / 0 unknown.
   `checks/m6-strict-replay-four.log` and m1's JSON validate four named leaves and both
   checkers: all 24 runs (16 strict default/-i, 8 lenient controls) passed with no warnings.
   The remaining 79,182 original checkpoint proofs and ten other closeout leaves were not
   replayed; no global checkpoint or closeout revalidation is asserted.
8. While recomputing that boundary, eight additional local receipts for checkpoint-OPEN
   cases appeared from other work. The identity script explicitly excludes them rather
   than treating the later, mutable global evidence directory as frozen. This does not
   change the 87-case historical comparison or the 82 freshly replayed selected IDs.
9. m3's clean forced rebuild passed all 110 `order.txt` modules, including Check,
   with 811 live axiom prints and 562 distinct names; all 511 Check targets resolve and
   axiom sets are only the standard ones. `checks/verify_lean_registry.py` and its JSON
   verify the clean-copy source identity and these gates. The copy uses all current
   sources byte-for-byte. The three tracked files `GapFamilies`, `TicketBudget`,
   `WallDelimitation` are NOT in order.txt. Independently recompiled at repo HEAD
   (`checks/lean-orphan-runtime.json`): all succeed and their 16 axiom prints are
   standard (`checks/lean-orphan-axioms.json`). They contain 25 declarations total,
   17 theorem/lemmas (one `mem_nb` is unprinted), NOT 25 theorems. The six gap-four facts
   cited in `results/gap4-2026-11-25/README.md` are present and kernel-clean, but only
   via this explicit standalone invocation, not via ordinary `bash lean/build.sh`.
   The old names `K58.uniform_child` and
   `K58.branch_of_balanced_no_small_arm_sender` are absent from current declarations;
   semantic substitutes are registered. Generated replay / `build.sh --replay` and a
   fresh upstream catalogue build were not performed. m3's first report incorrectly
   described 25 declarations as 25 theorems; after the coordinator counted them and
   rejected that wording, its revised report gives 8 defs + 17 theorem/lemmas and removes
   the historical-universal wording. Accepted 2026-12-01, after independent orphan
   compilation and registry tests. Swarm smx59ueb4 is finished with all four directions
   accepted, independently by exact tests in this workspace, not by report receipt.
