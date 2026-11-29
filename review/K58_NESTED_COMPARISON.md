# K58 nested solver: attached variant versus bounded controller

## What the two archives are

The user-supplied archive is **not** a repackaging of the build delivered here.

| | attached archive | bounded build (v7) |
|---|---|---|
| archive bytes | 53,268,017 | 52,106,032 |
| SHA-256 | `2fba551b7809d34e134a8a198600bf20489d985f1819125c46e025a5a12bce28` | `df1d6c18e9860c0071f9aea9f8037198239e601451ccdcc1377b4776fa3cb03f` |
| entry point | `./k58.sh nested ...` | `./k58-nested ...` |
| yield/split strategy | depth-first nested traversal, exact-one four-child colour groups, optional explicit pre-split | bounded breadth waves, binary complementary splits |
| native leaf | Kissat, normally `--unsat --factor=false`; CaDiCaL also available | CaDiCaL, ordinary native binary DRAT |
| group choice | lookahead over fresh exact-one groups, selectable fixed order | ordinary binary look-ahead |
| learned clauses | trims proofs to core cube literals and shares those certified clauses with later leaves | no learned-clause sharing |
| parallel leaves | `--jobs N` | `--workers N` |
| node filesystem name | full logical branch name in `nested_cc.NestedRun.node_dir` | `r` + SHA-256 of plan ID, logical branch name and ordered cube; 65 characters |
| explicit depth/frontier caps | `presplit-depth` and receipt cap, but no analogous hard depth sweep | explicit `depth`, `frontier`, `max_nodes` |
| proof composition | compact RUP-only for Kissat/RUP-only lemma mode; isolated mode also supported | inherited isolated DRAT composition by default; compact available |
| K58-row proving ground | frozen row/tier regeneration and source validation | same frozen row/tier recipe |

The attachment is a substantially enhanced member of the same nested-runner
family, not just a duplicate. It has meaningful search machinery the bounded
binary controller lacks. It is not correct to describe it as producing the same
subproblems under a different executable name.

## Checks actually performed here

The attachment was safely extracted under `.scratch/k58-nested-comparison/` without
executing archive-provided paths. Its bundled native CaDiCaL, Kissat and
`drat-trim` hashes matched the already validated binaries.

`./k58.sh nested doctor` and `./k58.sh nested test` passed. Its real controls checked
Kissat + palette lookahead + pre-split + two workers + compact parent composition,
fresh-process replay, rejected shortened forged lemma cores, rejected a damaged
proof, rejected RAT-capable Kissat configuration under compact mode, verified a
SAT model, and kept legacy flags/layouts compatible. This establishes that the
presented compact-proof and learner interfaces work on its controls. It is not
an audit proving every property of an arbitrary future tree.

### Matched small K58 experiment

Both implementations regenerated the **same** frozen first-tier K58 row with the
explicit historical cube `[-1413,1014]`, with query hash
`8791f627a2e567785018d46b1a6fa15ced009fc0490b3bab4f218108182460a8`.
The caps were two seconds and 1,000 conflicts per leaf, two workers, and seven
receipts. Our implementation additionally used depth 2 and frontier 14. The runs
were separate—not simultaneous timing races—and used separate output folders.

| observation | attachment | bounded controller after repair |
|---|---|---|
| query status | OPEN | OPEN |
| receipt states | 5 SPLIT, 2 CHECKED_UNSAT | 3 SPLIT, 4 OPEN |
| pending branches | 14 | 4 |
| stored files | 24,531,328 bytes | 14,010,485 bytes |
| whole-parent DRAT | none | none |
| instance solver | Kissat + palette + compact lemma mode | CaDiCaL + binary bounded traverse |

The attachment's first two completed local proofs had core cubes `[297,321]` and
`[737,773]`, the latter shortened from `[298,737,773]`. Their recorded
`lemma_prefix` values are both zero: **this tiny paired probe does not measure
speedup from reusing previously proved clauses**. It shows that its native,
trimmed proof machinery runs on the real K58 query. The five split palettes were
`[297..300]`, `[321..324]`, `[737..740]`, `[773..776]`, `[785..788]`. These are not
the binary branches chosen by our implementation, so a receipt-count ratio is
not a runtime or complexity ratio.

The other comparison exposed two defects in our previously delivered driver:
a post-completion scheduling check could stop before submitting a finished
node's newly queued children, and the initial `run` path failed to write
`report.json`. Both are fixed in v7. There is now a frozen-row regression whose
first run goes beyond the root, gives 3 SPLIT + 4 depth-limited OPEN receipts,
and publishes a correctly pinned report. That regression passes after unpacking
v7 at a separate location. All affected legacy and corruption tests also pass.

## What the attachment's documentation reports, but this comparison did not verify

Its `NESTED_CC.md` reports, on two cores for row prefix `00457a253b04`, first tier
**plus a 33-literal cube**, with 10 s / 300,000 conflicts per leaf:

- ordinary `wallcc --depth 4`: all 16 cubes hit the cap in 162 seconds;
- one-job nested: `VERIFIED_UNSAT`, 21 nodes, 210 seconds.

That is a useful conditioned-subproblem example, not an unrestricted row result.
The document does not provide the 33-literal cube itself or corresponding full
proof/replay package. We therefore treat these as **reported timings**, not an
independently reproduced certificate or benchmark. The same document reports
that the whole row remained open at six minutes, 119 nodes and depth 37, and
that a 25-second Kissat probe closed none of 14 sampled rows.

## Practical conclusion

For search sophistication, the attached branch currently has the more promising
features: palette lookahead, parallel Kissat, and a checked mechanism for
reusing Clauses learned from closed leaves. For bounded exploration, ours has
explicit depth/frontier governance and an addressing scheme that avoids the
Linux 255-byte filename limit. The attachment still writes the long logical
node names directly into the filesystem and does not eliminate that failure.

The best next implementation is to combine the two deliberately: add hashed,
full-context node identifiers and true depth/frontier bounds to the attached
palette/Kissat learner, retain its proof checks, and benchmark matched root
queries against both engine observations. Without such a controlled comparison,
selecting either as a general performance winner or promising a case closure
would overstate the evidence. No whole K58 row or Ramsey bound moved here.
