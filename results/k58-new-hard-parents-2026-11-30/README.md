# 45 new verified hard-parent exclusions (30 November 2026)

## Result

**45 additional hard parents** of the second-sender split of K58 row `00457a253b04` are UNSAT with
DRAT proofs against `row.cnf + the case's 47 unit literals`:

- **31** in shape 555, `A17 = {1,3,6,7,12}` (case indices 1024–2047);
- **14** in shape 455, `A17 = {1,3,6,7}` (case indices 14336–15359).

These are the first exclusions added since the 81-node layer. The hard-parent count is **lower**, not
merely a count of attempts. Case 1100 remains one closure, never counted twice. Timed-out cases remain
open and are not evidence in either direction.

| quantity | before this audit | now |
|---|---:|---:|
| listed exclusions | 65,741 | **65,786** |
| effective cases remaining (94,528 minus exclusions) | 28,787 | **28,742** |
| open hard parents | 8,110 | **8,065** |

Every new ID is in `new-cases.json`. There is no overlap with the exact previous 65,741-case union.
This remains a collection of individual row-level refutations: **no row, profile, cover, Lemma L or
Ramsey-bound claim follows.**

## Independent verification

The final target replay checks **49 records**:

1. the 45 new unit-formula closures;
2. previously closed cases 1096 and 1097, retained as a non-new control;
3. case 1100's placement-positive and complementary blocking-clause formulas.

For each, `verify.py` independently rebuilds the 125,248-case list from `row.cnf`, restores the exact
47-unit case, compares the reconstructed CNF bytes with the original CNF hash, decompresses the retained
proof, checks its SHA-256 against the record and requires `s VERIFIED` from `drat-trim`. **All 49 passed.**
The separate 598 MB, already-certified case-1100 proof was not re-used and is not counted again.
The two other one-sided records do not supply any exclusion and were not needed for this count.

For case 1100 specifically, the recorded positive list has exactly 77 singleton literals, and the negative
list is one 77-literal clause containing precisely their negations in the same order. The `twoside-check.log`
records this explicit complementary identity: every assignment either meets or differs from the placement.
No catalogue, symmetry, projection or placement-cover assumption is used by any new closure.

The previous union was reconstructed explicitly from the RUP, A/AC, direct-row, pure-core/no-good and
81-pin-node ledgers. It has 65,741 IDs. Intersecting the new 45-case list with it gives **zero cases**,
which is why the legitimate increment is 45 rather than the submission's stale arithmetic on 62,366.

## Reproduce

```sh
python3 results/k58-new-hard-parents-2026-11-30/verify.py
```

Proof archives remain outside Git under `.ultramath/smx2ohdb1/m6/data/proofs/` (about 0.6 GB compressed).
`verified-records.json` retains the formula/proof hashes and verdicts; `independent-replay.log` has all 49
checks. `member-report.md`, `member-audit.py` and `member-reproduce.sh` preserve the member's attempted-case
and two-sided placement measurements without turning those measurements into closure evidence.
