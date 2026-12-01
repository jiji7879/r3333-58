# D1 — Inventory and costing for item C of the K58 campaign

Member m4, swarm `smx57vvk2`. Direction: D1 (inventory and costing, no new sweep).
No solver was run for this report: every number below comes from a file on disk, from a
rebuild of a formula already certified (build only), or from arithmetic stated in the text.
Every hash quoted was computed here.

## 1. Headline: item C's premise is a stale ledger state, not a current gap

Item C says *"the 20,166 open `(15,15,15,12)` rows were never swept"* and prices the sweep at
~250 CPU-h. Both halves are wrong as of the current tree.

* 20,166 was the profile's `OPEN` count in the **2026-11-22** ledger
  (`results/ledger-2026-11-22.tsv.gz`, per-profile summary
  `results/ledger-2026-11-22.summary.txt`).
* The release bundles then close the profile completely:

| state | certified | open | legacy | source (verified here) |
| --- | ---: | ---: | ---: | --- |
| 2026-11-22 ledger | 63,194 | **20,166** | 80 | `results/ledger-2026-11-22.tsv.gz` |
| 2026-11-25 release | 82,072 | **1,288** | 80 | `attachments/let-s-try-and-wcbj/cases.jsonl.gz` |
| 2026-11-27 release | 83,432 | **8** | 0 | `attachments/let-s-try-and-wcbj/cases.jsonl-2.gz` |
| 2026-11-28 release | 83,440 | **0** | 0 | `attachments/let-s-try-and-wcbj/cases.jsonl-3.gz` |

Whole cover, same source: 2026-11-28 is `101,594 CERTIFIED / 11,585 OPEN`, and the 11,585 open
rows are exactly the seven small profiles (7,732 + 2,058 + 1,046 + 381 + 140 + 140 + 88).

So `results/gap4-2026-11-25/open-row-ids-15151512.txt` (sha256
`cea782f81e0f8fa8f7b7d05840b70740830c1538f80f17b66e9f946ff2e94023`, 20,166 ids) is a
**historical record of the Nov-22 open set**. Every row on it is certified in the final release.
Using it as a work queue would re-solve 20,166 already-closed rows; the ledger change item C
proposes has already been bought and paid for (§5).

## 2. What is on disk, and the hashes that tie it together

| file | sha256 | role |
| --- | --- | --- |
| `.scratch/k58/case-ledger.jsonl.gz` | `d34e8b27689d9ecb…` | the frozen ledger (113,179 rows) |
| `results/ledger-2026-11-22.tsv.gz` | `55755dd35b76865b…` | published statuses + proof bytes |
| `attachments/…/cases.jsonl.gz` | `1da95e153103cf0c…` | 11-25 index (98,142) |
| `attachments/…/cases.jsonl-2.gz` | `9390bf5032816e4f…` | 11-27 index (101,586) |
| `attachments/…/cases.jsonl-3.gz` | `9224bed722575efd…` | 11-28 index (101,594) |
| `tools/pb/balance.py` | `e62b5d14a91e04dd…` | row-CNF builder (`--dense`) |
| `tools/gap4/run_units_bulk.sh` | `e7cbe34cba28dcab…` | units-only bulk recipe |
| `.scratch/k58/cover_evidence.py` | `11911dba40470b71…` | release encoder, sha = manifest generator |
| `results/hard-tail-2026-11-27/hard1300.tsv` | `3d7fe7939d9a6895…` | per-row tail records |

The four bundle shas equal the `cases.sha256` values in the three manifests, and the ledger sha
equals `ledger_sha256` in all of them. `tools/audit_release.py` on the 11-28 bundle printed
`AUDIT PASSED` here (my run, `--sample 12`): 113,179 ids, 0 unknown, 0 duplicate, counts
`101,594 + 11,585`, profile `(15,15,15,12)` = 83,440 certified / 0 open, `ok ledger sha256
d34e8b27689d9ecb`, and **12 of 12 sampled certified rows rebuilt to their recorded
`input.sha256`**.

## 3. Set algebra over the 20,166 (the question item C actually asks)

* The id file equals the Nov-22 ledger `OPEN` set exactly: set equality, 0 symmetric difference
  (`work/inventory.py`).
* The 149-row `UUU-` batch and the `bare_C/D/E/F`, `cert_A/B` samples: the seven tsv files hold
  **183 run records over exactly 149 distinct ids**, and the union of those samples *is* the
  149 `UUU-` ids — the "samples" add no rows. Redundancy: 34 records (2 rows run three times,
  30 rows twice). So item C's "about 182 rows were run (149 UUU plus samples)" double counts: it
  is 149 rows, 183 run records.
* `149/149` of those rows have a `.drat.log` containing `s VERIFIED` (my check, not the
  README's), and all 45 records labelled `UNSAT_UNCHECKED` *do* have `s VERIFIED` logs — the
  label is the documented `\r` grepping artifact, not a missing replay.
* Closure artifacts on the 20,166 outside that batch:
  * 3 `TTT-` rows (`.scratch/gap4/ttt/*.receipt.json` + `s VERIFIED` drat logs; proofs deleted);
  * 6 rows with whole-row triple replays (`results/adaptive-wall-2026-11-26/whole-row-replays/`,
    all of `core`/`first`/`retry` verified, core clauses a subset of host + signed pins);
  * 1,280 rows in `hard1300.tsv` (with `input.sha256`, `proof.sha256`, `proof bytes`);
  * 2 rows with a bare `s UNSATISFIABLE` log and **no** proof and **no** checker log
    (`c4726003…` charge 9, `cf5becce…` charge 3) — unchecked receipts, §7.
* The literal answer to item C's question: **20,017 rows** are not in the 149-row `UUU-` batch or
  in any `bare_C/D/E/F`/`cert_A/B` sample. Of those, 1,288 do have another closure artifact
  (1,277 in `hard1300` + 3 `TTT-` + 6 adaptive-wall + 2 unchecked wall rows) and **18,729 have
  nothing at all** — 92.9 % of the set. Coverage by the batch alone was 0.74 %.
* Distinct rows of the 20,166 with any closure artifact before the releases:
  149 + 3 + 6 + 2 + 1,280 − 3 (three `UUU-` rows are inside `hard1300`) = **1,437** (7.1 %). All
  20,166 are certified in the final index.
* Per-row identity of the tail: all **1,280/1,280** `hard1300` rows agree with the 11-28 index on
  `input.sha256`, `proof.sha256` *and* `proof bytes` (0 mismatches). The table is a record of the
  certified objects, not a claim about them.
* The last eight rows ever open in this profile (open on 11-27, certified on 11-28), all with
  recipe `full_root=true`:

```
1766df71d12591b6efe21c76595e6a81cb7b12e56419e4ffdfa1af402c6a0422   527.7 MB
609181eddfb01483279775d2283a6d8ed1129c7a23be67cc67cc4d88e1d5d222   425.7 MB
89d88797c43c10e0987566072c4df53d827545b7b524af74b71144db4843c333   586.5 MB
90d5efa42a0053a73c3750d2326879dffbeb9e1c2a7673ab11e1fcab573396a1   463.0 MB
94a6237f5ac59e0cb998cec3afde375fb41aafb609422eae697749d7cbd632b3   339.7 MB
9861b7cba672875adea62f37932615270a6995991eac04b53c131c73f704db3d   614.7 MB
b23834d468fad5f49c7d9f6aa935d4c7eb97fdf3ed4f26561c2bb64c95d44dfd   337.7 MB
ba2d2e4a7a863d5758421a11e156ebbc18899f306c3844d700cac24af2880492   448.1 MB
```

* Duplicates. Formula-level duplicate check over all 20,166 (`work/units_census.py`): the
  unit-set sha256 is **distinct for all 20,166 rows** (0 shared keys), so no closure transports
  between two open rows and there is nothing to deduplicate. The earlier "singletons" claim holds
  at the level of literal unit sets, not just up to isomorphism.

## 4. The physical-unit formula: what it is, and what it is *not*

Definition used by the recipe: build the row's certified-style CNF, keep clauses all of whose
literals satisfy `|lit| <= 6612` (= 4 × 1,653 edge literals of K58). Verified, not assumed
(`work/verify_units.py`, `work/recipe_chain.py`):

| row | charge | row CNF | filtered | aux left | = host+units? | sha evidence |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `c4726003…` | 9 | 199,526 | 135,498 | 0 | clause-for-clause, same order | `p cnf 24926` form = `1c97c2e1…` = the on-disk `.empty.cnf` byte for byte |
| `cf5becce…` | 3 | 196,946 | 135,498 | 0 | same | — |
| `6ff2487f…` | 11 | 196,994 | 135,498 | 0 | same | `p cnf 6612` form = `d03cea33a0d4f665…` = the `bare.cnf` sha in `research/methods-revisit/…/degreecaps` and `research/symmetry-revisit/…/receipts.json` |
| `0684ba38…` (pilot route) | 11 | pilot 171,455 | 135,498 | 0 | same | pilot sha `85aea7fc…`; filtered `p cnf 15613` sha `4b4be140…` — both the documented values; exactly 35,957 counter clauses dropped, so `171,455 = 134,995 + 503 + 35,957` is confirmed clause-exactly |

Two corrections to the framing in the record:

1. **`balance.py --dense` is not a subset of the certified row.** The release certified
   `full_root=true` formulas: all 20,166 rows carry recipe
   `{full_root: true, tables: true, total_critical: true}` in the 11-28 index, while
   `balance.py --dense` builds `full_root=False`. Rebuilding six sampled certified rows with the
   release's own encoder `cover_evidence.formula_chunks(row, recipe)` reproduced the recorded
   `input.sha256` **6/6**, and `balance.py --dense` is missing 826–886 clauses of the certified
   formula (charge 3 / 9 / 11 respectively). So "host+units is a relaxation of the dense row" is
   false for the *unfiltered* full_root=false CNF; the true statement is the filtered one:
   `filter(full_root=false) = filter(full_root=true full row) = host(58) + units(row)`,
   clause for clause, checked on all six certified rows and on the two wall artifacts. That
   equality is what makes a units UNSAT transfer to the row, and it holds for the objects the
   release actually certified.
2. **The units formula is not a fixed-size object.** Census over all 20,166 rows: 18,854 rows
   have 503 unit clauses (135,498 clauses), 1,121 have 499 (135,494) and 191 have 513
   (135,508); the 191 are exactly the `marked_size = 16` rows. Any per-row cost constant that
   assumes 135,498 clauses is wrong for 1,312 of the 20,166.

## 5. Costing: ranges from measured statistics, each labelled a projection

### 5.1 Measured solve and check times (campaign recipe objects, this repo)

| object | n | min | q25 | median | q75 | max | mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| pilot (`bare_C..F` records) | 136 | 3 | 15 | **23** | 35 | 226 | 31.4 s |
| dense row (`cert_A/B` records) | 45 | 25 | 44 | **68** | 159 | 497 | 111.0 s |
| units-only (every record in the repo) | 5 | 2.8 | 3.9 | 12 | 21 | 44 | 16.7 s |
| `drat-trim` on the 149 `UUU-` | 149 | 2.3 | 10.7 | **15.0** | 25.9 | 128.9 | 18.8 s |
| `balance.py --dense` build | 6 | 0.55 | — | 0.69 | — | 1.7 | 0.8 s |

The 149-row batch totals: median 29 s, mean 55.7 s, max 497 s per row (the README's
median 29 / mean 53 / max 497 reproduces). Note the ordering: the **pilot is ~3× cheaper than
the row's own CNF** on the same rows (median 23 s vs 68 s), which is the documented 7/7 result (the two record sets overlap inside the same 149 rows).

### 5.2 Measured proof volume — the real ledger cost, from the release index

| rows | object / recipe | total | min | q25 | median | q75 | q95 | max |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 63,194 | first tier, `full_root=false` (Nov-22 certified) | 410.7 GB | 0.24 | 2.87 | **5.19** | 8.99 | 13.9 | 108 MB |
| 18,878 | the Nov-22 open rows closed 11-25, `full_root=true` | 588.1 GB | 5.0 | 19.3 | **25.6** | 37.7 | 68.0 | 110.8 MB |
| 1,280 | closed 11-27 (retry tail) | 188.4 GB | 62.7 | 105.4 | **126.2** | 169.4 | 277.8 | 412.6 MB |
| 8 | closed 11-28 | 3.7 GB | 337.7 | — | 448.1 | 527.7 | 586.5 | 614.7 MB |
| **20,166** | the whole item-C set | **780.3 GB** | 5.0 | 19.7 | **26.7** | 42.3 | 103.7 | 614.7 MB |

That is the measured storage cost of exactly the sweep item C proposed: **780.3 GB of transient
DRAT**, deleted after hashing (the shipped index that survives is 19.2 MB). Two consequences:

* The handoff's "a retry pass over `(15,15,15,12)` emits ~480 GB" is **1.6× low**; the index says
  780.3 GB.
* **Selection bias, quantified.** The rows that fell to the first tier cost a median 5.19 MB; the
  rows that survived to the later passes cost a median 26.7 MB — **5.1× more**, and 1.6× more in
  the mean (38.7 vs 6.5 MB). Any projection that prices an unswept remainder at first-tier sizes
  is biased low by at least 5× at the median. This is the single most important costing error
  available in this campaign.

### 5.3 Projections (labelled; not measurements)

For a hypothetical sweep of all 20,166 rows, per-row CPU:

* build: 20,166 × [0.55, 1.7] s = **3–10 CPU-h**;
* solve: units object [3, 44] s → **17–246 CPU-h** (n = 5, weak); pilot object [15, 35] s →
  **84–196 CPU-h**; row-CNF object [44, 159] s → **246–890 CPU-h**;
* check: 20,166 × [10.7, 25.9] s = **60–145 CPU-h** at the units-scale proof sizes; the retry-tier
  proofs (126–615 MB) verify far slower — the campaign raised its checker cap to 21,600 s for the
  last 8, so the deep tail's check cost is *not* bounded by the `UUU-` rate;
* **total: ~80–400 CPU-h** (80–400 on the units object, 150–350 on the pilot object), i.e.
  3–17 CPU-days; 20–100 h wall on 4 cores, 7–33 h wall on 12.

Cross-check against what actually happened: the campaign's own recorded tail rate is ~1.9 MB of
DRAT per solve-second (`results/hard-tail-2026-11-27/README.md`), so 780.3 GB ↔ ~414,000 s ≈
**115 CPU-h of solving** for the entire 20,166. So the real sweep cost about half of item C's
250 CPU-h estimate, and the estimate was not wrong about the *units* object (median 12–26 s) but
about which object the ledger change would need: the profile was closed with the
`full_root=true` retry recipe, whose median proof (26.7 MB) is *smaller* than the units-only
object's measured median on the `UUU-` subset (57.6 MB, n = 149). On this evidence the
units-only object is the cheapest to *build* and the most expensive per closed row; it is not
"cheapest and cleanest" as a campaign route, though it is the cleanest *check* (a 135k-clause
sub-CNF of the certified row, no auxiliaries).

## 6. Bookkeeping: the one-hour wall runs and the 2 h 8 m UNKNOWN

* The four one-hour wall runs are reported at 41.6 % of a core, i.e. ~25 CPU-min each —
  **~1.7 CPU-h total, not 4**. At 41.6 % utilisation the label overstates the spent resource by
  2.4×.
* Those runs also carried a **300 s `drat-trim` cap**, which makes them incapable of recording a
  closure in the regime that matters: the campaign's final act on *this* profile was to raise the
  checker cap to **21,600 s** for 8 certificates of 338–615 MB
  (`results/k58-release-2026-11-28/README.md`). A "0 of 4" measured under a 300 s cap is a
  statement about the pipeline, not about difficulty, and it must not be counted as evidence
  against the rows.
* The 2 h 8 m full-core run (170,229,433 conflicts, 45 GB of proof, UNKNOWN) is **one wall row**.
  At the recorded 21 GB of certificate per search-hour, the 11,585 wall rows would be ~500 GB
  *each* at that depth. Against that: in this repo, **zero** wall-profile rows have ever been
  closed, at 12 s / 60 s / 70 s / 300 s / 1 h / 2 h 8 m, while the same pipeline closed all
  20,166 rows of the neighbouring `(15,15,15,12)` profile. Deeper per-row repeats are not worth
  funding: the measured difference between the profiles is the charge/geometry of the row, not
  the budget. The honest scope is that no wall-row timeout is evidence in either direction, and
  the 2 h 8 m run's 45 GB of proof was never checked, so it is not a certificate of anything.

## 7. Hygiene scopes

### Positive — carried by my own checks in this run

1. `python3 tools/audit_release.py …/b1128 --sample 12` → **AUDIT PASSED**; ledger sha matches;
   12/12 sampled CNFs rebuild to their recorded hashes; profile is 83,440 / 0.
2. The same audit on the in-repo `release/2026-11-21-checkpoint` bundle → **AUDIT PASSED**, 3/3
   rebuilds (so the 79,264-row checkpoint's case index is a real cover index too).
3. 1,280/1,280 tail rows agree with the final index on input sha, proof sha and bytes.
4. 149/149 `UUU-` rows have `s VERIFIED` in their own drat-trim log; the 45 `UNSAT_UNCHECKED`
   labels are the grepping artifact.
5. Units-formula identity checked clause-for-clause on 9 rows, including byte-identical
   regeneration of two recorded artifacts (`1c97c2e1…`, `d03cea33…`) and the two documented
   hashes `85aea7fc…` / `4b4be140…`.
6. 20,166 distinct unit sets: nothing is a duplicate of anything else in the open set.
7. No large files left behind: the only new bytes in this directory are this report, ~5 KB of
   scan summary and ≤ 2 KB of JSON; every rebuilt CNF was deleted after hashing and `work/build/`
   is gone.

### Negative — stated so nobody counts it

1. **No proof from the releases is in this repo.** 780.3 GB was deleted after hashing; the
   replay lines (`{"checked": 98142, …}`, `{"checked": 101586, …}`, `{"retry": {"VERIFIED": 8}}`)
   are the runner's own reports, and the per-row `receipt.sha256` binds to a `verified.json` that
   is not shipped. A strict fresh replay of any of the 20,166 is impossible here. What *is*
   reproducible is the object identity (ledger row + recipe → `input.sha256`), and that passes.
2. **Two rows rest on unchecked receipts on the in-repo evidence**: `c4726003…` (charge 9) and
   `cf5becce…` (charge 3) have `s UNSATISFIABLE` solver logs and no proof and no checker log.
   They are certified only by the release replay line. Do not cite the in-repo logs as a closure.
3. The 45 `UNSAT_UNCHECKED` labels cannot be re-adjudicated beyond log text (proofs deleted).
4. The `-w`/`-i` question for the 79,264-row checkpoint has a **documentary** answer only: the
   sole checker invocation in `cover_evidence.py` is `[checker, formula, proof]` (no flags), and
   `verify.json` is a run of that path. No artifact lets me re-execute it.
5. The one-hour wall runs' utilisation (41.6 %) and the 2 h 8 m row's 45 GB are quoted from
   `results/WHERE_THIS_IS_GOING.md` and the attachment's review; I found no per-run log to
   recompute them.
6. This report moves no bound. `R_4(3) <= 58` still needs cover completeness
   (`K58.Replay.frozenCover`) plus the seven small profiles; the bound stands at 51..62.

## 8. Reproduction

```sh
cd repo
# current inventory + the pass that closed each row
python3 .ultramath/smx57vvk2/m4/work/inventory2.py
# duplicate census and units-formula sizes over all 20,166
python3 .ultramath/smx57vvk2/m4/work/units_census.py
# the units relation on one row (prebuilt row CNF, no solver)
python3 .ultramath/smx57vvk2/m4/work/verify_units.py c47260036cb6… \
    --rowcnf $PWD/.scratch/gap4/wall/c47260036cb6….row.cnf
# the recipe chain against the certified objects of the final release
python3 .ultramath/smx57vvk2/m4/work/recipe_chain.py
# the release audit (needs the symlink dirs work/b1125..b1128, created from attachments/)
python3 tools/audit_release.py .ultramath/smx57vvk2/m4/work/b1128 --sample 12
```

Files in this directory: `proof.md` (this report), `work/inventory.py`, `work/inventory2.py`,
`work/units_census.py`, `work/verify_units.py`, `work/recipe_chain.py`, `work/rebuild_sample.py`,
`work/scan_inventory.py`, `work/inventory.json`, `work/inventory2.json`,
`work/units_census.json`, `work/b1125|b1127|b1128/` (symlinks to the release bundles).
