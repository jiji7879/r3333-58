# K58 perfect-balance first-centre split: verified encoding package

Date: 2026-12-02. Source swarm: `smx5txy4h` (eight accepted, scoped reports).

## Status

**This is an exact case/encoding advance, not a case closure or a Ramsey result.**
The frozen cover remains **101,594 CERTIFIED / 11,585 OPEN**, and
$R(3,3,3,3)\in[51,62]$ is unchanged here. In particular, the
$(15,14,14,14)$ wall remains open.

The independently replayed results are:

* the 144 attached first-centre cases have an exact **24-case model-equivalent
  quotient**, not a measured sixfold solver speedup;
* a shared-role replacement preserves the physical projection of all six K15
  witnesses while reducing a complete case from **3,981,416 to 1,411,244
  clauses** (2,570,172 fewer, **64.5542%**), and from 164,277 to 162,303
  variables;
* the one fresh proof-producing pilot on that new formula returned **OPEN at
  600 seconds**, not SAT or UNSAT. Its 1,597,839,810-byte incomplete raw DRAT
  was deleted. There is no complete proof, strict proof replay, like-for-like
  baseline timing, or solver-speed claim;
* exact balanced-profile Lean bounds exclude outer overlap totals above 11 in
  the second-level centre-1/centre-2 split. The separate fresh
  `q=(4,4,3)` branch was rebuilt as 164,288 variables / 3,981,451 clauses,
  **+11 variables and +35 clauses**. It is `BUILT_NOT_SOLVED`.

`q=(4,4,4)` implies total red codegree 13 and is only a negative control.
The older `m8/production_branch.json` describes the different root-0 parent;
its counters must not be substituted for the fresh root-1 record in
`m8/fresh_branch.json`.

## Exact case quotient

For each root kind U/T, use centre palette 0 and only U root positions
`0,1,2`, T positions `0,1,2,4,5,6,7,9,12`. The resulting 24 keys are in
`m3/reduced_cases.json`. Each has exactly six original sources.

The transfer is a 58-vertex permutation fixing vertices 0..15, preserving all
three outer cells and every physical case pin, and re-extending counter and
placement auxiliaries. It is not a global colour permutation. The replay
constructs every actual attached `nwit=0` base, maps all **42,480 physical unit
literals**, and checks the six-source fibre over each target. `m3/PROOF.md`
explains the full model transfer; it is not merely an orbit count.

## Shared-role encoding and exact artifacts

Each attached witness has 972 auxiliaries and 589,295 clauses. Each new
witness has 643 auxiliaries and 160,933 clauses: twelve one-hot normalized
states, one U-kind flag, and $42\times15$ shared outside roles. Root support
restricts each active role to its selected state's cell domain; the **union**
of the domain-specific gluing banks, with kind guards where needed, is exact.
Two explicit valuation constructions establish both physical-projection
directions; this is not a support-count relaxation.

| artifact | variables | clauses | bytes | SHA-256 |
|---|---:|---:|---:|---|
| attached U/U0/root0, no witnesses | 158,445 | 445,646 | — | `d67c7f23cc081ddfb6e1eb8f2d1f4a118a7d05058c37b27e9ee5b37d6edcfee1` |
| attached U/U0/root0, six witnesses | 164,277 | 3,981,416 | — | `0981092e7cc9cd7204b5ac437138b6b247ce326ce7a51070dc80520683812a96` |
| shared-role U/U0/root0 | 162,303 | 1,411,244 | 30,354,899 | `f8242345018ddc1786c90a1da13514055c6637d49593221be0288540631114db` |
| shared-role U/U0/root1 (fresh) | 162,303 | 1,411,244 | 30,354,899 | `fcb7331377ca32ae05c6c74818c3f75c12f9577655003476ac84d4eb443df373` |

Both 30 MB DIMACS files are in the handover ZIP, not in Git. They are
respectively `m2/U-U0-root0.shared.cnf` and
`m7/candidate-shared-U-U0-root1.cnf`. The base's 445,646 ordered clauses are
unchanged. Separate m7 and m6 builders regenerate and compare every clause,
and the package replay checks both exact files. Three independent generator
identities were established in the original swarm; see their receipts.

The guarded OPEN run used CaDiCaL 2.1.2, seed 0, native binary DRAT, internal
proof checking, a 600 s wall cap, 10 GiB address-space cap and 4 GiB proof cap.
It made 6,100,881 conflicts in 600.421507 wall / 599.466834 child-CPU seconds.
`m7/verify_pilot_receipt.py` checks the terminal log, target hashes, resource
samples and deletion disposition without running a solver.

## Second-level split and global constraints

Under the attached caps, exact one-colour-per-edge forces red degree 15 and
other-colour degrees 14 at every vertex. For an edge of colour $d\ne c$,

$$I+d_d(x)\le 11+d_c(p).$$

The resulting maxima are 10 (red edge / non-red base), 12 (non-red edge / red
base), and 11 (distinct non-red colours). For centres 1 and 2, host 0 accounts
for one outside-cell common red neighbour, so their three cell overlaps obey

$$q_1+q_2+q_3\le11.$$

There are 170 equal-margin and 146 mixed-margin overlap vectors. This gives
27,720 disjoint attached-auxiliary branches, 1,848 normalized 12-template
cover branches, or 462 physical support-only branches per parent. These are
counts of three different constructions, not a proposed solver sweep.
`m4/centre_link_codegree.py` alternatively encodes the unbranched constraint
at all 14 other centres with 462 auxiliaries / 812 clauses. The exhaustive
14-input semantic control has 16,278 projected models and excludes 106 inputs.

`m4/BalancedGlobal.lean`, `m8/PairOverlap.lean`, and
`m1/Applicability.lean` are compiled in replay. Their printed axioms are only
`propext`, `Classical.choice`, `Quot.sound`: no `sorry`, `native_decide`, or
project-specific axiom is used by the exported dependencies checked here.
The 6/7 rainbow outside-union bounds remain a structural candidate, **not**
an implemented production clause family or case result.

The earlier fixed-$(k,\pi,r)$ bank (196 variables / 19,362 clauses per fixed
witness) and guarded 12-bank alternative (2,364 variables / 232,411 clauses
per witness) are retained with their semantic checks. They are fallback
encodings, not the current shared-role pilot formula. Fixing one arbitrary
unbranched root is not licensed without the supplied normalization/cover;
replacing only one of six witnesses weakens the case.

## Package map

* `m1/REPORT.md`: attached pins, caps, coverage and independent baseline CNF;
* `m3/PROOF.md`: the 144-to-24 transfer and orbit calculation;
* `m4/README.md`: balanced global bounds, root-support bank, physical counter;
* `m5/REPORT.md`: fixed/normalized banks and support-table scope limitations;
* `m2/ROOT_SHARED_PROOF.md`: main encoder construction and model equivalence;
* `m6/SHARED_ACCEPTANCE.md`: separate 180-forward/12-reverse acceptance;
* `m7/PROOF.md`: independent reconstruction, measurements and pilot delimiting;
* `m8/PROOF.md`: overlap split and corrected fresh `164,288`-variable target;
* `PROVENANCE.json`: original and path-adapted source hashes, input hashes;
* `verification/replay-summary.json`: the final full replay's compact result;
* `SHA256SUMS` and `verify_manifest.py`: complete archive identity check;
* `SHA256SUMS.sources` and `verify_manifest.py --repository`: the committed
  source set, deliberately excluding only the two generated/ZIP-only CNFs.

The m7 README is an earlier chronological readiness report; use `PROOF.md`
for the completed pilot. The m8 packaged report corrects centres 3..7 from
"nine witnesses" to **five**, a documentation-only fix recorded in provenance.
Raw proof data, caches, stale compact candidates and the regenerable 116 MB
second-level CNF are not in this archive.

## Reproduce

Requirements: Python 3 with **python-sat 1.9.dev22**, Lean with Mathlib, and
this repository's `lean/K58` modules plus `lean/replay/.catalogue/lib`. The
Python encoder inputs and support-table inputs are copied under `inputs/`.
Lean dependencies intentionally remain read-only repository dependencies.
All path adaptations are through `K58_PB_ATTACHMENTS`, `K58_REPO_ROOT`, and
`K58_PB_WORK`; encoder and theorem bodies were not changed.

From this package inside the repository:

```bash
bash replay.sh /absolute/path/to/pb-replay-work
python3 verify_manifest.py
```

After extracting the ZIP beside a checkout, set the root explicitly:

```bash
K58_REPO_ROOT=/absolute/path/to/r3333-58 \
  bash /path/to/k58-pb-first-centre-2026-12-02/replay.sh \
  /absolute/path/to/pb-replay-work
python3 /path/to/k58-pb-first-centre-2026-12-02/verify_manifest.py
```

From a Git checkout without the two ignored CNFs, the same command first adds
one restoration step and regenerates them with the independent m7 builder,
checking the exact hashes before the 22 semantic/identity checks. Archive runs
need no restoration. `SHA256SUMS` checks the complete archive including both
CNFs; use `verify_manifest.py --repository` to check the committed source set
when those two files are absent.

The replay enforces a 20 GiB free-disk reserve. It launches **no production
K58 solve** and does not rerun the pilot. The only solver use is m4's tiny
14-input exhaustive counter control. CNF regeneration, semantic enumeration,
Lean elaboration, the 144 actual case-unit mappings, and the second-level
DIMACS parse are computation, not solver verdicts. Expected result:
`PASS_ALL_REPLAYS_NO_PRODUCTION_SOLVER_CALL`, followed by a complete
`SHA256SUMS` check. Replay regenerates timing-bearing receipts in place;
rerun `seal.py` only after a deliberate replay, never to conceal a mismatch.
