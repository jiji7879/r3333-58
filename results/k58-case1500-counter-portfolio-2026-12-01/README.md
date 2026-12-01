# Case 1500: exact counter portfolio and smaller positive-branch certificate

**A local optimization, not an exclusion.** This package preserves accepted
Ultramath `smx51s2by` direction d1 (m3), independently checked and replayed by
the coordinator. Case 1500, all 8,055 open hard parents and all 11,585 frozen
cover rows remain open. The Ramsey bound is unchanged. The separate accepted
bare-base result raises the listed second-sender exclusion union to 66,750;
it is not advanced again here. `REPORT.member.md` is the original member report:
its 65,796/28,732 figures are the pre-expansion baseline, not a new current tally.

## Exact encodings and measurements

The 117 OR clauses defining the 39 witnesses $q_v$ are kept verbatim, as is the
whole exact parent and positive-placement prefix. Let $T(i,j)$ mean “the first
$i$ q values have at least $j$ true members”, capped at three. The compact
counter contains the complete forward and reverse clauses for that recurrence
for every $i,j$, ending in required $T(39,3)$: **423 clauses, 117 state
variables**, rather than 2,703 clauses and 1,368 state variables in the old
generalised Sinz counter. Both directions are explicitly checked at the full
size, so the completeness direction is not inferred merely from small tests.

The other encoding is exactly all $\binom{39}{37}=741$ positive 37-literal
clauses over the q values. Two or fewer true values permit an all-false clause;
three or more meet every such clause. Its combination with the counter is thus
an exact, redundant strengthening, not an approximation or weakened parent.

| object | old formula | portfolio |
| --- | ---: | ---: |
| total variables | 19,254 | 18,003 |
| clauses | 172,256 | 170,717 |
| conflicts | 9,711,181 | 8,892,084 (−8.44%) |
| DRAT bytes | 845,474,009 | 768,673,216 (−9.08%) |
| drat-trim lemmas in file | 10,022,721 | 9,203,108 |
| resolution steps | 157,127,015 | 144,835,284 |
| solver CPU seconds | 319.04 | 288.57 |
| drat-trim CPU seconds | 240.21 | 209.90 |

Both solver runs used the same Kissat 4.0.4 binary and identical flags,
`-s --unsat --factor=false --time=1200 --conflicts=10022722`; the baseline
reproduced the accepted DRAT byte-for-byte, including SHA-256
`445500bdbc903ee19f42549655576561486ebd9b3c0c049fb070adea219b61b6`.
These are measurements for this positive branch on this VM, not an estimate of
a campaign-wide speedup. Concurrent load differs between runs, and time ratios
are not extrapolated from OPEN residuals.

The compact counter alone had fewer conflicts but more solver CPU in this
sample. The 37-literal encoding alone exceeded the conflict cap; the tested
benefit belongs to the particular counter-plus-long-clause portfolio in the
known positive branch. All four alternate residual/plain formulas stayed
UNKNOWN at their stated 600-second or 10,022,722-conflict limits. No timeout
is promoted to either satisfiability or unsatisfiability. The compact-alone
positive proof was measured then deleted, not replayed; it is not the retained
certificate used for the accepted claim.

## Coordinator verification

* Rebuilt all originals and alternatives byte-identically and checked their
  source prefixes and SHA-256 identities.
* Ran `semantics_compact.py`, `check_combo.py`, and a separately written
  `audit_encoding.py`, including all 39 positions, both recurrence directions
  and all 741 long clauses against the full target formula.
* Independently gunzipped and replayed the retained **768,673,216-byte** proof
  with drat-trim: `s VERIFIED`, 7,288 source clauses in core,
  3,029,106 / 9,203,108 lemmas in core, 144,835,284 resolution steps and
  **zero RAT lemmas**. Coordinator check time: **202.148 s**; the decompressed
  scratch copy was then deleted.
* The ordinary DRAT replay is the admitted proof here, matching the standard
  for the already-accepted original positive branch. The reported attempts at
  the stricter backward addition-only `-p -U -W -I` setup were killed by memory
  pressure. This is an explicit **resource limitation**, not a successful
  strict replay or a refutation; none is claimed. See the preserved
  `portfolio-pos.strict-replay.*` receipts.
* The complete relocated `verify.sh` passed, including all semantics tests,
  exact target comparisons and cleanup of temporary raw CNFs.

Formula SHA-256:

* original positive: `4228079423ccad69c0b0931b33f3ac3d581929c94d59d04ab605c20f3a4da441`;
* portfolio: `a730ff2dc2c06baefaeb6a2ce8b72056902c6e80d0cacee8d4bf606473bac21e`;
* decompressed certificate: `9add8a1e9edd8a715b4f233aadedf9cc7b6b5bfe580bc5c8e708c1e4ba28c2dd`;
* certificate gzip: `7f8f84876150213ab26705464915bd227202457ea832842b2ddc2967937a4428`.

## Proof storage and reproduction

The actual certificate is **459,745,648 bytes compressed**
(`.ultramath/smx51s2by/m3/proofs/case1500-pos-portfolio-ge3.drat.gz`).
Its identity is recorded in `certificate-identity.json`. It is intentionally
**not committed to the repository**; the small package stores its exact full
replay receipt and the source/target formulas needed to reproduce it on this
shared workspace.

The external frozen row remains at
`research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf`, SHA-256
`9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`.
This project input is gitignored, as elsewhere in the campaign. Placement data
and genuine checker binaries are copied locally in the package. Source changes
on packaging are only those paths; the formula identities are asserted again.

From this directory:

```sh
# Rebuild, validate both directions and all source/encoding identities.
# This takes a few seconds, not the original solver run.
bash verify.sh

# Optional, about 3–4 minutes here: independently replay the retained certificate.
bash verify.sh --replay ../../.ultramath/smx51s2by/m3/proofs/case1500-pos-portfolio-ge3.drat.gz
```

`verify.sh` always compares rebuilt formulas with the retained compressed
positive originals. Its temporary decompressed proof and raw generated CNFs
are removed automatically. It runs no residual search and does not infer a
parent closure. `replay.member.sh` is a preserved producer receipt helper;
`verify.sh` is the tested package entry point with the locally supplied binary.
