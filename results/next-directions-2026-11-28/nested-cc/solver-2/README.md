# `k58-nested-solver-2.zip`: checked audit bundle

Start with [the consolidated review](../../../../review/K58_NESTED_SOLVER_2_REVIEW.md).

Archive: `attachments/there-s-this-paper-pajj/k58-nested-solver-2.zip`,
53,275,262 bytes, SHA-256
`57e586f11489ce60676460c0cd6c5aa0751fc7a638e4af68fe9d91d2690752ed`.

Swarm `smx1dotch` completed with all four bounded audit reports accepted.
The reports below are byte-for-byte copies of the final member submissions;
their `.scratch/` paths are relative to the named member's project directory,
not to this copy.

* [m1: cap producer and encoding](m1-cap-execution.md)
* [m2: twin symmetry semantics](m2-symmetry-audit.md)
* [m3: status, accounting and runtime evidence](m3-runtime-evidence.md)
* [m4: admission controls and query provenance](m4-admission-guards.md)

Two initial errors were corrected before acceptance: the actual H1 witness
falsifies 12 added clauses, not 64,296, and the status scripts now rebuild
isolated controls and exclude their own census entries. The coordinator reran
the corrected checks.

## Coordinator logs

* [cap-checks.log](cap-checks.log): exact parent/capped hashes, byte prefix,
  fresh allocation, required host premises, every counter's over-bound test,
  $R(3,3)=6$ enumeration, and all 8,690 boundary assignments.
* [symmetry-toy.log](symmetry-toy.log): SAT input accepted to an UNSAT
  symmetry-broken output, an asymmetric-edge rejection control, and exhaustive
  small lex-encoding checks.
* [admission-controls.log](admission-controls.log): the corrected 12-clause
  witness, a second glucose3 SAT-to-UNSAT auxiliary-asymmetry control, and the
  negative-bound receipt mismatch. The source is
  [coordinator_admission.py](coordinator_admission.py).
* [status-controls.log](status-controls.log): corrected hand-built tree,
  187-tree project census, unreachable-receipt control, and the two accounting
  totals for the real pilot.
* [pilot-status.log](pilot-status.log): two read-only/idempotent status calls
  over the 245-receipt pilot.

These are validation checks, not case certificates or performance benchmarks.
No full-row solver campaign was run. The actual parent, capped formulas and
receipt trees are retained outside Git:

```text
.ultramath/smx1dotch/m1/.scratch/work/
.ultramath/smx1dotch/m2/.scratch/toolruns/
.ultramath/smx1dotch/m2/.scratch/toy/
.ultramath/smx1dotch/m3/.scratch/ctrl*/
.ultramath/smx1dotch/m4/.scratch/lab/t/
.scratch/nested-cc-pilot/run/
```

From the repository root, the short coordinator control is:

```sh
.scratch/k58/.venv/bin/python \
  results/next-directions-2026-11-28/nested-cc/solver-2/coordinator_admission.py
```

The shorter original member scripts named in the reports are still under
`.ultramath/smx1dotch/`. They rely on the existing unpacked archives and pinned
environment; this bundle does not introduce a separately frozen replacement
environment. The archive itself is unchanged.
