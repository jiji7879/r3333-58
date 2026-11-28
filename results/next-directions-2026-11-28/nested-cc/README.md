# Nested cube-and-conquer: bounded pilot and audit

## Outcome

The nested mechanism has small end-to-end controls and a resumable, DRAT-checked
pilot. **The root query and wall row are still OPEN, and no Ramsey bound changed.**

The selected input is the reconstructed `(16,16,14,11)` parent conjoined with
the chosen cube `[-1413,1014]`. These literals are not units, pins, or root-unit
propagation consequences. This propagation check is not being presented as a
proof of logical nonimplication; the point is that the literals were chosen
without a derivation, so closing this specialised input alone would not close
the parent or row. No other branch was discharged by this experiment.

The source API, checkpoint semantics and execution limits are documented in
`tools/color-resolved-wallcc/NESTED.md`. Ordinary `wallcc` and its defaults are
unchanged.

## Records

- `progress.json`: the older 244-receipt checkpoint before the one-child
  continuation. Its depth terminology follows the original pilot summary.
- `continuation.json`: the new checked child underneath
  `r0011111111111111111110000011001100100100000`, with exact query/proof hashes.
- `resumed-parent-replay.json`: replay of that resumed depth-43 parent using the
  strengthened verifier (exact child names, rebuilt ordered-cube query, leaf
  DRAT replay and conditional-cover replay).
- `inner-subtree-replay.json`: the earlier independent two-child replay beneath
  node `r00111111111111111111101`.
- `updated-progress.json`: direct structural counts from all 245 saved receipts.
  The 206 "closed" nodes include 109 leaves and are a receipt-topology count,
  **not** a fresh replay of every completed subtree. Nested depth excludes the
  initial two literals. Recorded costs are not total outer-process wall time.
- `checks.json`: exit-zero runs of the nested control, native-leaf regression,
  22-check leaf-cert self-test and existing self-test on the final sources.
- `closed-subtree-example.txt`: old shallowest structurally closed-node names.

The root query remains open. The raw run has about 1.9 GiB of evidence and
1,167,842,671 bytes of checked leaf DRATs. It is deliberately retained outside
Git at `.scratch/nested-cc-pilot/run/`; no proof archive is committed here.
This is not a storage or general-speed improvement result.

## Final control result

All of these commands exited 0 on the final source versions:

```sh
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/test_nested_cc.py
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/test_native_leaf.py
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/leafcert_selftest.py
.scratch/k58/.venv/bin/python tools/color-resolved-wallcc/selftest.py
```

The nested controls exercise two-level global paths, conditional coverage,
parent DRAT composition in isolated and compact modes (the latter explicitly
`-U`), restart with no new native solve, SAT/model handling, duplicate-start
write protection, ordered-cube rebinding, truncated proofs and missing children.
They do not replay or certify the whole wall pilot.

## Next experiment

Do not repeat the same unbounded deep-first traversal as an expected speedup.
Use an explicitly bounded selected subtree or pending child, with proof-storage
and replay costs reported in advance. **No whole-pilot continuation was run.**
The checkpoint still has only one writer at a time; no process lock is claimed.
