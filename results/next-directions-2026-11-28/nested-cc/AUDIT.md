# Independent audit and repair of the nested-CC pilot

## Mathematical outcome

**No whole-query, wall-row, or Ramsey-bound result was obtained.** The actual
query is the frozen `(16,16,14,11)` first-tier parent conjoined with the chosen
assumption `[-1413,1014]`. Its SHA-256 and original plan ID remain

```text
8791f627a2e567785018d46b1a6fa15ced009fc0490b3bab4f218108182460a8
a69b85ffb9201c73abb1158c5be40eec767f53f068023f7aba676f6b0f18aaaa
```

The raw checkpoint was used for receipt inspection, small coverage repair and
bounded proof replays only. No further wall leaf search or unbudgeted whole-pilot
run was performed. `51 <= R_4(3) <= 62` is unchanged.

## Confirmed state

The receipt topology has 245 records: 135 `SPLIT`, 109 `CHECKED_UNSAT`, and one
`OPEN`; no `CHECKED_SAT` or `CHECK_FAILED`. It has 136 binary-tree leaves, of
which **27 remain pending** (26 lack receipts). There are 206 structurally
closed nodes including leaves, and 12 maximal structurally closed subtrees.
Those closure counts are topological, not a fresh DRAT replay of every leaf.
`updated-progress.json` lists the exact pending frontier.

The actual root query is not closed. There is no composed root `parent.drat`.
The one resumed child and selected completed subtrees passed real DRAT replays;
`resumed-parent-replay.json` records the current replay under the strengthened
verifier. In particular, `bounded-subtree-verification.json` records a complete
21.46-second replay of 11 leaves and 10 binary covers at nested depth 38. It
proves only `parent AND [-1413,1014] AND C_38` UNSAT (40 initial-plus-nested
assumptions); it is not a global result.

`m4-subtree-replay-audit.txt` records another member's compact composition for
that subtree: 302,287,093 bytes, hash prefix `086009b5…`, `drat-trim -i -U`
VERIFIED and a negative control against the unconditioned query. The member's
large generated proof was deleted after hashing, so the coordinator did not
re-replay that 302 MB standalone artifact. It did independently replay the 11
leaf proofs and all covers, giving the complete native-checked subtree induction
above. The depth-38 nested cube excludes the initial two literals.

All 135 split records now have their exact ancestor cube and query context, a
passing recorded cover check, and stored blocking files matching the recorded
hashes. Every checked leaf's query/proof hash still matches its artifacts.

## Repairs and regressions

The independent audits exposed and the coordinator fixed the following, with
small controls using the actual native solver/checker where applicable:

- `resume` now recomputes the immutable plan identity and rebuilds a wall query
  from `row_formula(tier)` plus `origin.initial_cube`. A changed origin is
  rejected even if someone supplies the correspondingly recomputed plan ID.
- Results distinguish `nested_root_cube` (empty), `assumed_cube` (the two chosen
  initial literals), and `query_sha256` (the pinned compound query). New runs
  default to no assumed cube; the pilot's pair is explicit, not a derived pin.
- Two old coverage artifacts, at `r` and `r0`, predated full conditional-cover
  construction. The root record was a two-unit tautology without the base body.
  The `r0` record omitted `-294` and recorded UNKNOWN, not exhaustive coverage.
  Both were rebuilt and verified. The old proof/input/receipt bytes are archived
  in `.scratch/nested-cc-pilot/run/legacy-cover-repair/`. No leaf was changed.
  See `legacy-cover-repair.json` for before/after hashes and replay results.
- A fresh split is published only after its cover passes. Every cached SPLIT is
  cover-checked again before descending. An inner conclusion replays both child
  subtrees and its exact conditional cover; exact `[n1,n0]` child names and an
  integer in-range split variable are mandatory.
- `accounted_wall_s` preserves previous attempts when an OPEN receipt is
  retried or replaced by a SPLIT. Retry does not refund earlier work. A new
  split preserves its preceding OPEN attempt in the running total.
- Budget increases persist in `budget.json`, separately from the immutable
  plan. Later plain resume does not silently forget the increase. Solver hash,
  native policy, checker hash and conflict cap remain receipt policy; changing
  them may require a fresh run directory, not an undocumented cache reuse.
- Fresh and resumed traversals both visit the positive child first. Nonempty
  `root_cube` uses absolute depth and rejects `len(root_cube) >= depth` instead
  of silently producing no splits. Flat empty-root callers are unchanged.
- Generated `selftest-work/` is gitignored. No raw CNF, DRAT proof, archive or
  generated baseline was committed.

The binary-cover formula reduces to `C(n)`, `not s`, and `s` under the ancestor
cube. Its DRAT check therefore independently certifies a well-formed
complementary pair, not the actual satisfiability of either child and not an
arbitrary multi-way coverage claim. Both children must close, and the root proof
must finally replay, before any parent-UNSAT claim.

## Timing and storage correction

The old **567.369-second** number is a **lower-bound receipt total**, not the
whole run's cost. All 135 old SPLIT receipts lacked their preceding OPEN attempt
cost because split creation overwrote it. A receipt-time analysis of the
corresponding continuous run observed approximately 994 seconds of span, not a
guaranteed complete outer-process measurement.

After archiving and checking the two old covers,
`recorded_accounting_s` is **567.657405**. This is the old lower bound plus
0.288054 s explicitly recorded for repair. The defensive programming and replay
work after the run is not a reason to relabel that as a complete wall-clock
cost. `remaining_budget_s`, rather than the old misleading wall-time name, is
the remaining attempt-accounting budget in new reports.

All 109 checked UNSAT leaf proofs still total **1,167,842,671 bytes**. The run
directory currently measures about **2.0 GiB allocated** (2,043,715,584 bytes
by `du -sB1`) including the preserved originals. The corresponding `du` value
is a measurement, not the sum of mathematical leaf-DRAT sizes. No storage win or solver
speedup follows. No full parent export was performed. One measured real leaf
required 49.37 MB of isolated composition versus 15.43 MB of compact
composition, starting from a 10.54 MB leaf proof; these are single-leaf cost
measurements, not validated whole-tree projections.

## Other independently checked findings

- An independent parser/reconstruction matched all **134,995** initial physical
  clauses exactly: 11,571 edge-colour clauses and 123,424 triangle-forbidding
  clauses for four-colourings of K58. The 438 additional all-physical clauses
  are the case pins. The remaining guarded counters and case restrictions are
  part of the frozen row; the nested experiment does not derive them or its
  own charge for itself.
- Stable incidence colour refinement on the exact emitted query reaches one
  class for every one of 19,533 variables and 184,337 clauses. Consequently the
  whole emitted CNF is rigid under variable renaming: no nontrivial
  sign-preserving variable permutation can transport a proof or merge branches.
  This is a result about this encoding, not an impossibility theorem for a
  different encoding. The coordinator independently reran that computation.
- Re-running the splitting heuristic in the pinned environment reproduced all
  **135/135** recorded split literals exactly, and all receipt cubes matched the
  path-derived cubes. The 27 pending node names agree independently; see
  `split-reproducibility.json`. This is environment-specific determinism, not a
  cross-platform guarantee or a closure proof.
- Unit propagation of the parent fixes 1,813 literals, including none of
  `±1413` and `±1014`; neither is a unit/pin. That is a propagation check, not
  a proof of logical nonimplication. Closing the restricted query would remove
  one of the 16 canonical colour cells on its two edges, not the other 15.
  There is no claim that exactly 15 independent solver runs are necessary.

## Checks and trust limits

Four small/regression suites exit zero on the final sources; see `checks.json`.
The nested suite includes direct `root_cube` calls, real native UNSAT/SAT
leaves, nested composition and replay, restart with no new native calls, policy
and origin binding, budget persistence, cumulative accounting, and legacy-style
invalid-cover rejection. Existing native/`leafcert`/`selftest` controls still
pass, including `leafcert`'s 22/22 checks and `selftest`'s empty-root exports.
They do not certify the whole wall run.

Native `drat-trim` is a checker, not a formally verified checker. The audit
swarm completed with six accepted directions; its evidence remains under
`.ultramath/smx0rigya/`; only the compact human
summary and replay metadata are in this directory. Raw proof archives stay out
of Git, and one writer per run directory remains a requirement rather than an
implemented lock.
