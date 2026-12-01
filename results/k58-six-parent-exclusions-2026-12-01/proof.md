# Six new independently replayed second-sender parent exclusions

## Result

The following six labelled parents of the second-sender split of row
`00457a253b04` are UNSAT. Every conclusion below is supported by a DRAT proof
checked directly against that target's own exact `row.cnf + 47 case units`
formula. These are not orbit claims, capped-formula inclusions, timeout
inferences, or repetitions of an existing closure.

| new target | previously certified donor used to discover it |
|---:|---:|
| 1044 | 14356 |
| 1047 | 14359 |
| 1189 | 14501 |
| 1198 | 14510 |
| 1281 | 14593 |
| 1285 | 14597 |

All six targets were absent when the accepted 65,790-ID union was reconstructed
from `rup58754.json`, `ac40425.json`, `direct18.json`, `bare-core-222.json`, the
pin-node `new-cases.json`, the 45 newer IDs, and the explicit later additions
`{13319, 63495, 1634, 1166, 1825, 1828}`. All six lie in the open 555 hard
block. Subject to coordinator acceptance, the second-sender accounting is:

- exclusions: **65,790 -> 65,796**;
- effective cases remaining: **28,738 -> 28,732**;
- open hard parents: **8,061 -> 8,055**.

The separate global frozen cover remains **101,594 CERTIFIED / 11,585 OPEN**.
No production ledger was modified.

## Exact formula and final-proof identities

Every CNF has 17,847 variables and 169,386 clauses: the 169,339 clauses of the
frozen `row.cnf` followed by the named case's 47 singleton clauses in the frozen
encoder order. The row SHA-256 is
`9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`.
The parser independently checks both the complete base prefix and all 47 units.

| target | rebuilt target CNF SHA-256 |
|---:|---|
| 1044 | `39edaa4a63c13aaeefeb751e141d9669fa00813f9ad653ee203972403cf7b0ce` |
| 1047 | `beb09d6b57829282cd25c33b8121e0c766df4e4be1f68c78617891f0e3c24e1f` |
| 1189 | `0e845c3c96cd85a7a9c9b60c5a101e5ec9e69f2463c2f171d9febdc44d54a77a` |
| 1198 | `5a9d87cced6bb1763acca7db4d3004592bdff7c8e3dd17831a22aa12fdb73aa6` |
| 1281 | `1a745a513875a8c7a7d11b3832b5c71d69e5226ee1350bb9f5e13a5368a5e7ec` |
| 1285 | `bba42b7f32adef0e33a4c288c3c8b8f57983eece7e2152dbb47094862acfa6be` |

The retained final certificates are ASCII, addition-only RUP proofs, gzipped as
`certified-proofs/case<TARGET>.normalized.drat.gz`. Their decompressed bytes and
hashes are:

| target | raw DRAT bytes | normalized raw DRAT SHA-256 |
|---:|---:|---|
| 1044 | 28,020,798 | `0bcb310ddf9d37cfefe23b9d8625e68ebc82ba457cb0b125bc596e5b862ec43b` |
| 1047 | 26,493,174 | `b89ecfce5fbc6ce345ac38504f56f433cf6f537ce4bf907dc2d3b318d945b71f` |
| 1189 | 28,088,646 | `085e2376a3584be806168909d384d628e435559d9cb8de04128049d8691bfff9` |
| 1198 | 8,696,977 | `912fef4aef0db6de6eb78d8b7bbd580a557d999c0ced518d8c28f5434b4a0c1b` |
| 1281 | 20,997,926 | `010ea6538e860b8cdbb53e1ed9c5022a20d4aa5b2165e9129d224153e78c40bd` |
| 1285 | 24,243,090 | `6dd91121033dd2692c1befb95a567207f46a60c35b43239b346294fb08666b7f` |

The gzip SHA-256 values, source donor proof identities, exact case tuples,
signed unit-set deltas, core use, and all checker receipts are in
`certification-records.jsonl`. `SHA256SUMS` binds the final CNF/proof artifacts.

## How the six targets were found and actually certified

1. `scan_core_extensions.py` extracted the actual input core of each of the 45
   recent smaller bare-parent DRATs after checking the exact source CNF/proof
   hashes. Every 555 donor used all 15 positive membership indicators, hence
   had only its own case as an extension. Fourteen 455 donors used all 14
   positive membership indicators; six of their 555 extensions were still open.
2. This core analysis was used only to select candidates. In each accepted pair,
   the donor tuple is 455 and the target tuple is 555 with the additional A
   vertex 12. For every pair, the signed unit delta is exactly
   \(U_t=(U_d\setminus\{-2490\})\cup\{2490\}\), with no other difference.
   Thus the formulas are not naively byte-identical or ordered-subset variants.
3. The original raw donor trace was not presumed transportable. As a negative
   control, raw `14356 -> 1044` replay returned `s NOT VERIFIED`
   (`transport-logs/case1044-from14356.log`). That failure is not an exclusion.
4. For each donor, `certify_transport.py` regenerated the exact donor formula,
   verified its raw DRAT hash and `s VERIFIED` result, and emitted its actual
   core lemmas with `drat-trim -l`. It removed only records whose first field is
   `d`, retaining every addition. It then checked the resulting proof directly
   against the rebuilt target using
   `drat-trim TARGET NORMALIZED -p -U -W -I -t 1200`.
   `-U` permits only RUP additions and `-W` makes warnings fatal. No warning
   suppression is used. All six returned exactly `s VERIFIED`, with `0 RAT
   lemmas in core` and no warning/error output.
5. A separate process rebuilt all six targets and decompressed all six final
   archives again. `certify_transport.py --replay-final-only` additionally
   checks every line is a non-`d` record ending in zero, rechecks addition
   counts and all raw/gzip identities, and repeats the strict RUP-only check.
   All six passed again: 1044 (22.33 s), 1047 (25.64 s), 1189 (27.21 s),
   1198 (6.86 s), 1281 (15.24 s), 1285 (18.47 s). Full output is in
   `certification-logs/case<TARGET>-final-replay.log`.

The final acceptance argument therefore needs no semantic transfer theorem:
each target has its own directly replayed proof. Donor core monotonicity merely
explains the candidate discovery. No auxiliary counter, symmetry, root/orbit
transfer, or clause-cap assumption occurs in any target formula.

## Reproduce

From this results directory (`results/k58-six-parent-exclusions-2026-12-01/`):

```sh
# Fast integrity check of all listed final artifacts.
sha256sum -c SHA256SUMS

# Rebuild every exact target and independently replay every final certificate.
python3 certify_transport.py --replay-final-only

# Optional full regeneration: repeat donor core extraction, deletion-only
# normalization, target certification, and archive construction.
python3 certify_transport.py
```

The checker is the retained `drat-trim` named in the script. The final replay
needs the frozen row encoder and retained normalized archives, but does not need
to resolve any case or trust a prior result receipt.

## Scope, failed attempts, and remaining gaps

Only the six labelled second-sender parents above are excluded. This is not a
row/profile closure, a global frozen-wall change, Lemma L, a Theorem-C argument,
or a Ramsey-bound improvement. The D-guard experiments on case 1024 are not
used in these certificates. Its one-sided $x=18$ 600 s query returned no
SAT/UNSAT verdict and its incomplete trace was deleted. An exploratory encoding
of `overlap18>=15 OR overlap19>=15` was explicitly rejected as mathematically
invalid before any conclusion (see `out/INVALID-directD.txt`). The subsequently
constructed corrected selector formula and all timeouts are irrelevant to the
six proofs reported here.
