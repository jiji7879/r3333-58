# r3333-58

Working repository for the project on `R(3,3,3,3)`, the four-colour Ramsey
number for triangles. Two efforts live here.

## Manuscript

The working paper is [paper/main.pdf](paper/main.pdf), with source in
[paper/main.tex](paper/main.tex). It presents the certified common-critical
obstruction, the reciprocal-profile restriction, and an audit of the unfinished
K58 computation. It does **not** claim `R(3,3,3,3) <= 58`. Build and numerical
checks are documented in [paper/README.md](paper/README.md); exact verification
scope is recorded in [paper/VERIFICATION.md](paper/VERIFICATION.md).

## 1. Upper bound: the K58 campaign (current)

A handoff bundle proposes a computer-assisted proof of `R(3,3,3,3) <= 58` by a
frozen cover of 113,179 SAT cases, each refuted by Kissat with a DRAT proof
replayed by drat-trim. The bundle's ledger is frozen at 111,035 OPEN; the latest
run against it is the 2026-11-27 one below.

| status | rows |
| --- | ---: |
| `CERTIFIED` (replayed against regenerated CNFs) | 101,594 |
| `LEGACY_EVIDENCE_NEEDED` | 0 |
| `OPEN` | 11,585 |

The 2026-11-27 and 2026-11-28 runs between them closed the last 2,144 legacy rows,
1,300 retry-tier rows and the 8 that remained, so **no row now rests on imported
evidence and both big profiles are complete**:
[results/k58-release-2026-11-28/](results/k58-release-2026-11-28/). Before it, the 2026-11-25 run closed **18,858** rows in one pass:
manifest `98d82268ff4c277820f00cbed3405c625dbb53d3603610e45eacc73b562b19f9`,
replay `{"checked": 98142, "replayed": 98142, "failed": 0}`.
[results/k58-full-cover-run-2026-11-25/](results/k58-full-cover-run-2026-11-25/)
records the audit of that bundle: the case index and the frozen ledger match it
byte for byte, and twelve sampled rows rebuild to their recorded CNF hashes.
The proofs themselves were never sent here, so the replay line is the owner's
report, not an independently confirmed fact.

* [HANDOFF_NEXT_CHAT.md](HANDOFF_NEXT_CHAT.md) — **start here**: the state at
  the end of the last session, what is open in priority order, the traps that
  cost time, and how to work in this repository.
* [release/2026-11-21-checkpoint/](release/2026-11-21-checkpoint/) — the
  checkpoint: 113,179-row case index, manifest
  `ce90ee33d7df566fe69f32405d693d7fe06942a4c6108e18d630b8f62226fc1d`, and a
  replay transcript of `{"checked": 79264, "replayed": 79264, "failed": 0}`.
* [review/K58_CAMPAIGN_REVIEW.md](review/K58_CAMPAIGN_REVIEW.md) — what the
  bundle claims, what is checked here, the reduction read back in precise form,
  measured cost, and what is missing.
* [HANDOFF.md](HANDOFF.md) — the campaign written for a cold reader (LLM
  session or person): what is verified, what is blocked, the obligations in
  order. Its status table predates the checkpoint.
* [review/WEAK_PROFILE_EXPERIMENT.md](review/WEAK_PROFILE_EXPERIMENT.md) — why
  the remaining small profiles are not a compute problem.
* [lean/README.md](lean/README.md) — the kernel-checked formal core of the
  reduction: the degree cap, `R(3,3) ≤ 6` and `R(3,3,3) ≤ 17`, the ticket
  double counting, and the threshold step.  Build with `lean/build.sh`.

Where the 11,585 open rows are, and what each needs:

* **All 11,585 are in the seven small profiles — the wall.**
  Nothing else in the cover is open: both big profiles are complete
  (`(15,15,15,12)` 83,440 of 83,440, `(16,15,15,11)` 16,173 of 16,173), as are
  `(16,16,15,10)` and `(16,16,16,9)`, and there are no legacy rows left.
  ([review/WALL_STRUCTURAL_NOTE.md](review/WALL_STRUCTURAL_NOTE.md) puts the wall in
  structural terms: these are exactly the profiles whose vertices have two or
  one colour-degrees `<= 14`, and the ticket argument's budget there is 15 to
  32 against 45 to 48 on the four reachable profiles). All seven have now
  been measured at or above the retry budget and closed nothing: 0/98 at 12 s
  ([runs/2026-11-16-small-probe/](runs/2026-11-16-small-probe/)), 0/68 at 70 s
  over the five two-critical profiles
  ([runs/2026-11-21-two-critical-probe/](runs/2026-11-21-two-critical-probe/)),
  0/51 at 60 s and 0/9 at 300 s on the one-critical pair. A case here pins one
  or two rigid blocks and leaves 42 or 27 of 57 vertices free; refuting one is
  close to the original problem.

Status in one line: 101,594 of 113,179 rows (89.8 %) are certified and
replayed, every one of them by a certificate this machine replays; the 11,585
that remain are exactly the seven small profiles no budget has touched; both big
profiles are complete; and the reduction at n = 58 is still unformalised. No
bound moves yet.

**Evidence-integrity update, 2026-11-26:** the small-profile adaptive campaign
now validates cached terminal artifacts and persisted trees before reusing or
exporting them, with strict DRAT replay, complete-model checks and nonterminal
invalid-cache outcomes. The final live replay passes 92 unit tests, the
29-case independent matrix and all 1,000 source/result hashes. All 11,585 small
profiles remain OPEN; this is not a solver improvement or a new closure.
See [results/adaptive-wall-2026-11-26/CACHE_FAIL_CLOSED.md](results/adaptive-wall-2026-11-26/CACHE_FAIL_CLOSED.md).

**Preferred-cover review, 2026-11-27:** the exact local sorted/preferred tables
form a checked unrestricted-root decision cover of 3,604,436 representative jobs,
not a reduction of the 11,585 OPEN wall rows. A capped next batch is 10,000/10,000
OPEN at 512 conflicts, with zero fallback calls and no whole-row closure. Four
accepted semantic, proof, data and original-export audits support using it as a
local preprocessor; no solver-speed improvement was found. See
[results/preferred-wall-2026-11-26/REVIEW.md](results/preferred-wall-2026-11-26/REVIEW.md).

**Three-second representative probes, 2026-11-27:** fresh CaDiCaL produced
four exact full-representative proofs on newly selected cap-OPEN sorted cases,
with strict independent replay and a malformed-proof negative control. All four
are already locally excluded, and a matched 12-job locally surviving cohort
closed nothing under fresh or shared execution. No whole-row or solver-speed
claim changes. See
[results/solver50-3s-2026-11-27/THREE_SECOND_RESULTS.md](results/solver50-3s-2026-11-27/THREE_SECOND_RESULTS.md).

**Mandatory joining-colour probe, 2026-11-27:** four unprobed representatives
were compared with their sole unrefuted joining children after independently
replaying proofs of every complementary physical colour branch. Both fresh
controls closed with verified DRAT; all eight candidate parent/child calls hit
the three-second search deadline. No new representative or row closed, so this
is not evidence for scaling the mechanism. See
[results/solver50-joining3s-2026-11-27/RESULTS.md](results/solver50-joining3s-2026-11-27/RESULTS.md).

**Adaptive-wall batch audit, 2026-11-27:** all 3,066 revised-owner full
representatives have independently replayed RUP proofs, leaving 983,774 live
representatives after the checked cover reductions. Cover, symmetry,
propagation and physical-certificate audits reproduced without warning
suppression; no wall row or Ramsey bound closed, and historical OPEN executions
remain unauthenticated. A separate synthetic test reproduced fail-open reuse of
unknown cached statuses in the supplied `conquer.py`. Do not trust imported
status text without its exact proof/model. Full findings and all eight accepted
Ultramath audits:
[results/wall-983774-2026-11-27/REPORT.md](results/wall-983774-2026-11-27/REPORT.md).

Two side results from the same period, both certified and both explicitly
non-progress on the bound:

* [results/k58-release-2026-11-27/](results/k58-release-2026-11-27/) — the
  101,586-row release, audited; `(16,15,15,11)` complete, `(15,15,15,12)` 8
  rows short.
* [results/k58-full-cover-run-2026-11-25/](results/k58-full-cover-run-2026-11-25/)
  — the audit of the 98,142-row run.
* [results/pb-balance-2026-11-24/](results/pb-balance-2026-11-24/) — the
  perfect-balance sub-case: 29 of the 381 `(15,14,14,14)` rows die on a ticket
  pin with a replayed proof, the other 352 stay UNKNOWN at every budget and
  encoding tried, and no isomorphism reduction exists.

**Lemma D formalization, 2026-12-01:** the refined endpoint partition gives a
verified general union bound $n+5k\le49+|N_c(x)\cup\bigcup_iN_c(p_i)|$ for
partners in $k$ distinct non-$c$ colours, plus its triple and near-copy
consequences. The integrated module and all 18 new axiom declarations use only
the permitted foundational axioms. This supplies no F18/F19 certificate and
closes no row: the cover and second-sender counts are unchanged. Read
[the proof package](results/k58-lemma-d-2026-12-01/README.md), the exact
[parent-instance audit](results/k58-lemma-d-instances-2026-12-01/README.md), and
[the updated handoff](HANDOFF_NEXT_CHAT.md).

A further [aggregate-overlap refinement](results/k58-overlap-aggregate-2026-12-01/README.md)
proves $n+5k+O\le49+m+B$, lowering high-overlap exclusion thresholds at a
base of size at most 14. Seven more Lean declarations compile with the same
axiom restrictions. This supplies conditional incidence constraints, not
Lemma L or a new row exclusion.

The [single-sender residual theorem](results/k58-lemma-d-single-sender-2026-12-01/README.md)
further proves $\deg_d(x)+|I|+|R|\le11+|Z_p|\le27$, with coarse equality
forcing every outside point into the refined active endpoint part. Seven more
axiom-clean declarations are integrated, with 9,600 exact endpoint regressions.
No parent closure follows.

The [selected-degree refinement](results/k58-selected-degree-2026-12-01/README.md)
retains actual active degrees and yields exact passive-colour slack. Two low
colours give at least seven outside points; a low passive colour excludes two
overlap-14 partners. Nine axiom-checked declarations cover all seven weak
profiles' improved bounds. A separate [global degree-sum module](results/k58-global-degree-sum-2026-12-01/global/README.md)
gives ten degree/intersection statements around the whole non-$c$
neighbourhood. None of these establishes constellation existence or a row
closure.

For parent 1149, an [exact outside-incidence package](results/k58-parent1149-outside-2026-12-01/README.md)
formalizes pair/rainbow-triple witness bounds and proves a sharp 25-incidence
aggregate lemma. Its pair and guarded-triple CNFs are satisfiability-preserving
strengthenings, checked through explicit semantics and compressed formula
archives. Five distinct 600-second attempts were all UNKNOWN; incomplete traces
were discarded. **This adds zero exclusions.**

For 06861, [a separate local-D package](results/k58-wall06861-local-outside-2026-12-01/README.md)
applies the 15-point base forms: pair outside-union at least 4 and guarded
rainbow-triple union at least 9. The strengthened 121,397-variable /
417,483-clause target and all counter semantics are independently checked.
CaDiCaL and Kissat both returned UNKNOWN at 600 seconds; no exclusion, model,
runtime-improvement or bypass of the C18/orbit bridge follows.

The [case 1500 branch certificate](results/k58-case1500-positive-branch-2026-12-01/README.md)
is the first new exclusion in this round, but only of the exact 50-literal
positive placement branch. An independently replayed 845 MB DRAT proves the
full-D outside-union constraint. The original parent is equisatisfiable with the
exact complementary residual. A later residual attempt returned UNKNOWN at
600 seconds, with no retained proof. **Case 1500 itself remains open and does
not change the counts.**

**Six new full second-sender parent exclusions** are now independently
certified: **1044, 1047, 1189, 1198, 1281 and 1285**. They advance that
campaign to **65,796 exclusions / 28,732 effective cases remaining / 8,055 open
hard parents (73 direct full closures)**. Each has an exact
`row.cnf + 47 case units` formula and an addition-only RUP proof replayed again
by the coordinator with no warnings/errors/RAT. Raw donor replay is explicitly
rejected as transfer evidence; final direct-target proofs do the work.
The separate frozen cover is still 101,594 / 11,585. Package, exact delta and
replay scripts: [six parent exclusions](results/k58-six-parent-exclusions-2026-12-01/README.md).

For tool verification, see the [forward-RUP package](results/k58-forward-rup-verification-2026-12-01/README.md):
backward core checks do not certify a whole proof file, but all six normalized
archives passed independent forward RUP checking. Tautologies with fresh
variables can be RUP; there is no blanket auxiliary-variable prohibition.
Full-row 1-WL also rules out exact-isomorphism transfer between distinct parents.

The [bare-core expansion](results/k58-bare-core-expansion-2026-12-01/README.md) adds **954 new listed second-sender
case exclusions**, taking the old union from **65,796 to 66,750**. Each was
independently replayed on its rebuilt 47-unit target, with zero overlap. They
are **not hard-parent exclusions**: 8,055 of those remain open, and neither the
effective-case subset count nor the separate frozen cover changes. The useful
mechanism is transfer of addition-only cores from the weaker 135,308-clause bare
base to supersets of their positive pins; row-level cores were found to use all
positive pins, so this is not claimed as a general parent-closure mechanism.

The [case-1500 reduction package](results/k58-case1500-reduction-2026-12-01/README.md)
contains 264 independently checked RUP obligations: the width-50 placement
clause reduces successively to widths 46 and 40, and propagation halves the
D-candidate support. Both 600-second reduced-formula pilots stayed UNKNOWN.
**Case 1500 remains OPEN**, with no speedup or Ramsey-bound claim.

An [exact counter portfolio](results/k58-case1500-counter-portfolio-2026-12-01/README.md)
provides a smaller certificate for the already-closed positive branch:
768,673,216 vs 845,474,009 DRAT bytes (−9.08%) and 8,892,084 vs 9,711,181
conflicts (−8.44%). Both counter directions and all 741 long clauses were
checked independently; a fresh drat-trim replay returned VERIFIED with zero RAT
core. Positive-branch measurements give solver CPU 288.57 vs 319.04 s and
checker CPU 209.90 vs 240.21 s, but are not a general deployment speedup.
Residual/plain alternatives remain UNKNOWN, so **case 1500 is still open and
this adds no exclusion**. The large certificate is retained outside Git.

A separate [unit-propagation screen](results/k58-upscreen-2026-12-01/README.md)
reproduces the exact 58,754-case UP partition over the 125,248-case frozen row,
with real two-byte proof checks. It is valid only for the documented screening
role; its whole-proof mode has known false rejections and is not an admission
checker. Its residual 7,042 count refers to the older 65,796-ID union, not the
new 66,750-ID union. Six proof-trim runs save 8.6% bytes in aggregate but grow
in two cases; no new parent or cover status follows.

The [D3 encoding pilot](results/k58-d3-pack-2026-12-01/RESULTS.md) has exact
rainbow-only outside-union constraints, a 276-variable counter and exhaustive
small-semantics tests. All six matched cap-180 runs were UNKNOWN and root
propagation increased by only 11 literals. It is an encoding/measurement
result, not a new exclusion or speed improvement.

**Parent-1500 UPDATE 7 structural audit, 2026-12-02:** a far level-2 cube
`1500/x18/0.0` now has a complete, twice-replayed RUP-only DRAT certificate
against exact CNF SHA `b6db08dc…`, without changing the already-reported
mathematical exclusion or any ledger count. The other far records, complete
$F_{18}$ and parent 1500 remain open. Exact model-level
$F_{18}/F_{19}/F_{20}$ symmetry is established, with fresh auxiliary
assignments—not DRAT renaming. Record `199.62` provably forces a critical
catalogue arm and has an exact 24-formula strengthened cover, but the 3300 s
near and 600 s catalogue pilots were UNKNOWN; no complete near proof exists.
The reported ten-hour run was not performed and needs a suitable proof store.
Original source proof files are still missing for parents 10786, 18692, 18927,
63671 and 111686; only 1166 has existing local replacements among the six.

A further exact palette audit rejected the proposed 24-to-4 colour quotient:
the conditional U/T gadget transfer works, but the frozen row pins root edges
in all four literal colours. Every nonidentity recolouring therefore violates
unchanged root units, which fresh auxiliaries cannot repair. The 24-formula
cover remains supported; no smaller-cover impossibility theorem or parent
closure is claimed. All structural/identity checks and both palette Lean
kernels are reproducible in the [UPDATE 7 evidence
package](results/k58-row-update7-audit-2026-12-02/README.md). Large proofs are
outside Git, and the package does not advance the 101,594/11,585 or 66,750
counts or the Ramsey bound.

**Perfect-balance first-centre encoding, 2026-12-02:** the
[fully replayed evidence package](results/k58-pb-first-centre-2026-12-02/README.md)
gives an exact **144-to-24** model-equivalent case quotient and a shared-role
witness encoding preserving the physical projection of all six K15 witnesses.
The latter reduces 164,277 variables / 3,981,416 clauses to 162,303 /
1,411,244 (**64.5542% fewer clauses**) while retaining the unchanged
445,646-clause base. All 144 actual transfers, both 30 MB CNF identities,
180-forward/12-reverse valuations and 1,092 gluing requirements were replayed.
One fresh guarded CaDiCaL pilot was **OPEN at 600 s** and its incomplete
1,597,839,810-byte DRAT was deleted; no closure, solver speedup or retained
proof follows. Exact Lean codegree bounds give $\sum q\le11$ for the
centre-1/centre-2 overlaps, and the separately rebuilt fresh second-level
branch has **164,288 variables / 3,981,451 clauses (+11/+35)**, also unsolved.
The frozen 101,594/11,585 status, the wall, and the Ramsey bound are unchanged.

## 2. Lower bound: previous work

`results/`, `artifacts/` and `tools/` hold the earlier work on the lower bound
side: three verified non-isomorphic 4-colourings of K_50 (so `R >= 51`), a
kernel-checked Lean certificate, the primitivity theorem for triangle-free
4-colourings of `K_n` with `n >= 51`, and the analysis of the 1-defect K_51
near-miss. Start at [results/summary.md](results/summary.md).

## Reproducing

The K58 runner needs the handoff bundle (not redistributed here), python-sat
1.9.dev22, Kissat 4.0.4 and drat-trim. The bundle pins the python-sat version
string in its manifest, so the venv must be exact. The certificates under
`runs/` replay against formulas regenerated from that bundle; their case ids
are content hashes, so a replay either matches or fails loudly.
