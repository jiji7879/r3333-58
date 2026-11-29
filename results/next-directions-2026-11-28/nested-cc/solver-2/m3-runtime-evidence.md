# d4 — runtime evidence and progress audit of `k58-nested-solver-2.zip`

Member m3, direction d4. Archive `attachments/there-s-this-paper-pajj/k58-nested-solver-2.zip`,
sha256 `57e586f11489ce60676460c0cd6c5aa0751fc7a638e4af68fe9d91d2690752ed`, 53,275,262 bytes
(recomputed with `sha256sum`, matches the task hash).

Artifact identity (extracted to `.scratch/arcfull/`, hashes recomputed and compared to
`k58-solver/modified-manifest.json`, all four agree):

| file | sha256 | bytes |
|---|---|---|
| `k58-solver/NESTED_CC.md` | `ebd05294c4bb9564364566df947b20002a1134b1fdc79e1b3bb1e89f966294c9` | 5500 |
| `k58-solver/nested-cc/k52cc.py` | `a4a1ffed7bdc34b5510c98c9377aa64d6c5333885f3954e1e326e4ccf7e476f0` | 28832 |
| `k58-solver/nested-cc/root_caps.py` | `ac4677e139c6026682dfcb7e4d1b928462a99f512ed4b9d490258660389792de` | 3511 |
| `k58-solver/nested-cc/twin_symmetry.py` | `b3da27d25b5b81d070445e5b2c3c1bb60222d80f998d03a7d02dda62a637f980` | 6362 |

`modified-manifest.json` also carries `proof_scope`: *"optional validated variants only; no
wall/Ramsey/performance completion claim"*. `nested status` is **new in this archive** (present in
`d2`, absent from the previous archive's `k52cc.py`; `root_caps.py` and `twin_symmetry.py` are new
files). Old/new `NESTED_CC.md` diff: the only additions are the caps table, the status paragraph,
the symmetry table and the Kissat-probe table — i.e. every number audited below is new in `d2`.

## 1. What `nested status` actually computes (source, then executed)

`./k58.sh nested status` is not a subcommand of `nested_cc.py`; `k58.sh cmd_nested`
(`k58.sh:154-170`) dispatches `symmetry` -> `twin_symmetry.py`, `caps` -> `root_caps.py`, everything
else -> `k52cc.py`, whose `main` gained `status` (`k52cc.py:267`, `k52cc.py:320-322`). The
implementation is `def status(out)` at `k52cc.py:400-471`.

Read from source, then confirmed by execution:

* Walks the receipt tree from node `r`; `SPLIT` descends into `rec["children"]`.
* `closed_leaves` = receipts in state `CHECKED_UNSAT` **or** `CHECKED_SAT` (`k52cc.py:442-444`).
* `pending` = every non-closed state, i.e. `NOT_RUN` (child with no receipt), `OPEN` (tried, hit
  its per-leaf cap) and `CHECK_FAILED`. `pending_by_state` is the breakdown.
* `pending_depth` = min/median/max of the **split level**, not of cube length. The walk starts at
  node `r` with depth 0, so an initial `--cube` (if any) is not counted either: a reported "deepest
  level 86" is 86 splits below the root.
* `open_share_uniform` = sum over pending leaves of `prod 1/|children|`; `closed_share_* = 1 - open`.
* `open_share_weighted` = same walk with child weight `exp(-alpha*up_counts[c])`, zero for a child
  whose lookahead `feasible` flag is false, normalised over the split's children; `alpha` =
  `plan["lookahead_alpha"]` (default 0.1).
* `spent_solver_seconds` = sum over **all** receipts found by `nodes/r*/receipt.json` of
  `accounted_wall_s`, else `elapsed_wall_s`, else `split_wall_s` (`k52cc.py:453-454`).
* `budget_seconds` = `budget.json["total_seconds"]` if that file exists, else `plan["total_seconds"]`.
* `note`: *"shares are progress indicators only; OPEN is not a refutation"* (`k52cc.py:470`).

Control 1 — hand-built tree (`.scratch/ctrl`, 2 splits, 4-way, `up_counts=[1,2,3,4]`,
`feasible=[T,T,F,T]`, leaves UNSAT(10 s) / SPLIT / OPEN(5 s) / CHECK_FAILED(2 s)),
run by calling the archived `k52cc.status` with the pinned interpreter
(`.scratch/k58/.venv/bin/python`, 3.12.14, python-sat 1.9.dev22), script
`.scratch/status_probe.py`. The script deletes and rebuilds `.scratch/ctrl` from empty on every
run, so reruns print identical numbers (`diff` of two consecutive runs is empty):

```
CONTROL: {"budget_seconds":540,"closed_leaves":1,"closed_share_uniform":0.25,
"closed_share_weighted":0.37797814,"nodes":5,"note":"shares are progress indicators only;
OPEN is not a refutation","open_share_uniform":0.75,"open_share_weighted":0.62202186,
"pending":6,"pending_by_state":{"CHECK_FAILED":1,"NOT_RUN":4,"OPEN":1},
"pending_depth":{"max":2,"median":2,"min":1},"spent_solver_seconds":19.0,"splits":2}
```

This checks the doc's two formulas exactly: uniform `4^-depth` (0.25 at depth 1, 1/16 per child at
depth 2) and weighted `e^-0.1/(e^-0.1+e^-0.2+e^-0.4) = 0.37797814`. It also shows `pending` is not
"untried": 4 `NOT_RUN` + 1 `OPEN` + 1 `CHECK_FAILED`.

Control 2 (`.scratch/status_probe2.py`) uses its **own** tree `.scratch/ctrl2`, rebuilt from empty
on every run (2 leaves: CHECKED_UNSAT 10 s, OPEN 5 s; reruns diff-clean). Adding an **unreachable**
receipt `nodes/r9` (CHECKED_UNSAT, 100 s) takes `nodes` 3->4 and `spent_solver_seconds` 16.0->116.0
while `closed_leaves` (1), `pending` (1) and both shares (0.5) are unchanged. The document-level
totals and the tree-level progress therefore come from different node sets.

Accounting chain (`nested_cc.py`): `accounted_wall_s = carried + elapsed_wall_s` (`:473`, `:561`,
`:614`), so attempts across `resume` accumulate on the node; `elapsed_wall_s` is measured from
`started = time.monotonic()` (`:421`) to after the leaf's `check_trace`/face value check (`:469`), so
a leaf's number contains **solver + DRAT replay**, not solver CPU alone. The run's budget guard is
`remaining() = total_seconds - spent_records()` (`:646`), and `spent_records` (`:617-644`) sums the
same receipts but with an extra innermost fallback term `conditional_cover_repair_seconds`.
`--jobs` only sets `run.jobs` on the object (`k52cc.py:336`, `k52cc.py:389`) and is **not** part of
`spec`, and `plan.json` is `spec` verbatim (`nested_cc.py:270`, `:304`). Consequences:

* `spent_solver_seconds` is a **cumulative attempt clock** (sum over leaves of solver+replay+split
  probe), not wall time; with `--jobs j` the wall time is smaller, and the job count is not recorded
  in any artifact, so a finished run directory cannot be converted to wall time after the fact.
* `nested status` and the budget guard disagree slightly **in the same package**: on the real tree
  below, `status` = 567.369 and `spent_records` = 567.657 (difference = the tree's total
  `conditional_cover_repair_seconds`, 0.288; both sums recomputed by `.scratch/status_probe4.py`).

## 2. Cross-check on the only real nested receipt tree in the project

`.scratch/nested-cc-pilot/run` (245 receipts: 135 SPLIT, 109 CHECKED_UNSAT, 1 OPEN; plan
`total_seconds=900`, `seconds=60`, `conflicts=100000`, no `lookahead_alpha`, no `policy` — a legacy
cadical pilot). Running the archived `status` (`nested_cc.py` tree unchanged, read-only):

```
closed 109  pending 27  pending_by_state {'NOT_RUN': 26, 'OPEN': 1}
depth {'min':1,'median':14,'max':38}  spent 567.4  budget 900
mtime/size digest before==after, idempotent: True
```

This reproduces, from receipts, the previous independent audit of that same tree
`results/next-directions-2026-11-28/nested-cc/updated-progress.json`
(`checked_unsat_leaves: 109`, `frontier_pending_leaves: 27`, `file_elapsed_records_s: 567.657`).
So the new `status` implementation is consistent with an independent count on real receipts, and
`status` is read-only (SHA-256 of the whole `(path, mtime_ns, size)` listing unchanged) and
idempotent. Depth caveat in the same tree: deepest split receipt has `cube` length 45 while
`pending_depth.max` = 38, i.e. status depth counts **levels**, and here levels ≠ literals. For the
palette engine they coincide, because a split is four-way over one exact-one group and each child is
`cube + [lit]` (`palette_cc.py:227`). The doc's "deepest level 86" is a cube depth only if those runs
were palette runs, which the doc does not say.

## 3. Reproducible receipt facts vs narrative-only numbers

Searched the archive (`unzip -l`, 1196 entries; `.scratch/ziplist.txt`) and the project.

* The archive ships **no** run artifacts for any nested claim: no `plan.json`, no `nodes/`, no
  `receipt.json`, no `budget.json`, no `.caps.json` receipt, no per-cube table, no cube file, no log
  of a nested or symmetric run. The only JSON data are the pre-existing `color_cache/benchmarks/*`
  (WALL colour cache) and `modified-manifest.json`.
* Project census (`.scratch/status_probe.py`): 433 `plan.json` files are found under the repo
  (excluding `attachments/` and `.git/`); 2 of them are **this member's own** control trees
  (`.ultramath/smx1dotch/m3/.scratch/ctrl`, `.../ctrl2`) and are excluded by path prefix — the script
  prints the excluded list — leaving 187 nested-like run directories belonging to the project. (The
  excluded list contains whichever of the two control trees exists at that moment; the 187 project
  trees are unaffected.) The
  archived `status()` was run on all 187 with 0 errors, and two consecutive runs produce byte-identical
  census output. Extremes: max `closed_leaves` = 109, max `pending` = 27, max `pending_depth` = 38 —
  all on `.scratch/nested-cc-pilot/run`. Budgets seen: {5,8,12,20,30,40,50,60,100,120,121,240,300,
  600,900}. Next largest trees: `.scratch/k52-six/star0-pilot` 14/5/18 (240 s) and
  `.ultramath/smx0vew60/m3/work/E2/run` 17/7/8 (600 s). The scan also says explicitly: no tree with
  `closed` in {83,145}, `pending` in {197,66} or depth in {36,86}.
* **No project tree matches 83 closed, 145 closed, 197 pending, 66 pending, maxdepth 86 or maxdepth
  36.** No 540 s plan budget occurs outside my own control trees (the 187 project trees top out at
  900 s; 540 appears only in `.scratch/ctrl`, which I built to exercise the status fields).

Conclusion: the caps timing table (98.6 / 56.4 / 104.7 / 58.4 s; 2,189k / 1,030k / 2,318k / 1,075k
conflicts), the symmetry table (83 vs 145 closes, 197 vs 66 pending, 86 vs 36 deepest level) and the
Kissat probe row ("6 to 7 s" each vs "none closed (1.1M+ conflicts)") are **narrative-only
measurements**. Nothing in the archive or in the project lets a reviewer re-derive them; the archive's
own `proof_scope` disclaims performance claims. Only the status/exit/per-run semantics are
reproducible (sections 1-2), and `root_caps.py`/`twin_symmetry.py` outputs would be (their counts are
recomputed by the tools, not shipped as receipts).

## 4. Are the reported figures comparable / meaningful completion statistics?

1. **Different formulas.** The "with symmetry" column is a different CNF (the doc says +6,020
   clauses on top of pentagon+caps), not the same instance under a different heuristic. Per-leaf
   counts at equal budget are therefore not a like-for-like comparison, and the tighter formula has
   strictly more clauses to refute.
2. **Unstated per-leaf caps.** `--seconds` / `--conflicts` are plan fields that decide whether a leaf
   ends `CHECKED_UNSAT` or `OPEN`. The table gives neither, so even with receipts the closure counts
   would not be reproducible. (The doc states these for the earlier 21-node pilot — "10 s / 300k" —
   but not for this table.)
3. **"540 s" is ambiguous.** If it is `total_seconds`, it is a cumulative attempt budget: summed
   per-node solve+replay time, independent of `jobs`, and cumulative over resumes. With `1 job` wall
   time is close to it, but the archive cannot tell the difference, and `jobs` is not persisted.
   If it is measured wall time, that is a different (and unstated) quantity.
4. **Counts are descriptors, not completion.** `closed_leaves` and `pending` are raw leaf counts on
   two different trees. 83+197 = 280 leaves vs 145+66 = 211 leaves at the same budget: the
   symmetric run did *fewer, more expensive* leaves. The only normalised completion numbers `status`
   offers (`open_share_uniform`, `open_share_weighted`, and the closed shares) are not reported in
   the doc at all. Both the doc and the code call the shares indicators, not probabilities.
5. **"Untried branches" is not a status quantity.** `pending` includes `OPEN` (tried, capped) and
   `CHECK_FAILED`. The table's word "untried" is stricter than anything `status` prints; the
   `pending_by_state` split shipped by the tool is what distinguishes them.
6. **`closed_leaves` mixes SAT with UNSAT.** It counts `CHECKED_SAT` as closed and prints no
   closed-by-state breakdown, so "145 closes" cannot, from `status` output, be separated from a
   checked model. For a refutation claim that distinction matters.
7. **Depth is not difficulty.** 86 vs 36 is the deepest pending stack level; on an unbalanced depth-
   first palette dive a level is one decided colour literal, so it says the plain run left a long
   thin branch open (13 vertices x ~6.6 colours is already ~86 levels of the enumerated class-1
   edges the doc describes), not that the symmetric run is closer to closure.
8. **Kissat probe row is a post-hoc sample.** The cubes are named only as "depth 18, 22, 26, 30 of
   the symmetric run"; the left cell's cubes are not identified at all, and if they are plain-run
   cubes at those levels they are different clause sets from a different tree. Four cubes chosen from
   a frontier that had already closed 145 leaves, against (presumably) the plain run, cannot support
   "each closed in 6 to 7 s" as a symmetry effect. The doc applies the right caveat to the six caps
   cubes ("lie on one path, so they are not independent samples") but not to this row.

## 5. Code/doc agreements verified

* `k58.sh nested` help line lists `run|resume|verify|status|caps|symmetry|doctor|smoke|test` and
  `cmd_nested` implements exactly that dispatch (`k58.sh:154-170`); `k52cc.py` `main` has `status`
  with a required `--out` (`k52cc.py:267-269`, `:320`). Documentation of the command surface matches
  the code.
* Uniform/weighted share formulas, the `note` string, and the "read-only" claim match the code.
* `status` requires a `plan.json` (`k52cc.py:410`), so it reports nothing for a directory without
  one.

## 6. Limits of this audit

* No nested run, no caps run and no symmetry run was executed (30 s native cap); nothing here
  verifies or refutes 83/145, 197/66, 86/36, the caps timings or the probe timings — those are
  reported as unbacked, not as false.
* The pilot tree is from the earlier archive generation; it is used only to validate the schema,
  the accounting chain and the read-only property of `status`.
* Group sizes 13/9/9, 15 key vertices and 6,020 clauses are not checked here (m1/m2 directions).
* Native compute used: under 5 s total (`status()` over 187 trees + 245-receipt tree + controls).
* The census excludes this member's own directory by path prefix and says so; it is a census of the
  project as it stood during this run (other members' live trees of this swarm are included if they
  have a `plan.json`).

## Reproduction

```
sha256sum attachments/there-s-this-paper-pajj/k58-nested-solver-2.zip
unzip -o -q $ZIP 'k58-solver/nested-cc/*' 'k58-solver/NESTED_CC.md' -d .ultramath/smx1dotch/m3/.scratch/arcfull/
.scratch/k58/.venv/bin/python .ultramath/smx1dotch/m3/.scratch/status_probe.py   # control (rebuilt) + census
.scratch/k58/.venv/bin/python .ultramath/smx1dotch/m3/.scratch/status_probe2.py  # unreachable-receipt control (own tree)
.scratch/k58/.venv/bin/python .ultramath/smx1dotch/m3/.scratch/status_probe3.py  # read-only + idempotence on pilot
python3 .ultramath/smx1dotch/m3/.scratch/status_probe4.py                        # status sum vs spent_records sum
```

Outputs are saved next to the scripts as `status_probe.out`, `status_probe2.out`, `status_probe3.out`
and `status_probe4.out`; `status_probe.rerun.out` and `status_probe2.rerun.out` are second runs, and
`diff` against the first runs is empty.
