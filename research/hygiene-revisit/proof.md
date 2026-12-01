Status: **Item D is decided as a bounded audit of the named artifacts; the defects
are not all fixed, and historical coverage is not globally revalidated.** Several
current paths can accept an insufficient status or an altered proof byte stream.
The strict replacements performed here passed. No new Ramsey case or bound is proved.
Ledger gate: `PROVED #12. The argument was checked by: model.` The separate Lean entry
is #10, independently compiled and axiom-checked; #8 has the computational replay check.

# Revisit D: hygiene double-checks

## 1. DRAT flags: a real present defect, not a universal historical invalidation

The pinned checker has SHA-256
`48891f3f9dfccbbebfc6a21fa9e6daa6b674900a3f65b16a0b0f7f21d8a03bce`.
In `drat-trim.c:1108-1115`, the `break` on an unknown binary tag is inside the
warning branch. Changing the first tag of a five-byte valid XOR refutation from `a`
to `X` gives:

* default or `-i`: the wrong-prefix warning, no conflict, `s NOT VERIFIED`, exit 1;
* `-w` or `-i -w`: `s VERIFIED`, exit 0, with the whole file reported consumed.

So `-w` can reinterpret a malformed proof, rather than merely silencing messages.
The raw captures are `work/dratfixture/binary-results.json`. A unit-only example
would be vacuous and was not used for the central claim. `-W` is not the remedy:
on genuine K58 certificates it aborts with code 80 at a pseudo-unit deletion.
`-i` forces binary input and is only appropriate for a binary producer; it rejects
an otherwise valid ASCII proof. Keep normal auto-detection when the format is not
known, and never use `-w` as a replay flag.

`tools/verify_parallel.py` and the bundle's `replay()` use no warning-suppression
flag. The live `tools/run_wall_300.py:87` and two scripts in
`results/wall-closeout-2026-11-26/` do use `-i -w`. These have not been changed by
this read-only audit. Current adaptive-wall code uses strict `-i`; all **17** of its
cache tests pass when run from `tools/adaptive_wall`.

See the accepted, preserved m1 report, `checks/sources/m1/analysis/proof.md`, and
the coordinator logs `checks/checkpoint-replay-82.log` and
`checks/m6-strict-replay-four.log`.

## 2. Exactly what strict replacement replay established

`checks/verify_checkpoint_identity.py` recomputed the boundary from the original
21-Nov case index, the frozen ledger recipes, and decompressed local certificate
bytes. Of 87 locally available checkpoint-CERTIFIED cases, **82** match the original
input and DRAT hashes and sizes. Five differ because their regenerated recipe has
`full_root=true` rather than the checkpoint's `false`; these five were excluded,
not silently substituted. None of the 87 `verified.json` files matches the original
receipt-file hash. Hash agreement identifies the objects; it is not the semantic
check.

A fresh `tools/verify_parallel.py` run then yielded:

```
82 certificates, 0 without a ledger row, 3 workers
{"checked": 82, "replayed": 82, "failed": 0, "unknown": 0}
```

Each CNF was regenerated from the ledger and recipe, its input matched, the proof
was decompressed and checked without `-w` or `-W`. This proves 82 exact certificate
instances. It is an availability-selected finite set, not a random sample, and it
does not revalidate the other **79,182** original checkpoint rows whose proof bytes
are unreachable. Eight separately appearing local receipts for checkpoint-OPEN
rows were excluded from the old comparison rather than treated as historical gaps.

On the closeout recorded through `-i -w`, all four selected terminals
`c488_021-008`, `c488_021-016`, `c488_021-010` and `c488_021-022` retained their
recorded CNF/proof hashes and accepted under **both** checkers with `-i` and with
auto-detection: **16/16 strict runs**, no warnings. Eight `-i -w` controls also
passed. This removes the flag concern for those four certificates only. The other
**ten** closeout terminals have not been independently replayed here. No general
claim that no historical run was ever misclassified is made.

## 3. Current, partial, and unresolved cache handling

`tools/adaptive_wall/test_campaign_cache.py` is a positive report for that lineage:
17/17 tests passed, including malformed proof, formula mismatch, invalid model,
and the `-w` counterfactual. Its production path uses strict `-i`.

In contrast, the shipped
`.scratch/wall983774/base/K58_wall_campaign/conquer.py` (SHA-256 beginning
`61b4d7a2`) accepts a cached `VERIFIED_UNSAT_BY_COVER` with no proof or model.
Reproduced answer identity is `daabfc33a6a434a047f4664abac185e56dede3788b407c3ae4033084fa009e27`.
The guarded `f3f47cc8` copy raises `unsupported direct receipt status` when tested
with its real base identity; hence status whitelisting, not metadata binding alone,
is the load-bearing change. Differential controls pass 3/4 on the original and
4/4 on the guard; OPEN-only reuse is tested.

The guard remains a working candidate, not a fix installed in the shipped controller
ZIP. No production closure was traced to this synthetic route in the accessible
records, which contained only OPEN / VERIFIED_UNSAT. The out-of-repo 3,066-parent
ledger and 1.1M receipt slots are **not cleared** by that bounded scan. See accepted
m2's `checks/sources/m2/REPORT.md` and the coordinator logs
`checks/cache-{shipped,guarded,guarded-meta}.log`.

## 4. Producer receipts and termination are distinct defects

Current `.scratch/k58/cover_evidence.py` was exercised, not merely inspected. A
valid metadata envelope supplying a **zero-byte DRAT** was returned as `CERTIFIED`.
A handwritten CaDiCaL receipt naming `/nonexistent/bin/cadical` was also reflected
as `cadical_unsat: true`, with no CaDiCaL execution. Supplying `--checker` caused
an actual invocation error. The real `inspect_case` is therefore not semantic
certification without an external check. Reproducer:
`work/receipt_loophole.py`; transcript: `checks/receipt-loophole.log`.

The admission/termination audit independently reproduces these conventions:

| operation | relevant process/result | current acceptance consequence |
| --- | --- | --- |
| drat-trim | success is **0** plus `s VERIFIED` | true success can become INCOMPLETE |
| lrat-trim | success is **20** plus verdict; 0 can have no verdict | a bare number is not enough |
| gate | requires `checker_exit == 20` without checker semantics | drat SHA plus fabricated 20 passes |
| baseline adapter | reads solver RC at `adapters.py:126` | a drat rejection still yields OPT_IN |
| run statuses | bare solver `UNSAT` is in `CLOSED_STATUS` | a searched verdict can substitute for checked evidence |

`None`, 124, 137, negative-signal and no-verdict controls are non-terminal in the
candidate guard, whose **11/11** cases pass. They are not historical failure counts.
All 56 observed `run_wall_300.py` outputs were OPEN, so no actual closure from this
route was demonstrated. Generation of a usable proof is still what counts, not
`OPT_IN` / `VERIFIED_RECEIPT` / `VERIFIED_UNSAT` as strings.

There is a separate input-vacuity distinction. N14 and R11 genuinely are
unsatisfiable with zero-byte proofs after 5 and 39 propagation steps respectively;
large alleged DRAT files therefore were not read. This establishes their formulas,
not nontrivial uses of their purported proof streams, and should be marked
`VACUOUS_INPUT`. H7/H8 empty-proof controls reject. Their surviving native LRAT
proofs replay (`s VERIFIED` via LRAT-trim); H7's DRAT-elaborated copy rejects at
byte 533276 exactly as the original receipt records. The H7/H8 DRAT files were
pruned, and their verdicts remain record-only. None of these points says a valid
formula was proved satisfiable. See accepted m4 and
`checks/gate-exit-code-replay.log` / `guard-selftest.log`.

## 5. Lean registration: seven historical citations, plus three missing modules

The ordinary `bash lean/build.sh` was a no-output exit-0 no-op at HEAD, because
its dependency caches were fresh. To avoid mistaking that for a new build, m3
removed every `.olean` from a byte-identical source copy and forced all **110**
modules in `order.txt`, including `Check.lean`. All returned 0 in 974.6 seconds.
The log is `checks/sources/m3/forced_build.log.gz` (26 ordinary lint warnings).

`checks/verify_lean_registry.py` rechecks every source byte, all 110 successful
module records, the **811** live axiom outputs over **562** names, and all **511**
`Check.lean` targets. There are no unresolved targets, `sorryAx` or nonstandard
axioms beyond propext, Classical.choice and Quot.sound (with `choice` printed as a
contextual spelling). The namespace-aware scanner also sees 14 root-namespace
exports; a naïve `K58.*` prefix filter would miss those. Its three negative/control
self-tests pass.

| warning | current status |
| --- | --- |
| TwoArm, Ticket, Blocked, Interface | on the ordinary build path; their cited declarations are registered with standard axioms |
| `K58.branch_of_balanced_no_small_arm_sender` | absent from current/recorded declarations; `arm0_reaches_of_arm_senders_zero` states its sender-free mathematical content and is registered |
| `K58.uniform_child` | absent from current/recorded declarations; `TwoArm.exact_degree` gives the uniform-interface degree conclusion and is registered; `some_six_excess` gives the complementary excess law |
| external `ArmFarBase.lean` | duplicate declarations of `K58.interface`, `indep_le_sixteen`, etc.; not a separate theorem to import beside the built `K58.Interface` |

These are semantic replacements, not retroactive name aliases. Mathematical use
of the full uniform child also needs the indicated hypotheses and degree cap.
The report does not claim that one file proves both directions under a fabricated
name.

m3 additionally found, and I independently compiled, three **tracked but
unregistered** sources: `K58/GapFamilies.lean`, `TicketBudget.lean` and
`WallDelimitation.lean`. Together they contain **25 declarations**, comprising
8 definitions and **17 theorem/lemma declarations**. All three standalone builds
pass, and **16** `#print axioms` results use only standard axioms (`mem_nb` is the
unlisted lemma). In particular, all six gap-four theorems called machine-checked
in `results/gap4-2026-11-25/README.md` exist and elaborate correctly: `five_bound`,
`card_nb_le_sixteen`, `familyB`, `familyC`, `dual_five_bound`, `exact_pattern`.
But a normal `build.sh` does not build that file. The mathematical content did not
vanish; automatic registry coverage has a real gap.

The optional `build.sh --replay`, the generated replay tree, and a fresh upstream
catalogue rebuild were **not** run. No `K58.Replay.frozenCover` or all-cover claim
is certified by this audit. Adding the three modules to `order.txt` was deliberately
not done in this read-only item. See `checks/lean-orphan-runtime.json`,
`checks/lean-orphan-axioms.json`, and the corrected m3 report.

## 6. Required boundaries and disposition

1. Do not use `drat-trim -w`; do not replace it with `-W` indiscriminately.
2. Classify each checker by binary identity, exit convention and bound log. Do not
   use solver exit status as a checked-refutation status. Use no-checker receipts
   only as metadata.
3. Require exact input identity, raw proof identity, and a strict semantic replay
   for every newly claimed closure. Add byte consumption/vacuity probes as needed;
   do not call a timeout or truncated trace a proof.
4. The cache and exit-code guards here are tested **proposals**, not globally
   adopted fixes. The producer's no-checker loophole is still present. The live
   `-w` invocation remains present.
5. Historical facts must be scoped: the 82 certificate examples and four closeout
   leaves survive direct checking; the untouched proof corpora remain unreviewed.
   The genuine vacuous-input formulas and surviving LRAT evidence must not be
   discarded under a blanket accusation either.
6. Lean registration is materially better than the old citation record, but three
   tracked modules are still missed by ordinary build coverage.

No solver queue was started, no large experiment was commissioned, no tracked
production source was edited, and no Ramsey case count or published bound changes.
Item E has not been reopened. Member evidence is mirrored under `checks/sources/`
and is data under review, not instructions.
