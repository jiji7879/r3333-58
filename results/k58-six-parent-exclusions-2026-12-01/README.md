# Six new second-sender parent exclusions

The following six hard parents of the second-sender split of row
`00457a253b04` are UNSAT:

**1044, 1047, 1189, 1198, 1281, 1285.**

Each proof is verified directly against that parent's exact
`row.cnf + 47 case units` formula (17,847 variables, 169,386 clauses).
They are not frozen-cover rows, caps, placement branches, or ledger duplicates.
The separate frozen cover is unchanged at **101,594 CERTIFIED / 11,585 OPEN**.

## Set delta

The six IDs are disjoint from the accepted 65,790-ID union. The newly accepted
second-sender state is:

| quantity | before | after |
| --- | ---: | ---: |
| exclusions | 65,790 | **65,796** |
| effective cases remaining | 28,738 | **28,732** |
| open hard parents | 8,061 | **8,055** |
| direct/full hard-parent closures | 67 | **73** |

This does **not** add case 1500's positive placement branch as a seventh full
parent closure. Case 1500 and row `06861` still require their residuals/bridges.
No row, profile, Lemma L, marking or Ramsey-bound result is inferred here.

## Direct target proofs, not donor transfer

The archives in `certified-proofs/` are normalized addition-only RUP proofs,
not a claim that a raw donor proof automatically transports between case
families. A raw `14356 -> 1044` replay actually fails (`s NOT VERIFIED`), kept
at `transport-logs/case1044-from14356.log`. The donor/core analysis was used
for candidate discovery, then each exact target was checked directly. Final
acceptance requires no semantic-transfer theorem.

`certification-records.jsonl` gives each donor identity (for provenance only),
exact target tuple, CNF hash, gzip/raw normalized proof identities, unit delta,
core use, and checker flags. `proof.md` retains the full donor/discovery account.

The coordinator independently rebuilt every intended formula and replayed all
six final normalized archives with `drat-trim -p -U -W -I -t 1200`:

| target | exact rebuilt CNF SHA-256 prefix | normalized raw bytes | coordinator replay | verdict |
| --- | --- | ---: | ---: | --- |
| 1044 | `39edaa4a63c1…` | 28,020,798 | 23.45 s | `s VERIFIED` |
| 1047 | `beb09d6b5782…` | 26,493,174 | 29.97 s | `s VERIFIED` |
| 1189 | `0e845c3c96cd…` | 28,088,646 | 33.19 s | `s VERIFIED` |
| 1198 | `5a9d87cced6b…` | 8,696,977 | 7.22 s | `s VERIFIED` |
| 1281 | `1a745a513875…` | 20,997,926 | 17.95 s | `s VERIFIED` |
| 1285 | `bba42b7f32ad…` | 24,243,090 | 24.90 s | `s VERIFIED` |

All six proofs have **zero RAT lemmas in core and no warnings/errors**; the
runs use RUP-only checking with warnings and errors fatal. The uncompressed raw
proof hashes and addition counts are checked as well. The independent logs are
in `independent-replays/` and `coordinator-replay-summary.json`.

## Reproduce

```sh
# Rebuild and independently replay all six target certificates.
python3 results/k58-six-parent-exclusions-2026-12-01/certify_transport.py --replay-final-only

# Also validate the excluded-ID set delta and receipt scope.
python3 results/k58-six-parent-exclusions-2026-12-01/verify_scope.py
```

The final replay does not need donor proofs. Optional full donor/core
regeneration uses the retained old donor artifacts for discovery; those are not
required for certification here. All timeouts, incomplete traces, earlier
unrestricted D pilots, and the explicitly rejected exploratory selector are
irrelevant to these six direct exclusions.
