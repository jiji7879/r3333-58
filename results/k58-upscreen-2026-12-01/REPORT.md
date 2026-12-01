# m1 / smx51s2by — measured certification optimization plus an exact exhaustion map for donor-core reuse

Direction d5 (proof-carrying reuse at zero solver cost). Full account:
[proof.md](proof.md). Everything is recomputable with `python3 verify.py`
(~5 s, 17 assertions, all PASS) after `gcc -O2 -march=native -o code/rupcheck code/rupcheck.c`.

## What was measured

**1. The propagation partition of the case family is now an enumeration, not a
ledger.** `code/rupcheck.c` (new, 398 lines of C, two modes) screens all 125,248
listed cases of the frozen row in **1.47 s** and finds **exactly 58,754**
propagation conflicts — set-equal to `rup58754.json` in both directions.
Calibrated end-to-end against drat-trim: 64-case stratified sample (4 shapes x 2
polarities), every case given the 2-byte proof `0`, **64/64 agreement**.

**2. Admission cost for 46.9% of the case family drops to 2 bytes / 0.23 s.**
For those 58,754 cases the certificate is the empty clause and needs no search
proof: measured mean 0.230 s per case with the campaign's own checker and flags,
versus 8.7-28.1 MB and 13-81 s per retained search certificate (the six admitted
certificates total 136,540,611 B). 89.3% of the 65,796 union can now be
re-derived from scratch without any retained proof bytes.

**3. Donor-core containment is exhausted, exactly.** Core scan of every retained
exact-formula certificate (45 previously scanned + the 6 new + m6 cases 1096 and
1097): used-pin cores are 14-15 of 47 pins, coverage 1-2 cases per donor, and the
open-extension union is *exactly* {1044,1047,1189,1198,1281,1285} — nothing new.
Only case 1100's 598 MB proof is unscanned: `-W` aborts it on a pseudo-unit-deletion warning and the non-`-W` run passed a 2700 s bound. Reported as a gap, not a claim.

Why this is a wall rather than bad luck, with proofs in [proof.md](proof.md):
* propagation-core closure over a UP-refutable donor can only cover
  UP-refutable cases, so the whole 58,754 layer yields nothing;
* single-pin merging of refuted siblings adds exactly the union of the
  children's coverages, because every case pins all 43 indicators;
* symmetry is already spent (`Aut = S13 x S9 x S9`, case enumeration already
  canonical on both S9 tails);
* coverage of a k-pin node is about |R|/2^k (|R| = 66,494), i.e. 2.03 at k = 15 —
  the measured core size. Useful cores must be <= 12 pins;
* the 81 pin-node proofs are against `baseline.cnf` (45,527 vars / 227,690
  clauses), a different formulation, so they are not syntactically transferable.

**4. Bookkeeping correction.** On this exact object set the propagation count is
58,754; the 62,630 in `k58-pin-node-closures-2026-11-30/summary.json`
(`propagation_conflicts_superset`) is not reproducible here.

## Measured negatives (all matched, interleaved, same VM contention)

* `drat-trim -l` compaction of the six certificates: 136,540,611 -> 124,818,092 B
  (**-8.6%**), and two of six compacted proofs are *larger* (107.3%, 154.2%).
  Not a usable optimization.
* Default core-first propagation beats `-u`: 64.34/63.99 s vs 101.08/107.28 s on
  case 1044. Keep `-p -U -W -I`.
* The new checker is 3.4x slower than drat-trim on search proofs (216.81 s vs
  63.99 s under the same load; 89.96 s vs 17.40 s at low load): it is an
  independent cross-check and the fast screen, not an admission-speed
  replacement. Its *whole-proof* mode also has a confirmed false-rejection bug:
  it accepts 1044/1047 but rejects 1189/1198/1281/1285, and a drat-trim oracle
  test on the exact failing clause (case CNF + first 20,759 additions + the 12
  negating units, proof `0`) returns `s VERIFIED`. Only the screen mode is
  validated; see proof.md §2.
* No new parent exclusion was obtained. The 1 GB `row1529.drat` on disk is a
  600 s CaDiCaL trace with no empty clause — a partial proof, not evidence.

## Concrete next step this enables

Fund non-UP proofs on exact `row.cnf` + 47-pin formulas only, and require donor
cores <= 12 pins for coverage to pay; screen every candidate target with
`rupcheck --upscreen` (12 µs/case) before spending a 20-30 s replay on it.

## Files

* `proof.md` — full account, tables, flags, hashes, theorems.
* `code/rupcheck.c` — exact RUP verifier + propagation screen.
* `code/make_case_pins.py`, `code/partition.py`, `code/validate_screen.py`,
  `code/scan_cores.py`, `code/trim_certificates.py` — the five measurements.
* `verify.py` — re-checks every claim (17 assertions).
* `out/rup-partition.json`, `out/screen-validation.json`,
  `out/core-rescan.json`, `out/trim-measurement.json` — raw records.
