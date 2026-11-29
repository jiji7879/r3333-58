# Nested cube-and-conquer: bounded pilot and audit

## Outcome

The nested mechanism has small end-to-end controls, a resumable DRAT-checked
pilot, and an independent source/artifact review. **The root query and wall row
are still OPEN, and no Ramsey bound changed.** No unbudgeted whole-pilot
continuation was run.

The selected input is the reconstructed `(16,16,14,11)` parent conjoined with
the explicitly chosen cube `[-1413,1014]`. These are not unit/pin or
root-propagation consequences. This is not being presented as a proof of
logical nonimplication. Closing this specialised input alone would not close
the parent or row. No other branch was discharged by this experiment.

Read **[AUDIT.md](AUDIT.md)** for the confirmed defects and their checked
repairs, and `tools/color-resolved-wallcc/NESTED.md` for the source API,
checkpoint semantics and execution limits. Ordinary `wallcc` and its defaults
are unchanged.

**2026-11-29 attached archive review:** all four audits of `smx1dotch` are
accepted. The exact 681-cap layer is a sound strengthening of the frozen parent,
but has no cap DRAT derivation. The new symmetry tool has an explicit
SAT-input/UNSAT-output counterexample when auxiliary clauses are asymmetric;
its successful guard does not establish the original-row lift. The advertised
runtime/frontier tables have no backed run receipts here. See the [consolidated
review](../../../review/K58_NESTED_SOLVER_2_REVIEW.md) and [reproduction
bundle](solver-2/README.md). No row or cover status changed.

## Current records

- `updated-progress.json`: direct structural counts from all 245 saved receipts,
  **including the exact 27-leaf pending frontier**. There are 109 checked
  leaves, 135 splits, one OPEN record and 12 maximal structurally closed
  subtrees. Structural closure is not an independent replay of every subtree.
  Old timing is a lower bound, not a complete wall-clock measurement.
- `origin-validation.json`: plan identity and exact frozen-row-plus-initial-cube
  validation under the repaired `resume`.
- `legacy-cover-repair.json`: preservation, regeneration and replay of the two
  legacy `r`/`r0` covers. Original proofs, CNFs and receipts are archived in the
  raw run. No leaf or branch status changed.
- `continuation.json`: the checked child underneath
  `r0011111111111111111110000011001100100100000`, with query/proof hashes.
- `bounded-subtree-verification.json`: coordinator replay of the full 11-leaf,
  10-split depth-38 subtree. Its query is the already conditioned base query
  plus 38 nested literals (40 assumptions overall).
- `m4-subtree-replay-audit.txt`: member m4's additional standalone compact
  composition and RUP-only replay log for that same bounded subtree. Its large
  generated proof was not retained for a second coordinator replay; this is
  separate evidence from the complete 11-leaf coordinator replay immediately
  above.
- `resumed-parent-replay.json`: that parent's replay under the strengthened
  verifier; the origin rebind is recorded separately above.
- `inner-subtree-replay.json`: the earlier independent two-child replay beneath
  `r00111111111111111111101`.
- `progress.json`: the older 244-receipt snapshot, retained for provenance.
- `closed-subtree-example.txt`: old shallowest structurally closed-node names.
- `split-reproducibility.json`: the coordinator independently reran the frozen
  heuristic and recovered all 135 recorded split decisions and all 27 pending
  node names in this pinned environment.
- `checks.json`: all four control commands exit zero on the final sources.

The raw run has about 2.0 GiB allocated, including archived legacy copies
(2,043,715,584 bytes measured by `du -sB1` after repairs).
Its checked leaf DRATs total 1,167,842,671 bytes. It remains outside Git at
`.scratch/nested-cc-pilot/run/`; no proof archive is committed. This is neither
a storage win nor a general solver speedup.

## Final control commands

```sh
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/test_nested_cc.py
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/test_native_leaf.py
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/leafcert_selftest.py
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/selftest.py
```

The pinned environment uses `python-sat==1.9.dev22`; its `.scratch` path is
VM-local. See the source documentation for setup and exact limitation details.
Native proof checking is not a formally verified checker.

## Next experiment

Do not assume that deeper-first traversal is faster or that the roughly 994 s
observed legacy receipt span can be charged against a 900 s attempt budget.
Do not launch another global deep run as an expected speedup. If a bounded
continuation is authorised, select an explicit pending child from
`updated-progress.json`, use a single writer, and charge new attempts/splits and
storage explicitly. The terminal DRAT composition and replay are unmeasured at
whole-tree scale, even if the 27 pending leaves eventually close.
