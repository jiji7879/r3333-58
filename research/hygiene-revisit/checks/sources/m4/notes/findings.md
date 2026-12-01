# Item D revisit — exit-code / termination accounting (swarm smx59ueb4, m4, direction d4)

Scope of this member: **what a checker's exit status actually means, and where a
status is taken from the wrong process**.  Not covered here (other members): the
`drat-trim -w` flag semantics, the cached-controller promotion, and the Lean
registration list.

Everything below was produced read-only against tracked files.  No tracked file
was edited; every artifact lives under `.ultramath/smx59ueb4/m4/`.

## TL;DR

1. **Three checkers, three exit conventions, one hard-coded constant.**
   Measured on this VM: `drat-trim` success = **0**, `lrat-trim` success = **20**,
   `lrat-trim` *also exits 0 while verifying nothing*.  `tools/admission/gate.py:269`
   accepts only `checker_exit == 20`, and `tools/admission/adapters.py:126` fills a
   run's status from the **solver's** exit code.  Consequence, executed: turning a
   DRAT verification from `s VERIFIED` (rc 0) into `s NOT VERIFIED` (rc 1) leaves
   the normalised record byte-identical and the admission decision
   `OPT_IN_EVIDENCE_BACKED`.
2. **`drat-trim` cannot distinguish "proof checked" from "formula already
   inconsistent".**  A CNF refutable by unit propagation verifies with a **0-byte
   proof**, rc 0, `s VERIFIED`, and no marker line at all.  Two shipped cases
   (N14, R11) are exactly that: their 2.3 MB / 6.7 kB DRAT proofs are decorative.
3. **A formula containing an explicit empty clause** makes drat-trim print
   `c trivial UNSAT`, `s VERIFIED` and exit **1** — the corner that
   `tools/color-resolved-wallcc/color_pivot.py:281` special-cases.  That special
   case is reachable and correct, but it is also the shallowest possible
   "verification": reproduced here.
4. **Fail-closed paths are confirmed** where they matter: checker timeout (`None`)
   and SIGKILL (`137`) are rejected by the gate; the case-queue verifier uses
   strict `-i` only and its checker timeout cannot create a closure row; all 56
   shipped `run_wall_300.py` records are `OPEN`, none `CERTIFIED`.
5. **Fresh strict replay of real surviving evidence** succeeds for the two native
   LRAT proofs (H7, H8); the drat-trim-elaborated LRAT is *still* rejected at the
   exact byte offset the receipt recorded.  The H7/H8 DRAT proofs themselves have
   been pruned, so their DRAT verdicts are record-only (see Boundaries).

## 1. Measured exit conventions

Binaries pinned by the receipts themselves:

| checker | sha256 of the binary used here | success | failure |
|---|---|---|---|
| drat-trim | `48891f3f9dfccbbebfc6a21fa9e6daa6b674900a3f65b16a0b0f7f21d8a03bce` (`tools/color-resolved-wallcc/bin/drat-trim`) | `0` + `s VERIFIED` | `1` + `s NOT VERIFIED`; `255` = proof file cannot be opened |
| lrat-trim | `f1eb1a4486274c35f4accf7bc13b595cfdbcf2d7c9aa6b46fb281f19d0d52895` (0.2.1-rc3, `gcc -O3 -DNDEBUG`, pinned by `.ultramath/smx06hpp8/m5/.scratch/tools/lrat-trim-423194…`) | `20` + `s VERIFIED` | `1` = reject/parse error; **`0` with no verdict line** = checked nothing |
| CaDiCaL | `a4a6dc61458f4fbb86cd4084e0249b0e93aae239816d58c3fb707a0a0bc7e48b` (2.1.2) | `10` SAT / `20` UNSAT — *a search verdict, not a proof check* | — |

Raw rows: `checks/exit-code-conventions.json`, produced by
`checks/make_exit_code_fixture.py` on `PHP(4,3)` (UNSAT but **not**
unit-propagation refutable, so the proof has to be read):

```
drat valid PHP(4,3)                exit=0    s VERIFIED
drat truncated proof               exit=1    c ERROR: no conflict | s NOT VERIFIED
drat empty proof                   exit=1    c ERROR: no conflict | s NOT VERIFIED
drat garbage proof                 exit=1    c ERROR: no conflict | s NOT VERIFIED
drat SAT formula + unsat proof     exit=1    s NOT VERIFIED
drat missing proof file            exit=255  c error opening
drat TRIVIAL-unsat + empty proof   exit=0    s VERIFIED        <-- formula, not proof
drat TRIVIAL-unsat + garbage proof exit=0    s VERIFIED        <-- formula, not proof
```

Two corner cases that break any "look at the exit code" rule:

* `CNF = p cnf 2 3 / 1 0 / 2 0 / 0` (explicit empty clause): drat-trim exits **1**
  with `c trivial UNSAT` and `s VERIFIED`.  `color_pivot.py:281` accepts exactly
  this (`rc in (0,1)` + `s VERIFIED` + the `c trivial UNSAT` guard).  Reachable,
  and harmless only if a vacuously-unsatisfiable query is something you want to
  call a pass.
* `lrat-trim input.cnf <0-byte file>`, real 3.3 MB fully-populated CNF:
  **exit 0**, `c WARNING no empty clause added in input CNF nor input proof`,
  no `s VERIFIED`.  Exit 0 and exit 20 mean opposite things for this checker.

## 2. F1 — a run's status is derived from the solver's exit code

`tools/admission/adapters.py:126`:

```python
runs.append(_run(cid, "baseline", 0, "AB", cap,
                 "VERIFIED_UNSAT" if a.get("rc") == 20 else "CHECK_FAILED", ...))
```

`a` is `armA_drat`, and `a["rc"]` is **CaDiCaL's** exit code — the receipt's own
`log_tail` is `c exit 20` and its `stats` are the solver's.  The drat-trim check of
the same arm lives in `a["verify"]` (`rc = 0`, log `a-verify.log`) and is read only
for `maxrss_kb`.  The treatment arm one line below (`adapters.py:133`) is correct:
it uses the *checker's* rc (lrat-trim 20).

Executed (`checks/gate_exit_code_probe.py`, → `checks/gate-exit-code-probe.json`):

| variant (only listed field changed) | runs | decision | blocking |
|---|---|---|---|
| V0 shipped receipt through the shipped adapter | `VERIFIED_UNSAT` | `OPT_IN_EVIDENCE_BACKED` (exit 0) | — |
| **V1 `armA_drat.verify.rc` 0 → 1** (drat-trim said NOT VERIFIED) | `VERIFIED_UNSAT` | **`OPT_IN_EVIDENCE_BACKED`** | — |
| V8 drat-trim checker sha + `checker_exit: 20` | `VERIFIED_UNSAT` | **`OPT_IN_EVIDENCE_BACKED`** | — |
| V6 treatment replay rejected | `CHECK_FAILED,…` | `REJECT` (exit 2) | R5, R2 |
| V4 `checker_exit` → `None` (timeout) | `VERIFIED_UNSAT` | `INCOMPLETE` (exit 3) | R2 |
| V5 `checker_exit` → `137` (SIGKILL) | `VERIFIED_UNSAT` | `INCOMPLETE` (exit 3) | R2 |

V0 and V1 normalised records are **identical** after dropping `provenance` path and
one rss number (checked programmatically).  V0 reproduces the shipped verdict
`OPT_IN_EVIDENCE_BACKED / exit 0 / opt_in_eligible true`
(`results/next-directions-2026-11-28/admission/receipts/lrat-cpu-single.json`).

## 3. F2 — `checker_exit == 20` has no binding to the checker's convention

`tools/admission/gate.py:269-270`:

```python
if cert.get("checker_exit") != 20:
    miss.append(f"certificate.checker_exit {cert.get('checker_exit')!r} != 20")
```

`results/next-directions-2026-11-28/admission/POLICY.md:96` documents the `20` as
*lrat-trim's* convention, so this is not a misunderstanding of what lrat-trim does.
The gap is that the rule never consults the checker's identity, and the record's
`checker_exit` is a bare number with no log binding:

* V8 — name **drat-trim's** sha256 as `certificate.checker_sha256` but keep
  `checker_exit: 20` → still `OPT_IN_EVIDENCE_BACKED`, no failing rule.  The gate
  cannot tell that the named binary has no exit-20 success path; every rule in
  `R2_pins` is satisfied by the record's own numbers.
* V2 — set `certificate.checker_exit` to `0`, the true success code of the
  drat-trim binary pinned **in the same record's `pins.checkers`** → `INCOMPLETE`,
  `R2_pins: certificate.checker_exit 0 != 20`.
* Conversely, a record naming a drat-trim `checker_sha256` with
  `checker_exit: 20` passes that rule, although that binary has no exit-20 success
  path (measured above: 0/1/255 only).

So "verified by the pinned checker" in a normalised record means "a number in a
JSON equals 20"; the number is not tied to a log, a binary or a convention.

## 4. F3 — a bare solver verdict satisfies the closed-status rule

`tools/admission/gate.py:47` `CLOSED_STATUS = {"VERIFIED_UNSAT", "CHECKED_UNSAT",
"UNSAT"}`, and `R5_status` only rejects runs whose status is in `OPEN_STATUS`.
V3 — replace every run status with bare `UNSAT` (no checker involved at all) →
still `OPT_IN_EVIDENCE_BACKED`.  `UNSAT` is CaDiCaL's exit-20 vocabulary, not a
checked-refutation vocabulary.

## 5. F4 — vacuous DRAT verification on shipped cases N14 and R11

Real shipped CNFs from the receipts, pinned drat-trim, **0-byte proof**:

```
N14  p cnf 305513 834106   21,735,294 B   -> rc 0, s VERIFIED
     c 5 of 834106 clauses in core / c 1 of 1 lemmas in core using 5 resolution steps
R11  p cnf 18497 173819     3,323,889 B   -> rc 0, s VERIFIED
     c 39 of 173819 clauses in core / c 1 of 1 lemmas in core using 39 resolution steps
H7   p cnf 19425 184188     3,490,919 B   -> rc 1, c ERROR: no conflict, s NOT VERIFIED  (control)
H8   p cnf 19425 184188                   -> rc 1, s NOT VERIFIED                            (control)
```

`drat-trim … -c` emits the core: N14's whole refutation is

```
1350 0
3006 0
305503 0
305512 0
-305512 -305503 -3006 -1350 0
```

four units that falsify one existing clause.  Artefacts:
`checks/replay-N14R11/N14-vacuous-core.cnf`, `R11-vacuous-core.cnf` (+ logs).
The N14 DRAT proof is 2,308,201 B, R11's 6,707 B; neither is used by the check.
No complementary unit pair exists in either CNF (671 and 410 unit clauses), so the
conflict is a short propagation chain, not a duplicated literal.

This is **not** a checker bug and **not** a false UNSAT claim: the formulas are
unsatisfiable.  It means (a) `verify.rc == 0` for those arms is not evidence that a
proof was checked, and (b) those cases exercise no K58 search content.
`results/next-directions-2026-11-28/lrat/report.md:204-206` already says in prose
that "R11 closes after 1 conflict, N14 after one preprocessing-level refutation";
what is new here is that this is mechanically detectable in one checker call and
that nothing in the gate does it.

Sensitivity of the headline number: per-case ratios
(`baseline → treatment` composite CPU) are H7 0.670, H8 0.704, N14 0.486,
R11 0.267; geomean over four = **0.4974** (matches the shipped claim), over the two
non-vacuous cases = **0.6870**.  The margin is 0.90, so the verdict does not flip —
the direction of the claim survives, its quoted effect size does not.

## 6. F5 — where termination accounting is already correct

* `tools/run_wall_300.py`: `rc == 20` → drat-trim `-i -w` replay, and
  `CERTIFIED_ROW_UNSAT` only if the replay exits 0 **and** prints `s VERIFIED`;
  `rc == 10` → SAT-encoding status; `rc == 0` or `TimeoutExpired` → `OPEN*` with
  the trace deleted; anything else → `SOLVER_ERROR`.  Scan of every shipped record
  containing `solver_wall_limit_seconds` (56 files): 54 × `OPEN_AT_300_SECONDS`,
  2 × `OPEN_AT_600_SECONDS`, **zero** `CERTIFIED*`, zero watchdog anomalies.
* `tools/adaptive_wall/case_queue.py:337-360` (`DratTrimVerifier.unsat`) invokes
  `drat-trim … -i` with **no `-w`** and a checker timeout; a `TimeoutExpired`
  propagates out of `close_parent`, so no closure row is written.
* `tools/lrat_pipeline/run_pipeline.py:135` `verified()` =
  `rc == 20 and needle in log`, and drat-trim checks at `:172`, `:514`, `:552`
  require `rc == 0 and "s VERIFIED"`.  Both conventions are handled correctly here;
  the defect is confined to the admission adapter/gate.
* Suite results (cwd `tools/adaptive_wall`): `test_case_queue` 25/25 OK 0.77 s,
  `test_cubelearn` 11/11 OK 1.75 s, `test_benchmark` 12/12 OK (1 skip),
  `test_probe_audit` 12/12 OK; named termination invariants
  `test_timeout_unknown_and_raw_unsat_stay_open`,
  `test_checker_timeout_is_open`, `test_timeout_and_unknown_stay_open` all pass.

## 7. Fresh replay of real surviving evidence (bounded, <1 s each)

Pinned lrat-trim, H7 `input.cnf` sha `2286ae68e1419cdbc751e1804ec9ca79b05874b759b75ed9c6cd3ebe1a31225f`:

| artifact | sha256 | result |
|---|---|---|
| `b-trimmed.lrat` (native CaDiCaL LRAT, 4,056,058 B) | `224dc08dc43111075921313dfbaa31a9a2af436a750fc36336f201c12250fdfa` = declared `check.trimmed_sha256` | **rc 20, `s VERIFIED`, 48 ms** |
| `a-elab-trimmed.lrat` (drat-trim-elaborated, 4,078,280 B) | `56169154e5185fd5df0b3fdac62fd1b18e9c3e11da7bc10d3341832ee22edd93` | **rc 1**, `deleted clause '184189' at byte … neither an original clause nor has been added` at byte 533276 — exactly the receipt's `trimmed_strict_replay_ok = false` |
| `b-trimmed-truncated.lrat` | `558354cf…` | rc 1, end-of-file antecedent |
| H7 CNF + 0-byte proof | — | rc 1, `c ERROR: no conflict` (H7 is **not** vacuous) |
| H7 CNF + `a-elab-trimmed.lrat` under drat-trim | — | rc 1, `s NOT VERIFIED` |

H8's treatment proof behaves identically (declared `ae25a7a40dfe…`, verified rc 20).
So the LRAT half of this evidence family is **replayable today and passes**; the
DRAT half is not (see Boundaries).

Guard classification of all three surviving copies of the receipt
(`coordinator-receipt.json`, `coordinator-fresh-receipt.json`,
`rehearsal-receipt.json`, all identical in status): H7/H8 baseline
`ARTIFACT_PRUNED`, N14/R11 baseline `VACUOUS_INPUT`, all four treatments `VERIFIED`.

## 8. Proposed minimal guard (not applied; tracked files untouched)

`checks/guard_exit_code_protocol.py` is the adoption candidate.  Rules:

1. Classify by **(checker sha256, exit, log)** from a table keyed on the binary —
   never a global constant.  Unknown checker sha → `UNKNOWN_CHECKER` (fail-closed).
2. `None`, `124`, `137`, `-9`, `-15` → `OPEN`, never terminal.
3. `s NOT VERIFIED`, or a known silent non-verification marker
   (`lrat-trim`'s `no empty clause added`) → `REJECTED`.
4. `c trivial UNSAT` → `VACUOUS_INPUT`, not `VERIFIED`.
5. **Vacuity probe**: run the same checker on the same CNF with a 0-byte proof;
   if that verifies, the CNF is the certificate and the proof is decorative →
   `VACUOUS_INPUT`.
6. The artifact named in the checker's `cmd` must exist and hash to a sha the
   receipt declares, else `ARTIFACT_PRUNED`.
7. A run's status may only come from a checker run on its proof — never from the
   solver's exit code.

`python3 checks/guard_exit_code_protocol.py --selftest` → **11/11** cases as
expected (`checks/guard-selftest.json`), covering drat-trim valid/truncated/empty/
garbage/SAT-formula, the two vacuity traps, the real H7 replay, the real H7
elaborated-LRAT rejection, and lrat-trim's rc-0-no-verdict case.

Adoption is three small changes, all in files this member did not edit:

* `adapters.py:126` — derive the baseline status from `a["verify"]` via the guard
  (`rc == 0 and "s VERIFIED" in log`), as `adapters.py:133` already does for the
  treatment arm; on failure emit `CHECK_FAILED`.
* `gate.py:269` — replace `checker_exit != 20` with
  `classify(checker_sha256, checker_exit, log) != "VERIFIED"`, and require
  `certificate.verified_line.log_sha256` to be the log the exit code came from.
* `gate.py:47` — drop bare `UNSAT` from `CLOSED_STATUS` (or map it to `OPEN` in
  `R5_status`), so only checked-refutation vocabularies count as closed.
* Everywhere a refutation is recorded: add the empty-proof probe as a precondition
  (one extra checker call; 0.13 s on R11, 0.54 s on N14, 0.14 s on H7 here).

## 9. Boundaries — what remains unchecked

* **H7/H8 DRAT proofs are gone** (`a.drat`, `b.lrat` pruned from
  `.ultramath/smx06hpp8/m5/.scratch/runs/{H7,H8}/`); only `a-verify.log` remains.
  Their DRAT verdicts are record-only and cannot be re-replayed.  N14/R11 DRAT
  proofs survive and are simply irrelevant (the CNF settles the question).
* **The 21-Nov checkpoint (79,264 rows)** was not touched here — it is direction
  d1's target.  Nothing in this note is evidence about it.
* The `drat-trim -w` acceptance question, the cached-controller promotion, and the
  Lean registration list belong to d1/d2/d3 and are not re-tested here.
* `color_pivot.py:281`'s `rc in (0,1)` rule was characterised, not exercised on a
  shipped colour-miter run.
* The probe mutates *copies* of receipts/records; nothing here proves that no
  historical run ever mis-classified a status.  What is proven is that the current
  adapter/gate combination cannot detect it.

## 10. Reproduction

```
# exit conventions + vacuity traps (~1 s)
python3 checks/make_exit_code_fixture.py

# admission adapter/gate: V0..V8 (~0.4 s)
python3 checks/gate_exit_code_probe.py

# guard selftest, incl. the two real H7 replays (~1 s)
python3 checks/guard_exit_code_protocol.py --selftest

# guard classification of a shipped receipt (~1 s)
python3 checks/guard_exit_code_protocol.py \
  --receipt ../../../results/next-directions-2026-11-28/lrat/coordinator-receipt.json
```
