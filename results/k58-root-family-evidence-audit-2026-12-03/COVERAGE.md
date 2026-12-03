# The reported "39 of 41 root families excluded": a reproducible coverage accounting

Member m3, swarm `smx7co87u`, direction (2). Read-only audit of the repository at
`repo/`. No new mathematical claim is made here; every number below is produced by
`audit39.py` or `replay_wave_a.py` from artifacts in the tree, and every input is
identified by SHA-256.

## Verdict, in one paragraph

The only 41-object in this repository is the frozen ledger's 41 `(profile,
root-kinds)` strata, transcribed as machine-checked data in `lean/K58/Plans.lean`
and confirmed here by set equality against all 113,179 ledger rows. Under that
mapping the two families a "39 of 41" claim leaves **are** the two `(15,14,14,14)`
strata `T---` (308 rows, `t = [15,1,1,1]`) and `U---` (73 rows, `t = [3,5,5,5]`),
381 rows in total — exactly the branch the T0/cube-131 work targets. But the tree
closes only **20** of the 41: 13 by replay-certified cover rows and 7 by
ledger-level `PROFILE_EXCLUSION` / `TEMPLATE_EXCLUSION` records. The remaining
**21 strata / 11,585 rows are recorded OPEN**, and after removing the two residual
families that is **19 strata / 11,204 rows** that the 39/41 claim must exclude with
evidence this repository does not hold: no CNF, no DRAT, no lemma. In-tree CNF+DRAT
exists for exactly one cover row (400 proofs, all replayed `s VERIFIED` here), and
that row is a local 30-vertex projection of an OPEN wall stratum.

## 1. The 41 strata, and that they are the ledger's own object

`audit39.py` groups the frozen ledger (`k58-solver/k58/case-ledger.jsonl.gz` inside
`dist/k58-solver.zip`) by `(family.profile, family.root_kinds)` and gets exactly 41
groups; the set is equal, element by element, to the 41 `Plan` records parsed out of
`lean/K58/Plans.lean`, and the per-profile row sums equal, profile by profile, the
`CERTIFIED`/`OPEN` table of `results/k58-release-2026-11-28/README.md`. Row statuses
at the 2026-11-21 checkpoint (`release/2026-11-21-checkpoint/cases.jsonl.gz`) equal
the ledger's `prior_status` for every one of the 113,179 rows.

Three machine checks therefore hold at once: the ledger is the frozen one
(its SHA-256 equals `manifest.json`'s `ledger_sha256`), `Plans.lean` is that
ledger's stratum list, and the 2026-11-28 release table is that ledger's profile
totals.

## 2. The table

`python3 audit39.py "$PWD"` prints this; `coverage.json` holds the same data plus
the per-stratum ledger status histogram.

| profile | kinds | t | rows | cert @11-21 | open @11-28 | class |
|---|---|---|---:|---:|---:|---|
| 15,14,14,14 | T--- | 15,1,1,1 | 308 | 0 | 308 | OPEN |
| 15,14,14,14 | U--- | 3,5,5,5 | 73 | 0 | 73 | OPEN |
| 15,15,14,13 | TT-- | 2,2,15,14 | 4,736 | 0 | 4,736 | OPEN |
| 15,15,14,13 | TU-- | 3,1,15,14 | 2,630 | 0 | 2,630 | OPEN |
| 15,15,14,13 | UU-- | 2,2,15,14 | 366 | 0 | 366 | OPEN |
| 15,15,15,12 | TTT- | 11,11,11,13 | 52,044 | 39,011 | 0 | CLOSED-replay |
| 15,15,15,12 | TTU- | 9,9,16,13 | 26,304 | 20,306 | 0 | CLOSED-replay |
| 15,15,15,12 | TUU- | 3,16,16,13 | 4,451 | 3,405 | 0 | CLOSED-replay |
| 15,15,15,12 | UUU- | 11,11,11,13 | 641 | 472 | 0 | CLOSED-replay |
| 16,14,14,13 | T--- | 1,2,2,14 | 65 | 0 | 65 | OPEN |
| 16,14,14,13 | U--- | 1,2,2,14 | 23 | 0 | 23 | OPEN |
| 16,15,13,13 | TT-- | 1,5,14,14 | 467 | 0 | 467 | OPEN |
| 16,15,13,13 | TU-- | 1,5,14,14 | 151 | 0 | 151 | OPEN |
| 16,15,13,13 | UT-- | 1,5,14,14 | 341 | 0 | 341 | OPEN |
| 16,15,13,13 | UU-- | 1,5,14,14 | 87 | 0 | 87 | OPEN |
| 16,15,14,12 | TT-- | 1,5,15,13 | 928 | 0 | 928 | OPEN |
| 16,15,14,12 | TU-- | 1,5,15,13 | 290 | 0 | 290 | OPEN |
| 16,15,14,12 | UT-- | 1,5,15,13 | 676 | 0 | 676 | OPEN |
| 16,15,14,12 | UU-- | 1,5,15,13 | 164 | 0 | 164 | OPEN |
| 16,15,15,11 | TTT- | 17,10,10,12 | 9,228 | 9,202 | 0 | CLOSED-replay |
| 16,15,15,11 | TTU- | 17,4,16,12 | 3,552 | 3,533 | 0 | CLOSED-replay |
| 16,15,15,11 | TUU- | 5,16,16,12 | 641 | 631 | 0 | CLOSED-replay |
| 16,15,15,11 | UTT- | 17,10,10,12 | 1,776 | 1,760 | 0 | CLOSED-replay |
| 16,15,15,11 | UTU- | 17,4,16,12 | 732 | 716 | 0 | CLOSED-replay |
| 16,15,15,11 | UUU- | 17,10,10,12 | 244 | 228 | 0 | CLOSED-replay |
| 16,16,13,12 | TT-- | 4,4,14,13 | 56 | 0 | 56 | OPEN |
| 16,16,13,12 | TU-- | 1,7,14,13 | 70 | 0 | 70 | OPEN |
| 16,16,13,12 | UU-- | 4,4,14,13 | 14 | 0 | 14 | OPEN |
| 16,16,14,11 | TT-- | 4,4,15,12 | 56 | 0 | 56 | OPEN |
| 16,16,14,11 | TU-- | 1,7,15,12 | 70 | 0 | 70 | OPEN |
| 16,16,14,11 | UU-- | 4,4,15,12 | 14 | 0 | 14 | OPEN |
| 16,16,15,10 | TTT- | 17,17,5,11 | 828 | 0 | 0 | CLOSED-replay |
| 16,16,15,10 | TTU- | 17,17,5,11 | 416 | 0 | 0 | CLOSED-replay |
| 16,16,15,10 | TUT- | 17,17,5,11 | 336 | 0 | 0 | CLOSED-replay |
| 16,16,15,10 | TUU- | 6,17,16,11 | 122 | 0 | 0 | CLOSED-ledger-exclusion |
| 16,16,15,10 | UUT- | 17,17,5,11 | 42 | 0 | 0 | CLOSED-ledger-exclusion |
| 16,16,15,10 | UUU- | 17,17,5,11 | 23 | 0 | 0 | CLOSED-ledger-exclusion |
| 16,16,16,9 | TTT- | 13,13,13,10 | 140 | 0 | 0 | CLOSED-ledger-exclusion |
| 16,16,16,9 | TTU- | 12,12,17,10 | 56 | 0 | 0 | CLOSED-ledger-exclusion |
| 16,16,16,9 | TUU- | 7,17,17,10 | 9 | 0 | 0 | CLOSED-ledger-exclusion |
| 16,16,16,9 | UUU- | 13,13,13,10 | 9 | 0 | 0 | CLOSED-ledger-exclusion |

Totals: 41 strata; **20 closed** = 13 replay + 7 ledger-exclusion; **21 open**
holding all **11,585** open rows.

The distinction matters. The 7 ledger-exclusion strata carry only
`evidence = "prior 360-case profile audit"` / `"prior B-profile template audit"`
(214 `PROFILE_EXCLUSION` + 187 `TEMPLATE_EXCLUSION` rows, all of them inside
`(16,16,16,9)` and `(16,16,15,10)`); they are cited audits, not certificates in the
tree. The 13 replay strata are rows the 2026-11-27 full replay and the 2026-11-28
eight-row retry closed, against proofs that are also not in the tree (§4).

## 3. The two uncovered families

Taking the 39/41 claim at face value and setting `41 − 39 = 2`, the two families are
forced to be the only two strata that are open in every reading, and they are also
exactly the residual branch the handoff describes (one common critical colour, red;
degrees `(15,14,14,14)` at every vertex):

* `(15,14,14,14)` / **`T---`**, thresholds `t = [15,1,1,1]`, **308 rows**;
* `(15,14,14,14)` / **`U---`**, thresholds `t = [3,5,5,5]`, **73 rows**.

Together 381 rows, matching the release table's `(15,14,14,14) | 0 | 381` line to
the row. `Plans.lean` independently says these are the only two
`(15,14,14,14)` plans and that both are tight (`14 = w − 1`).

The arithmetic of the claim is then exact but not supported by this tree:

    closed here            20   (13 replay + 7 ledger-exclusion)
    needed for "39"        19   = the 19 open strata that are not the two above
    rows involved      11,204   = 11,585 - 381

So the claim is not "20 of 41 plus a rounding"; it needs 19 further family
exclusions, and every one of those 19 strata is in the wall where the release
records every row OPEN. The 19 are: `(15,15,14,13)` TT--/TU--/UU--,
`(16,14,14,13)` T---/U---, `(16,15,13,13)` TT--/TU--/UT--/UU--,
`(16,15,14,12)` TT--/TU--/UT--/UU-, `(16,16,13,12)` TT--/TU--/UU--,
`(16,16,14,11)` TT--/TU--/UU--.

Reassuringly, the "including the degree-16 families" phrase is consistent with this
mapping: 32 of the 41 strata carry a 16, all 32 lie in the closed-or-needed 39, and
the residual two are the `(15,14,14,14)` pair. What is *not* consistent with this
repository is the count: the tree can certify 20, and the 19 needed exclusions for
the wall profiles are exactly the rows `results/k58-release-2026-11-28/README.md`
calls "the wall".

## 4. Which exclusions have actual CNF + DRAT

* **The ledger's own proof references: 0 present.** 1,598 of the 1,743
  `CERTIFIED` rows name a proof file (`B-ttt/`, `B-ttu/`, `B-tut/`, their
  `-retry` siblings, `matched/base/`, `full-root-tails/base/`); the other 145 name
  `pilot-run/…/*.compact` (137) or `pilot-tail/…` (8). `audit39.py` tests each
  directory at the repository root: **none of the 8 exists**, so none of the 1,743
  can be replayed here. This matches the README's own line that the proofs were
  never sent.
* **The 29 ticket-pin rows: hash receipts, no bytes.** `ticketpin29.tsv` records,
  for 29 rows, `cnf_sha256`, `proof_bytes`, `proof_sha256` and `checker = s
  VERIFIED`. The script confirms all 29 ids are rows of the two `(15,14,14,14)`
  strata — i.e. of the two residual families — and that **no file under `results/`
  has any of the 29 recorded proof SHA-256** (size-filtered scan, then hashed).
  These are the only per-row proof receipts for the residual families in the tree,
  and they are receipts, not certificates.
* **The current release: owner-reported replay only.** `cases.jsonl.gz`
  (sha256 `9224bed7…`, 19,206,916 bytes) is not in the tree; only the per-profile
  table is. There is no per-row 2026-11-28 status file here at all.
* **The one in-tree hash-bound CNF+DRAT set: 400 proofs, replayed.**
  `results/wave-a-joint-case0-2026-11-27/package` ships two base CNFs and 400
  binary DRAT proofs over query CNFs built as base + four recorded unit literals.
  `replay_wave_a.py` rebuilds every query, checks `query_sha256` and
  `proof_sha256` from the package manifest, and replays each proof with the trusted
  `drat-trim`: **400 / 400 `s VERIFIED`**, 0 failures, ~32 s.
  * base CNFs: `deb6e00729cd1aa4cf274b81d73d3d02d8c3818aa0c0fc2ffb7a2a089a6c0920`
    (branch 1) and `3883478c88a9e9510de6a35e01096016d1e26ab3ff76fff78075d23516a6c303`
    (branch 2), 44,178 variables / 75,677 clauses each;
  * its cover row is `00032f347903758c89e2187f30f0e1c07aecb21bd27c149fb43aef0ccdb60f0d`,
    looked up in the frozen ledger: stratum **`(15,15,14,13)` / `TU--`**, arm 1,
    mark position 1, `marked_size` 15, `marked_kind` U, **ledger status `OPEN`**;
  * coverage: complete for its own panel — 256 tuples per branch, 200 UNSAT + 56
    SAT each (400 proofs + 112 models = 512) — on the package's **30-vertex
    projection** (root 0, the 14-arm 31–44, second-arm vertices 1–15, 435 edges).
    It is complete for that local pivot, and it is not a row refutation: 4,736 rows
    of that stratum, and 11,585 rows of the wall, remain open.
* **Across the tree: 654 `.drat`, 376 `.cnf`/`.cnf.gz`, 100 co-located pairs.**
  `inventory_cnf_drat.py` walks `results/` and `research/` and finds the 100
  co-located pairs in exactly 6 packages
  (`research/hygiene-revisit` 2, `research/revision-closeout` 8,
  `results/cc-reciprocal-0404-2026-11-25` 17,
  `results/joint-clause-case0-2026-11-27` 8, `results/k54-artifacts` 51,
  `results/wave-a-joint-case0-2026-11-27` 14). Five of the six name at least one
  frozen cover row somewhere in their text files (97, 2, 1, 1 and 1 respectively;
  `k54-artifacts` names none), but naming a row is not a certificate. The only
  package with a per-proof hash chain — query rebuilt from the base CNF plus the
  recorded units, `query_sha256` and `proof_sha256` from its manifest — is wave-a,
  whose 400 derived-query proofs are the ones replayed below.

## 5. What this establishes, and what it does not

Established here, reproducibly and with hashes: the identity of the 41 strata with
the ledger and with `Plans.lean`; the current closed/open split (20/21); the
identification of the two residual families and their row counts; and the absence
from this tree of any CNF+DRAT behind the 39-family claim, including the 19 wall
exclusions it needs.

Not established, and not claimed: that the upstream 39 exclusions are false. The
handoff places the 39-family certificate set outside this repository. What the
audit does say is that the claim cannot be checked here, that its two residual
families are the ones this project's downstream work is already on, and that
"39 of 41" should be read as "20 verified here + 19 external", not as a status this
tree supports.

## 6. Reproduce

```sh
cd <repo>
python3 results/k58-root-family-evidence-audit-2026-12-03/audit39.py "$PWD"        # coverage.json + table
python3 results/k58-root-family-evidence-audit-2026-12-03/replay_wave_a.py "$PWD"  # 400/400 s VERIFIED
python3 results/k58-root-family-evidence-audit-2026-12-03/inventory_cnf_drat.py "$PWD"  # in-tree CNF+DRAT inventory
python3 results/k58-root-family-evidence-audit-2026-12-03/check_table.py               # this table vs coverage.json
```

Inputs and tool, by SHA-256:

| artifact | SHA-256 |
|---|---|
| `dist/k58-solver.zip` | `47fabb092f82e5a87ef1a038527a136d8ef03a4054f1aa15952dcaab405e9354` |
| `k58-solver/k58/case-ledger.jsonl.gz` | `d34e8b27689d9ecb0e472634624e2e9505ec18616e70ac329c0add23dc5c62ed` |
| `release/2026-11-21-checkpoint/cases.jsonl.gz` | `8c8b4e005ba750fa78162e9e209365dd0c59f33e10137e67ee485371544f7267` |
| `release/2026-11-21-checkpoint/manifest.json` | `ce90ee33d7df566fe69f32405d693d7fe06942a4c6108e18d630b8f62226fc1d` |
| `results/k58-release-2026-11-28/README.md` | `8ac269514b6155f55aa33649bbc3e218b048298001f523e7b432d1ad963ef3f6` |
| `lean/K58/Plans.lean` | `24649504f2a79c63212c7832dd15dda22ae9fb978c1021f5fd4180ad215be6b0` |
| `results/pb-balance-2026-11-24/ticketpin29.tsv` | `18941ad083f3144070c9b46159dee90eb4c5f8a9ab5ccae61283c2b98803946c` |
| wave-a `package/local-manifest.json` | `3af7d652efbbb1f672959fac94ce03ff9a1382182973b94fc328b8043ddace86` |
| trusted `drat-trim` | `dad6a5ffbec31f137711a3ebc44dd7cc5505ec74697824d0a75898421663d454` |

The ledger hash is the `ledger_sha256` recorded in
`release/2026-11-21-checkpoint/manifest.json`, and the release note cites its
prefix; that is the binding chain from the shipped solver zip to the 41 rows of
`Plans.lean` and to the status table used above.
