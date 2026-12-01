# D1 — drat-trim `-w`, current call sites, and a strict replay of old evidence

Member m1, swarm `smx59ueb4`. Everything below was executed in this VM; every
number is from a log in `out/` or reproducible by the scripts in `fixtures/`.
No tracked file was modified; the checkpoint and other members' artifacts were
only read.

## 1. Bottom line

1. `drat-trim -w` is **not** message-only in the checker this project pins. In
   binary parse mode the `break` that stops reading a proof at an unrecognised
   tag byte sits *inside* the warning branch, so `-w` makes the checker discard
   the bad byte and keep parsing. Reproduced: a 5-byte proof with one corrupted
   tag byte is `s NOT VERIFIED` (rc 1) with `-i` and `s VERIFIED` (rc 0) with
   `-i -w` — and the full-stream byte count still reads 5/5, so "the checker
   consumed the whole proof" does not catch it.
2. The 21-Nov checkpoint does **not** depend on that: its replay path
   (`tools/verify_parallel.py`, and `cover_evidence.py replay` in the bundle)
   calls the checker with **no warning flags at all**. Its metadata hashes all
   check out, and every case I could reconstruct from the same ledger row and
   recipe replays strictly today (82/82).
3. The one closure record in the tree that *was* produced through `-i -w`
   (`results/wall-closeout-2026-11-26`, 14 terminals) survives a strict re-run
   on the 4 terminals I could afford: 4/4 `s VERIFIED` with `-i` and no `-w`,
   with the recorded artifact hashes. 10 terminals remain un-replayed here.
4. `-W` is **not** a usable strict flag: it kills every real certificate at a
   warning site whose message is only printed under `-v` (rc 80, no text), so
   the only safe gate is "no `-w`, no `-W`, require `rc == 0` and the verdict
   line", plus optional byte accounting.

## 2. Tooling identity (what "the checker" is here)

| item | sha256 |
| --- | --- |
| checker binary used for every test below | `48891f3f9dfccbbebfc6a21fa9e6daa6b674900a3f65b16a0b0f7f21d8a03bce` |
| drat-trim C source used to explain the behaviour | `d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee` |
| `drat-trim` recompiled from that source | `3786ee7a25ec91f48a9608b4d21d0be43af514eb74466e04561fd2bb71eb0cbe` |

The same binary `48891f3f…` is at `.scratch/satcheck/bin/drat-trim`,
`tools/selfcontained/wallcc/bin/drat-trim`, `tools/selfcontained/wallcc/tools/drat-trim`,
`tools/color-resolved-wallcc/bin/drat-trim`, `tools/color-resolved-wallcc/tools/drat-trim`,
inside `dist/k58-solver.zip` (`k58-solver/bin/drat-trim`), and it is the
`checker_sha256` recorded in all 87 K58 `verified.json` receipts checked.
The source `d834b649…` is at `work/k54cut/src/drat-trim.c` (same file in
`results/joint-clause-case0-2026-11-27/package/tools/drat-trim.c`); header says
"Last edit: April 21, 2024", which is the checkpoint's pinned "drat-trim at
2e3b2dc" era.

Source ↔ binary tie: the recompiled binary has the **same size** (56,224 bytes),
differs in 3,234 bytes (build id/paths), contains the same distinctive message
strings, and agrees with the shipped binary on **all 90 fixture cells**
(`fixtures/run_matrix.py`, `out/matrix_satcheck.jsonl` vs
`out/matrix_recompiled.jsonl`, 0 differences). So the C code cited below is a
faithful model of the shipped checker.

## 3. The `-w` failure, reproduced from bytes

Fixture (`fixtures/make_fixtures.py`), formula = 2-variable XOR obstruction
`(1 2)(-1 2)(1 -2)(-1 -2)`; valid binary proof of UNSAT = `61 04 00 61 00`
(`a 2 0`, `a 0`); tampered proof = `58 04 00 61 00` (first tag byte `a`→`X`).

```
$ drat-trim fixtures/inputs/xor.cnf fixtures/inputs/xor-tagtamper.bin -i
c WARNING: wrong binary prefix, stop reading proof
c ERROR: no conflict
s NOT VERIFIED                                   rc=1
$ drat-trim fixtures/inputs/xor.cnf fixtures/inputs/xor-tagtamper.bin -i -w
c finished parsing, read 5 bytes from proof file
c 2 of 3 lemmas in core using 5 resolution steps
s VERIFIED                                       rc=0
```

Explanation, `work/k54cut/src/drat-trim.c:1108-1115`:

```c
if (S->binMode == 1) {
  int res = getc_unlocked (S->proofFile);
  if      (res == EOF) break;
  else if (res ==  97) del = 0;        /* 'a' */
  else if (res == 100) del = 1;        /* 'd' */
  else {
    if (S->warning != NOWARNING) {
      printf ("\rc WARNING: wrong binary prefix, stop reading proof\n"); break; }
    if (S->warning == HARDWARNING) exit (HARDWARNING); }
  S->nReads++; }
```

The `break` is inside the `if`: with `-w` (`NOWARNING`) there is no break, the
unknown byte is dropped and the rest of the stream is re-parsed as literals.
The proof that gets accepted is *not* the byte string that was stored; it is a
re-interpretation of it. Note `S->nReads++` runs either way, so the proof file
is reported as fully consumed (5/5) — byte accounting is necessary but **not
sufficient**; the absence of `-w` is the load-bearing part.

The repo's own adversarial fixture agrees. `tools/adaptive_wall/test_campaign_cache.py`
(via copies in `fixtures/cache_test/`, checker symlinked at the path it expects):

```
Ran 17 tests in 1.608s
OK
```

including `test_corrupt_binary_tag_rejected_despite_warning_suppressed_control`,
which asserts the `-i -w` control is accepted (rc 0, `s VERIFIED`) and that the
production callback `campaign_cache.strict_check_drat` (`-i` only) plus the cache
loader reject the same bytes.

### Which warning sites change behaviour, not just text

From the same source, the `-w`-sensitive control flow is exactly these four:

| line | warning | what lives inside the branch |
| --- | --- | --- |
| 1113 | `wrong binary prefix` | `break` — stop reading the proof |
| 1130 | `early EOF of the input formula` | `fileLine = 0; fileSwitchFlag = 1;` — switch from CNF to proof |
| 1170 | `backward mode ignores deletion of (pseudo) unit clause` | `del = 0; size = 0; continue;` |
| 1183 | `deleted clause on proof line … does not occur` | `goto end_delete` |

Message-only sites: 637, 678, 811, 1161, 1240. Line 810/811 is the interesting
one: the "ignoring deletion instruction" warning text is gated on `S->verb`,
but `exit (HARDWARNING)` at 811 is not — see §5.

Fixtures for the other sites:

* `xor-truncated.cnf` (header promises 4 clauses, file has 3) with an ASCII
  proof: default **accepts** it ("WARNING: early EOF of the input formula"),
  `-w` accepts silently, `-i -W` aborts rc 80. With a *binary* proof the same
  truncated CNF crashes the checker (SIGSEGV, rc -11) under every flag set.
  A truncated CNF is therefore not rejected by the verdict line alone.
* deletion of a clause that never occurs (`xor3` fixture): accepted with a
  warning under default and under `-w`; the verdict does not change, but the
  `-w` path walks the hash/active bookkeeping instead of skipping the line.
* `xor-valid.drat` (ASCII proof) is **rejected** by `-i` and accepted by default
  and by `-w`: forcing binary mode is not a free strictness upgrade. Use `-i`
  only for proofs whose producer writes binary DRAT (kissat does).

## 4. Current `-w` call sites, and what they can certify

| site | flags | role | verdict |
| --- | --- | --- | --- |
| `tools/verify_parallel.py:60` | none (`[checker, cnf, proof]`) | the 21-Nov checkpoint replay | strict |
| `cover_evidence.py` `replay()` (`11911dba…`, all bundle copies) | none | bundle replay / `verify` command | strict |
| `tools/color-resolved-wallcc/campaign.py:166-192` | `-i -t <lim>`, `-w`/`-W` refused | current engine | strict + byte accounting |
| `tools/run_wall_300.py:87` | `-i -w` | live per-row certification driver (`CERTIFIED_ROW_UNSAT`) | **lenient** |
| `results/wall-closeout-2026-11-26/check_m6_all_terminals.py:33` | `-i -w` | produced `m6-all-terminal-proofs-coordinator-replay.json` (14 terminals) | **lenient record, strict re-run possible** |
| `results/wall-closeout-2026-11-26/check_m6_subtree.py:30` | `-i -w` | same closeout, larger subtree | **lenient** |
| `tools/color-resolved-wallcc/test_native_leaf.py:60` | passes `-w` | negative control asserting `check_trace` refuses it | test only |
| `raw_glue.py:43` (untracked extraction, sha `47ba8d15…`) | `-i -w` | old 10k-batch bundle | historical |
| `cover_proofs.py` rev `2cd03fab…` | `-i -w` | old 10k-batch bundle | historical |
| `cover_proofs.py` rev `43432b41…` | `-i` | patched copy (`tools/preferred_wall/strict-cover_proofs.patch`) | strict |
| `dist/preferred-cover-audit.zip` `K58_wall_10k_batches/cheap.py:96` | `-i` | shipped preferred-cover audit | strict (already patched) |

Notes.

* `cheap.py`, `cover_proofs.py`, `raw_glue.py`, `shared_conquer.py` are **not**
  in the tracked tree and not in the current `dist/k58-solver.zip`; the only
  copies are untracked extractions under `.ultramath/…` and the patches in
  `tools/preferred_wall/`. The one shipped copy I could inspect
  (`dist/preferred-cover-audit.zip`) is already `-i` only. So "`cheap.py` uses
  `-w`" describes the pre-patch revision, not the distributed one — recorded
  here as an unavailable-test boundary rather than a failure.
* `tools/run_wall_300.py` is the only *live* lenient driver in the tracked tree.
  I found no produced receipts of it in the tree (`CERTIFIED_ROW_UNSAT` occurs
  only in the tool itself), so no recorded closure depends on it today — but a
  future row certified through it would inherit the tag-tamper hole.
* The current engine already enforces the right rule and tests it
  (`campaign.py:169`, `test_native_leaf.py:60-64`).

## 5. `-W` is not a strict gate

`-i -W` on real kissat certificates: 6/6 K58 cases and 4/4 m6 terminals exit
**80** with no message and no verdict. Exit 80 is `HARDWARNING`
(`work/k54cut/src/drat-trim.c:54`), taken at line 811:

```c
if (S->warning != NOWARNING) {
  if (S->verb) { printf ("\rc WARNING: ignoring deletion instruction …" ); … } }
if (S->warning == HARDWARNING) exit (HARDWARNING);
```

Real proofs delete clauses that have become pseudo-units; with `-W` that is a
fatal error, and without `-v` it is fatal *silently*. So `-W` over-rejects every
real certificate, and a wrapper that keyed on stderr text would still see
nothing. `-w` and `-W` are both wrong; they are wrong in opposite directions.

Also confirmed: a CNF that itself contains the empty clause makes the checker
print `s VERIFIED` and exit **1** (`c trivial UNSAT`, `sts` never assigned), which
is why `campaign.py:190-193` carves that case out and checks the CNF text
instead. My fixture `units.cnf` (unit contradiction) exits 0 normally;
`emptycnf.cnf` reproduces the carve-out exactly.

## 6. The 21-Nov checkpoint (79,264 certified rows)

Metadata layer is intact and self-consistent:

| artifact | recomputed sha256 | matches |
| --- | --- | --- |
| `release/2026-11-21-checkpoint/manifest.json` | `ce90ee33d7df…226fc1d` | README |
| `…/cases.jsonl.gz` | `8c8b4e005ba7…44f7267` | manifest |
| `.scratch/k58/case-ledger.jsonl.gz` | `d34e8b27689d…dc5c62ed` | `manifest.ledger_sha256` |
| row counts | 79,264 CERTIFIED / 2,144 LEGACY / 31,771 OPEN = 113,179 | README |

Replay path: `verify.json` is byte-for-byte the output format of
`tools/verify_parallel.py` (header `N certificates, M without a ledger row, K
workers`, 500-row progress lines, final `{"checked": …}`), which runs
`subprocess.run([checker, cnf, proof])` — **no flags**, so no `-w`, and mode
auto-detection (first bytes) rather than forced binary. `coverage.json`
(`"replayed": 0`) is the `cover_evidence.py` no-`--checker` output, i.e. the
coverage check, not the replay. So the checkpoint's closure claim does not rest
on any warning-suppressed invocation.

What could not be done: **the 79,264 certificate files are not in the tree**
(README: ~117 GB not transferred). The local evidence tree
`.scratch/k58/work/evidence` is a *later regeneration*: of the 87 cases whose id
is a CERTIFIED row, 82 match the row's input and proof hashes exactly, 5 differ
because the local recipe is `full_root: true` where the checkpoint recorded
`full_root: false`; and **0 of 87** local `verified.json` files hash to the
receipt hash the row records (`receipt.sha256`), so those receipt files are not
the checkpoint's originals.

What was done instead — a fresh strict replay of the checkpoint-identical
bytes for every case available:

* `tools/verify_parallel.py --bundle .scratch/k58 --evidence .scratch/k58/work/evidence
  --checker .scratch/satcheck/bin/drat-trim --only out/replay_ids_all82.txt --workers 3`
  → `82 certificates, 0 without a ledger row` / `{"checked": 82, "replayed": 82,
  "failed": 0, "unknown": 0}`, 46 s wall, 126 s CPU (`out/replay_verify_parallel_82.log`).
  Each of these regenerates the CNF from the ledger row + recipe and compares it
  to the checkpoint's recorded `input.sha256`, and compares the decompressed
  certificate to the checkpoint's recorded `proof.sha256`; both matched before
  the checker ran.
* My own driver (`fixtures/strict_replay.py`) with explicit flags on the 6
  smallest: `-i` → 6/6 accepted, `-i -W` → 0/6 (rc 80), auto → 6/6
  (`out/strict_replay_{i,auto,iW}.json`).

Remaining unchecked: 79,182 of the 79,264 rows have no locally reachable
certificate, so the checkpoint's own count is not re-established here — only the
mechanism (strict flags, strict verdict gate, hash-pinned checker and CNF
regeneration) and 82 cases drawn from it.

## 7. The one closure that was recorded through `-i -w`

`results/wall-closeout-2026-11-26/m6-all-terminal-proofs-coordinator-replay.json`
records 14 terminals with `returncode 0`, `verified true`, produced by
`check_m6_all_terminals.py` invoking `drat-trim <cnf> <proof> -i -w` with the
checker `dc0fb03e…` from `.ultramath/smwxbvh79/m6/checker/drat-trim`.

Strict replacement replay (`fixtures/m6_strict_replay.py`, artifacts verified
against the recorded `cnf_sha256`/`drat_sha256` before each run):

| terminal | `-i` (recorded checker) | `-i` (pinned `48891f3f…`) | no flags | `-i -w` |
| --- | --- | --- | --- | --- |
| c488_021-008 | rc 0 VERIFIED | rc 0 VERIFIED | rc 0 | rc 0 |
| c488_021-016 | rc 0 VERIFIED | rc 0 VERIFIED | rc 0 | rc 0 |
| c488_021-010 | rc 0 VERIFIED | rc 0 VERIFIED | rc 0 | rc 0 |
| c488_021-022 | rc 0 VERIFIED | rc 0 VERIFIED | rc 0 | rc 0 |

No warning line appeared in any of these runs, so for these four the `-w` was
harmless — but that could only be established by re-running without it, because
a `-w` run cannot show whether a warning occurred. The other 10 terminals
(recorded 8.6–75 s each) are not replayed here: 14 × 2 checkers would exceed the
per-run budget. Exact remaining work: `fixtures/m6_strict_replay.py` on the
other ten ids from that json.

## 8. Minimal safe flags (proposal, no tracked edits)

```
drat-trim <cnf> <proof> [-i]            # never -w, never -W
accept  iff  returncode == 0
        and  a line equal to "s VERIFIED"
        and  (proof empty or "finished parsing, read N bytes" with N == proof size)
        and  NOT (returncode == 1 and "c trivial UNSAT" unless the CNF itself
                  contains an empty clause)
```

`-i` only when the producer writes binary DRAT (kissat 4.0.4 does); otherwise
leave mode detection alone, as `verify_parallel.py` and `cover_evidence.py` do.
Files to change if and when someone is allowed to touch tracked code —
`tools/run_wall_300.py:87`, `results/wall-closeout-2026-11-26/check_m6_all_terminals.py:33`,
`check_m6_subtree.py:30` — in each case delete the two characters `'-w'`. Nothing
in those files needs the byte-accounting upgrade to become sound against the
tag-tamper defect; that upgrade only catches accepted prefixes.

Adoption test (already executable here):
`fixtures/run_matrix.py <checker> fixtures/inputs` must show
`xor-tagtamper.bin` accepted with `-i -w` and `-w`, rejected with `-i`, no flags,
and `-i -W`.

## 9. Honest boundaries

* The 21-Nov certificates are not present; §6 replays 82 reproduce
  checkpoint-identical bytes, not the 79,264 recorded rows.
* `cover_proofs.py` / `raw_glue.py` / `shared_conquer.py` with `-i -w` exist only
  as untracked extractions; `results/solver50-3s-2026-11-27/verify50-strict.log`
  is cited as the strict re-run of that era's 200,000 receipts, but the source
  and the receipts are not in `dist/k58-three-second.zip`, so I could not
  re-execute it.
* `-i`-only gates still accept a valid refutation followed by arbitrary trailing
  bytes (`xor-trailer.bin`: accepted with a warning). Byte accounting closes
  that; verdict line plus `-w` does not.
* No claim here is about the *mathematics* of the cover; only about what the
  checker was asked and what it answered.
