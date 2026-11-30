# m6: 45 new verified hard-parent exclusions, and the measured cost of the two-sided placement route

Member `m6` of swarm `smx2ohdb1`, direction **d1** (D: two-sided DRAT closure of single-placement
parents), 30 November 2026. Everything below is in `.ultramath/smx2ohdb1/m6/`.

## 1. Result

**45 hard parents of the second-sender split are now excluded, each by its own Kissat 4.0.4 DRAT
proof rebuilt against and re-checked on `row.cnf` itself.**

- 31 in the `(5,5,5)` block `A17 = {1,3,6,7,12}` (case indices 1024–2047);
- 14 in the `(4,5,5)` block `A17 = {1,3,6,7}` (case indices 14336–15359).

Three further cases I re-derived (`1096`, `1097`, `1100`) are **already** among the 18 direct
closures of 30 November and are **not** counted as new.

Updated accounting: **62,411** listed exclusions (`62,366 + 45`), **62,837** effective cases,
**8,065** hard parents left (`8,110 − 45`). Case 1100 is still closed once, not twice.

Deduplication is exact and stated: the 45 indices are checked to lie inside the eight hard index
ranges and to be outside the 18 previously certified indices. The previous layers (the 58,754-case
RUP certificate, the 40,425-case A/AC coverage and the 18 direct closures) are exactly the layers
whose combined accounting leaves all 8,128 hard-block cases open (8,128 − 18 = 8,110), so no case
in a hard block is in those 62,366; I use that published accounting rather than re-deriving the
previous coverage lists.

New case indices:

```
(5,5,5) A17={1,3,6,7,12}
1059 1064 1066 1070 1079 1127 1134 1136 1191 1193 1200 1251 1283 1294 1313 1317
1319 1321 1348 1409 1412 1417 1423 1429 1473 1505 1508 1509 1512 1513 1635
(4,5,5) A17={1,3,6,7}
14356 14359 14382 14408 14446 14501 14503 14505 14510 14593 14597 14625 14629 14785
```

Each is `row.cnf + the case's 47 units` (4 block guards + 43 colour-1 indicators of vertex 17)
proved UNSAT with a DRAT file that `drat-trim` returns `s VERIFIED` on. No placement, catalogue,
symmetry, projection or cover assumption enters any of these 45 closures.

## 2. What was attempted, exactly

Row-level attempts (`row.cnf + 47 units`), 1,116 distinct cases, 30 s or 300 s cap per attempt,
4 solver slots, Kissat 4.0.4 (sha256 `b77de62f…097f`), every UNSAT answer followed by a
`drat-trim` replay:

| block | attempted of 1,024 | cap | closed |
|---|---|---|---|
| (5,5,5) A17={1,3,6,7,12}, 1024–2047 | 953 (93 %) | 30 s | 34 (3 previously known) |
| (4,5,5) A17={1,3,6,7}, 14336–15359 | 163 (16 %) | 30 s | 14 |

Cases were attempted in ascending order of "inside pins" (edges of `N1(17)` already fixed by
`capped.cnf`); that is an **attempt order**, not a filter — no case was discarded by any profile.
Closure times: 1.0 s to 28.1 s. 919+149 = 1,068 attempts were **open** at their cap; those are
timed-out searches and are **not** evidence of satisfiability, and nothing is claimed about them.
The 555 block is 93 % screened and the 455 block 16 % screened; the rest of both blocks and the
other six hard blocks are untouched by me.

Protocol per UNSAT answer: solve → full DRAT kept → `drat-trim` replay against the *same* CNF →
`proof_sha256` and `cnf_sha256` recorded → proof stored gzipped (`data/proofs/`, 51 files,
≈0.6 GB) → `data/records.jsonl` gets one JSON line with case identity, A/C/D sets, unit hash,
CNF hash, solver and its hash, cap, wall time, proof size, proof hash and the checker verdict.

## 3. Independent re-audit (`src/audit.py`, log `data/audit.log`)

All 51 stored verified records (47 row-level closures + 4 two-sided records) were re-checked from
scratch, in 63 s, **0 problems**:

1. the formula was **rebuilt** from the case index alone (`row.cnf` + 47 units, plus the recorded
   placement literals where relevant) and its sha256 matched the recorded `cnf_sha256`;
2. the retained DRAT was decompressed, its sha256 matched the record, and `drat-trim` returned
   `s VERIFIED` against the rebuilt formula;
3. for `pos`/`neg` records the placement was re-validated in plain Python (every edge of `N1(17)`
   coloured from `{0,2,3}`, every `capped.cnf` pin respected, **no monochromatic triangle**), and
   the recorded literals were checked to be exactly that placement's unpinned literals;
4. each new closure was checked to lie in one of the eight hard index ranges, and to be outside the
   18 previously certified indices.

`drat-trim` was compiled here from source (`src/drat-trim.c`, `bin/drat-trim`). The case
enumeration and the 47-literal units were cross-checked against the owner's `sender_cases.py`:
125,248 cases, **0** tuple mismatches, **0** unit-set mismatches, **0** variable-map mismatches, and
the eight hard blocks reproduce the counts of `UPDATE_3.md` exactly (1024×6, 992×2; 8,128 total).

## 4. Direction D: the two-sided route measured, not assumed

For a parent `B = row + 47 units` and a good 3-colouring `p` of `N1(17)` agreeing with every pin,
`pos = B + L(p)` and `neg = B + one clause of ¬L(p)` are complementary, so two UNSAT proofs close
the parent with no placement cover. I rebuilt that machinery catalogue-free: a placement is found
by a small explicit CNF over the inside edges of `N1(17)` (exactly one colour per edge from
`{0,2,3}`, no monochromatic triangle, pins as units) with no degree-profile prefilter and no
palette guessing. Regression: it reproduces the audit's **144 labelled placements** for case 1100.

Measurements (Kissat 4.0.4, same machine, per-case caps as shown):

| case | inside pins | `\|L(p)\|` | pos | neg | outcome |
|---|---|---|---|---|---|
| 1100 | 43 | 77 | UNSAT 5 s, verified | UNSAT 123 s, verified | **closed two-sided** |
| 1024 | 25 | 95 | UNSAT 8 s, verified | open at 150 s | not closed |
| 1025 | 30 | 90 | UNSAT 4 s, verified | open at 150 s | not closed |
| 1500 | 70 | 50 | open at 600 s | open at 600 s | not closed |

`pos` is reliably cheap — pinning 50–95 literals of `N1(17)` settles it in 4–8 s. `neg` is the whole
difficulty: it is a near-parent formula (one long clause added), and on two parents it was already
harder than the direct attack that closes other cases in 30 s. **Conclusion: the two-sided route is
the catalogue-free replacement for the placement-cover argument (its actual purpose), not a cheaper
way into the hard family.** I did not use catalogue completeness to shortcut any `neg`, and I make
no closure claim for 1024, 1025 or 1500 — one-sided UNSAT is not a closure and is not treated as one.
All four two-sided records pass the same rebuild-and-replay audit as the closures.

## 5. What is not claimed

- No row, profile, cover, Lemma L, or Ramsey-bound conclusion follows; the row is not proved UNSAT.
- No $K_{14}$ or $K_{15}$ completeness statement, and no use of the withdrawn pruning path, the
  retracted incompleteness claims, or the 1,120/11,440 lower-bound orbit counts.
- No symmetry transfer: each closure is a proof about its own case formula.
- The 1,068 open attempts are timeouts at a stated cap, nothing more. The 555 block is 93 %
  screened and the 455 block 16 % screened; both remain open work.

## 6. Reproduction

```
cd .ultramath/smx2ohdb1/m6
gcc -O2 -o bin/drat-trim src/drat-trim.c        # checker, from source
python3 src/crosscheck.py                        # enumeration vs owner's sender_cases.py
python3 src/audit.py                             # rebuild + replay all 51 stored proofs
python3 src/batch.py --budget 300 --workers 2 1319:units:30 1319:units:30   # fresh re-solve
python3 src/batch.py --budget 900 --workers 2 1100:twoside:300              # two-sided regression
```

Files: `src/` (k58.py, forms.py, place.py, pilot.py, batch.py, audit.py, crosscheck.py),
`data/records.jsonl` (every attempt), `data/proofs/` (51 gzipped DRATs), `data/audit_summary.json`,
`data/audit.log`, `data/placements/`, `data/order555.json`, `data/order455.json`.
