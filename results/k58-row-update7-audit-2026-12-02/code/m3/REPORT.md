# UPDATE 7, parent 1500: certified far 0.0 refutation (m3)

## Verdict and exact scope

**The single exact level-2 far case `1500 / x=18 / 0.0` is UNSAT with a complete,
independently replayed, RUP-only DRAT certificate.** Two separate checker builds
read the entire decompressed proof to EOF and returned `s VERIFIED`.

This closes only that cube. It is proof capture and independent replay of the
previously reported far case, **not** a new exclusion of parent 1500, a complete
`F18`, an `F19/F20` transfer, a frozen-cover advance, or a Ramsey-bound advance.
The remaining 153 attachment records are not decided by this certificate. The
reported older 29,716 branch proofs and their ledger are not in the attachment
and were not audited here. Assembling even a complete `F18` still requires that
full proof/provenance chain in addition to every residual cube; parent closure
then requires the accepted model-level symmetry argument or other justified
branch coverage. The present cube alone supplies none of those missing pieces.

## Exact target, independently rebuilt

The source row was:

```
research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf
SHA256 9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
17847 variables, 169339 clauses
```

`build_far.py` does not import any supplied encoder. It independently parses the
frozen DIMACS, checks its hash and every clause, enumerates the 125248 parent
cases, and obtains zero-based case 1500 as:

```
shape 555
A17 = (1,3,6,7,12)
C17 = (32,34,35,36,37)
D17 = (44,45,47,48,49)
```

The target has 47 parent units: four sender guards and the 43 signed colour-1
edges at 17. The fresh Sinz counter enforces at most 13 true inputs among
`colour1(18,z)` for `z` in the sorted 15-element non-root `Z17`. With the common
root this is the stated at-most-14 shared neighbourhood `F18` guard. It uses 365
clauses and fresh variables 17848..18029, disjoint from all row variables.
The exact supplied open record `0.0` then adds 43 signed colour-1 edge units at
18 with positive supports:

```
A = (1,3,5,8,10)
C = (38,39,40,41)
D = (50,51,52,53,54)
shared_with_16 = shared_with_17 = 3
```

The result is `far-0.0.cnf`:

```
18029 variables
169794 clauses = 169339 row + 47 parent + 365 counter + 43 cube
3262834 bytes
SHA256 b6db08dcaee42e44a05b579e9ea2907f5a9170ba8684f71e302605f6bb142a7e
```

The independent file is byte-for-byte identical to the attachment's separate
`near_split.py export --parent 1500 --x 18 --case 0.0` result. `identity.json`
records every parent/counter/cube literal and the comparison. Member m1's
independent structural audit also obtained the same hash and fully checked the
counter and row guard semantics.

## One bounded proof-producing solve

A single run was made; no restart, reroll or case loop occurred. `run_far.py`
has a run-started guard and live resource/status receipts. Its 3300-second cap
fits the shell tool's 3600-second foreground ceiling, with orderly finalization
margin. The actual invocation was:

```
prlimit --as=3221225472 -- KISSAT \
  --unsat --factor=false --time=3300 far-0.0.cnf far-0.0.drat.gz
```

`KISSAT` was the existing Kissat 4.0.4 executable:

```
results/k58-case1500-counter-portfolio-2026-12-01/bin/kissat
SHA256 b77de62fb1945d2ffab165b1f05e25c9e8ae7fc43de3a4fb8346fc2c9954097f
```

The disk guard stopped on less than 22 GiB free; the RAM guard stopped on less
than 1 GiB `MemAvailable`. Neither triggered. Initial free disk was 45,366,755,328
bytes and final free disk was 40,724,176,896 bytes, always above 20 GiB.
The solver returned conventional exit 20 / `s UNSATISFIABLE` after 1490.275 s.
Its own process-time line is 1396.68 s, and its reported maximum RSS is
53,104,640 bytes. These timings are measurements for this run only, not a
hardware-independent comparison with the remote 2230-second report.

Primary receipts: `far-0.0.run-started.json`, `far-0.0.run-finished.json`,
`far-0.0.status.json`, `far-0.0.kissat.log`, and `run_far.driver.log`.

## Proof identity and storage

Kissat wrote binary DRAT directly through its gzip output support. Normal solver
exit and `gzip -t` both succeeded. The retained certificate is
`far-0.0.drat.gz`:

```
compressed bytes 2368126596
compressed SHA256 544bf4081bffd7808e158a3a13e1b48e98dfc3fdab75e0342fa5b1e9cd8785f6
```

A full streaming decompression pass, with no raw temporary file, established:

```
raw binary DRAT bytes 3653949791
raw SHA256 c401e3735333266bac7b24e140c4e99b9b660354f8a19e73752f4c59bd66277a
```

Those identities are in `far-0.0.raw-proof.json`. The raw bytes are exactly
reproduced by `gzip -dc far-0.0.drat.gz`; only the compressed certificate is
retained.

## Independent strict replays

The pipeline first passed a tiny positive UNSAT control and rejected the same
proof against a different satisfiable formula. Those controls are under
`toolchain_test/`.

### Supplied checker executable

The successful replay command was:

```
gzip -dc far-0.0.drat.gz | \
  prlimit --as=8589934592 -- \
  DRAT_TRIM far-0.0.cnf -U -i -t 3300
```

Here `-U` requires RUP additions (a failed RUP check cannot fall back to RAT),
`-i` requires binary proof parsing, and the input is a decompressed stream.
The checker was:

```
results/k58-case1500-counter-portfolio-2026-12-01/bin/drat-trim
SHA256 4716575ea135cd3c52a8e3cdd2a60f5d0c994f5757fb14b6217f7ebf657a656b
```

Both gzip and checker exit codes were zero; receipt and log contain:

```
finished parsing, read 3653949791 bytes from proof file
15544 of 169794 clauses in core
3910284 of 34941195 lemmas in core using 242717151 resolution steps
0 RAT lemmas in core
s VERIFIED
verification time: 441.322 seconds
```

Evidence: `replay_far.sh`, `far-0.0.replay.receipt`,
`far-0.0.drat-trim.log`.

### Separately compiled, unmodified checker source

For a second replay I copied `work/k54cut/src/drat-trim.c` into this member
directory, compiled it locally with `cc -O2 -Wall -Wextra`, and did not alter
the source:

```
source SHA256 d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee
local executable SHA256 0ad5257e32a3197ec6cb953bfca933bf76c25feb535014e5e6d065e82f18e55a
compiler: compiler-version.txt; diagnostics: drat-trim-build.log
```

The same gzip/`-U -i` replay again returned 0/0, consumed all 3,653,949,791 raw
bytes, and gave identical core counts, zero RAT lemmas, and `s VERIFIED` in
433.927 s. Evidence: `drat-trim.c`, `drat-trim-local`,
`replay_far_local.sh`, `far-0.0.replay-local.receipt`, and
`far-0.0.drat-trim-local.log`.

### Preserved inconclusive checker attempts (not hidden failures)

Neither of these is used for the verdict:

1. A preliminary 4 GiB `-U -W` replay aborted on clause-database reallocation.
   This drat-trim version prints `c MEMOUT` yet exits 0 and gives no `s VERIFIED`;
   gzip consequently exited 141. The wrapper correctly rejected it. See
   `replay-attempt1-4g-memout.{log,receipt}`.
2. An 8 GiB `-U -W` replay consumed the full proof but exited 80 during
   verification, without a verdict. In this source, hard-warning mode can exit
   at a pseudo-unit deletion-instruction branch whose diagnostic is printed only
   in verbose mode. This motivates retaining the log rather than treating a bare
   exit status as a proof result. See
   `replay-attempt2-8g-hardwarning.{log,receipt}`.

The final RUP-only verifications above, not these attempts, establish the
certificate. No `MEMOUT`, `ERROR`, or `NOT VERIFIED` occurs in either successful
log. The final commands intentionally omit `-W`, not `-U`.

## Next-far shortlist; no further solve launched

`next_far_shortlist.json` records all nine still-open far records and exact
supports. It distinguishes structural diversity from unmeasured hardness: every
record merely has an approximately 300-second old OPEN timestamp, so no runtime
ordering can be inferred. The recommended structural sequence is:

1. **`1104.0`** — A `(2,4,5,8,11)` is disjoint from M, shared counts are 1/1,
   and 14 points lie outside `Z16 union Z17`; the same 5,4,5 size pattern but a
   new maximal-distance geometry.
2. **`2129.0`** — A `(1,3,5,8)`, C `(38,39,40,41,42)`, D `(50,51,52,53,54)`;
   distinct 4,5,5 shape at the other minimum-total-size boundary.
3. **`79.57`** — 5,5,5 shape, deliberately close to certified `0.0` but with C
   augmented by 42; useful as a later sensitivity comparison, not the first
   diversity choice.

This is a shortlist, not authorization or a claim that these cases are easy.
I stopped after the calibration certificate and did **not** launch another far
job. Any selected case must be new, receive its own independently rebuilt CNF
identity and bounded proof/replay receipt, and be coordinated rather than
silently starting an all-far sweep.
