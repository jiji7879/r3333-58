# Opt-in nested cube-and-conquer

`nested_cc.py` is a separate experimental frontend. It does **not** alter the
ordinary `wallcc` runner, its frozen ledger, or its default engine and
certificate policies. It recursively splits a fresh ordinary CaDiCaL query when
the local 60-second/conflict cap returns OPEN. This is not continuation of a
saved CaDiCaL state: after a restart, only completed node receipts are reused.

The code and small controls are not evidence of a wall-row closure or of an
improved Ramsey bound. The measured pilot below remained OPEN.

## Result and policy invariants

For a node name `n` and ordered cube `C(n)`, the directory
`nodes/n/receipt.json` binds the original plan, `C(n)`, the node name, engine,
solver/checker hashes and conflict policy. Children are `n0` and `n1`, with
`[-v]` and `[v]` appended respectively, preserving literal order. `SPLIT`
resumption restores both the path and the selected variable.

Each UNSAT leaf has a native binary DRAT proof. On creation and replay its query
is rebuilt from the frozen root query and the full ordered cube. Self-consistent
hashes on an unrelated query are not enough. A timeout or conflict exhaustion is
OPEN, not UNSAT. A SAT leaf must supply a model checked against the root clauses
and its cube. Truncated or failed proofs never become closed leaves.

For a split with children `C(n0)` and `C(n1)`, inner coverage checks a DRAT
refutation of

```text
root_query AND C(n) AND NOT C(n0) AND NOT C(n1).
```

The initial query includes any chosen initial cube; the explicit `C(n)` units
are important to the conditional-cover construction. Each negated cube is one
clause, not a set of independently negated units. For a complementary binary
split this proof is unit-propagation-trivial: it checks the exact child-pair
construction, not an arbitrary multi-way cover or the actual UNSAT/SAT status of
children. Closure still requires both child refutations. `cover` uses its local `r`,
`r0`, `r1` names; `nested_cc.subcube` constructs the actual global path.
`cubing.make_tree` and `cubing.cover` accept `root_cube=()` so an inner split
cannot reselect an ancestor literal. With a nonempty root, depth is an absolute
cube length and must exceed its length; an accidentally truncated depth is an
error, not an empty tree. Their empty-root default is unchanged.

`verify_subtree` returns `CHECKED_UNSAT` for an inner node only after both child
subtrees replay and this coverage check replays. Cached `SPLIT` receipts are also
cover-checked before either child is visited; a failing cover is never published
as a fresh split. The saved inner receipt remains a `SPLIT` record; no status
string alone closes a tree. A full parent result
additionally requires composition of every terminal leaf, emission of the
bottom-up split guards, and actual DRAT replay of the resulting `parent.drat`
against the root query. The composition defaults to **isolated** mode: native
CaDiCaL may emit RAT steps, so compact RUP-only composition is opt-in, not a
guaranteed alternative.

A missing child, incomplete frontier, stale receipt policy, changed proof or
model, and an exhausted budget all prevent a parent-UNSAT claim. `verify`
rechecks saved evidence; it does not infer that all recorded split subtrees were
replayed during the original traversal.

## Invocation and checkpoint discipline

From the repository root, with the pinned virtual environment:

```sh
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/nested_cc.py run \
  --row 06861a3df60c08e409dd61965819af321f109e9b82bfd3bc5d05b2645362ec06 \
  --cube=-1413,1014 --tier first --out .scratch/nested-cc-pilot/run \
  --seconds 60 --conflicts 100000 --total-seconds 900 --method isolated
```

`--method isolated` is the default. `--method compact` uses the smaller guarded
composition and explicitly requires RUP-only replay.

The command is relative to the repository root. `verify` takes the run directory
and replays the saved tree. `resume` continues its receipt frontier. A duplicate
`run` is rejected before it can overwrite the working query. Its default is **no
initial assumption**; the displayed pair must be explicitly selected for this
pilot.

Resume recomputes the plan identity and, for a wall origin, rebuilds the frozen
row plus `origin.initial_cube` and checks its exact query hash. Result metadata
uses `nested_root_cube` for the empty recursive root, `assumed_cube` for that
initial assumption, and `query_sha256` for the actual pinned query (distinct from
the unpinned wall-parent hash). Budget increases are stored in `budget.json`,
bound to the unchanged plan ID, and are never reduced silently.

Solver hash, native policy, checker hash and conflict cap are receipt policy.
Changing them may require a fresh run directory rather than editing a closed
tree's receipts. Neither a different solver policy nor a different cube is
silently adopted.

Use exactly **one writer per run directory**. There is currently no process lock;
independent runs need separate output directories. Do not interrupt a check and
assume that a temporary attempt became a receipt. The receipt tree, rather than
`report.json` or a possibly stale `cursor.json`, is authoritative for resume.
The stored `report.json` may say `PREPARED` after an externally killed process.
In the pinned Python/PySAT environment, a coordinator rerun reproduced all 135
nested split choices exactly; this is an environment-specific reproducibility
result, not a platform-independent API guarantee.

`total_seconds` is cumulative accounting of recorded attempts and split/check
times. New receipts preserve earlier costs with `accounted_wall_s`; a budget
increase survives the next plain resume. It is not a hard deadline on every
replay, construction, disk write or external process. The outer process deadline
must be reported separately. Proof export/replay costs and storage remain
explicit costs of this prototype. Legacy receipt cost is incomplete: old code
overwrote OPEN-attempt timings when creating a split, and those costs are not
recoverable from the 245 old receipts.

## Preserved bounded pilot: what it establishes

The retained wall row is the `(16,16,14,11)` row whose ID is shown above. Its
reconstructed first-tier parent has SHA-256
`90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae`,
19,533 variables and 184,335 clauses. The experiment **chose** `[-1413,1014]`.
These are valid physical variable IDs but are not parent units, pins, or root
propagation consequences. The root query has SHA-256
`8791f627a2e567785018d46b1a6fa15ced009fc0490b3bab4f218108182460a8` and 184,337
clauses. Plan identity is
`a69b85ffb9201c73abb1158c5be40eec767f53f068023f7aba676f6b0f18aaaa`.

Consequently, even a completed root proof would establish only

```text
parent AND [-1413,1014] is UNSAT.
```

It would not close this wall row, the missing sibling branches of any other
cover, or an R_4(3) bound.

The preserved run was externally stopped after about 1,000 seconds. It has 245
receipts: 109 checked UNSAT leaves, 135 SPLIT nodes, and one OPEN node. The
receipt topology gives 206 closed nodes including leaves, with 12 maximal
structurally closed subtrees. There are exactly 27 unfinished leaves, including
26 without a receipt. The structural counts are not a claim that every leaf or
maximal subtree was freshly replayed. Two selected subtrees were
independently replayed: node `r00111111111111111111101`, whose two leaves are at
nested depth 24, and the depth-43 parent recorded in `resumed-parent-replay.json`.
The deepest saved checked leaf uses nested depth 45. These counts exclude the two
initial assumptions; add two for the total initial-plus-nested literal depth.

After one resumed child (split literal `-3906`), exact leaf-DRAT size is
1,167,842,671 bytes. Two pre-parent-cube cover records (`r` and `r0`) were
regenerated and checked, with their original records archived under the raw
run's `legacy-cover-repair/` directory. This changed no leaf or branch status.
The run directory plus those preserved originals measures about 2.0 GiB
allocated (2,043,715,584 bytes by `du -sB1` after repairs).
Current receipt accounting is 567.657 seconds: the old lower-bound 567.369
seconds plus 0.288 seconds of explicitly recorded cover-repair time. The old
567.369 comprises 508.834 seconds in retained attempt/check records and 58.535
seconds in split/cover records; the old split receipts lost the preceding
OPEN-attempt costs. The audit measured a roughly 994-second receipt-time span
for the corresponding continuous run, so this is emphatically not a faithful
full wall-time accounting. The mechanism works on the tested subtrees, but
this pilot demonstrates neither a storage win nor a general speedup. The whole
root query remains OPEN. Its 1.9 GiB checkpoint is intentionally untracked and
must be retained for independent replay or resumption; it is not a repository
release artifact.

Small receipts, the exact pending frontier and the audit/repair record are in
`results/next-directions-2026-11-28/nested-cc/`, especially `AUDIT.md`. All reported DRAT checks are
native checks by the bundled tooling, not a formally verified proof checker.
`bounded-subtree-verification.json` records a complete 11-leaf/10-cover replay
at nested depth 38. A member's separately reported 302 MB compact composition
passed RUP-only checking, but the generated artifact was deleted after hashing;
its storage or checking cost is not a whole-tree benchmark.

## Tests

From the repository root. These commands use the pinned project environment
with `python-sat==1.9.dev22`; `./k58.sh setup` in the unpacked solver bundle
creates that environment. Its absolute `.scratch` path is VM-local, not a
clone-independent artifact.

```sh
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/test_nested_cc.py
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/test_native_leaf.py
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/leafcert_selftest.py
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/selftest.py
```

The nested controls exercise a forced timeout, two levels of splitting, exact
full-path coverage, checked DRAT composition, restart without new native calls,
SAT, budget exhaustion, duplicate-start preservation, reordered-query and
origin/plan rejection, persistent budget increases, cumulative split accounting,
cached-cover rejection, exact absolute-depth guards and truncated-proof
rejection. Direct `root_cube` helpers are tested too. Compact export's RUP-only
checker option is observed directly. They do not benchmark the wall formula.

## Generic external DIMACS input

`nested_external.py` uses the same checked recursive engine without a K58 wall
row or marked-variable policy. A supplied CNF is canonicalised and frozen in the
run directory. Its default root has no additional assumptions and `row` is
`null`, so K58 special variables and physical limits are not inherited. The
splitter ranks the supplied formula's actual variables, including any ordering
auxiliaries. An optional nonempty `root_cube` is an explicit assumption, not a
pin or implication of the case.

```sh
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/nested_external.py run \
  --out .scratch/k52-six/star0-pilot \
  .scratch/k52-six/package/general/52_star_0.cnf.gz \
  --seconds 60 --total-seconds 240 --check-seconds 120 \
  --conflicts 100000 --max-nodes 32 --method isolated
```

Use a new output directory; duplicate starts are refused before query files are
overwritten. `--seconds` and `--conflicts` bound each fresh native attempt.
`--total-seconds` is accumulated attempt/split accounting, not a complete outer
wall deadline. `--max-nodes` is an optional number of receipts (default 32 for
this adapter; leaving `nested_cc` directly without that setting is unbounded).
Give the whole command its own outer timeout too. Cached receipts are reused,
including their preceding attempt accounting. As with the ordinary nested
runner, use one writer per output directory.

`nested_external.py verify --out DIRECTORY` rechecks the retained tree. Resume
uses the same directory with `--total-seconds SECONDS` or an increased
`--max-nodes`. Engine and native policies remain bound to the plan.
`--method isolated` remains the safe default for native RAT proofs;
`--method compact` is available with the same explicit RUP-only replay.
Zero-byte DRAT is permitted only after the real checker returns
`s VERIFIED` on an UP-inconsistent query; all nonempty stream-length checks are
unchanged.

For a `.cnf.gz` input, `origin.source_sha256` identifies the uncompressed source
text, whereas `query_sha256` and `input/query.cnf` identify the exact frozen CNF
used by the solver and proof checker. Neither is the gzip container's hash;
record the archive and member hashes separately when preserving provenance.

The K52 pilot needs an archive extraction step under `.scratch/k52-six/package`,
not a K58 reconstruction. All six supplied formula generators reproduced byte
identical CNFs and all six supplied K50 controls validated. That is a check of
these case formulas and their controls, not a general theorem about a complete
run or any other template family.
