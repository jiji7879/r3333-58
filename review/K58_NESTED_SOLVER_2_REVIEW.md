# K58 nested solver 2: independent review

## Outcome

The new archive is a set of **optional strengthened queries**, not a completed
row proof. The cap argument is sound for the frozen parent, and the exact cap
encoding reconstructs. The symmetry mechanism does **not** by itself justify
lifting UNSAT to its input: an explicit SAT input with asymmetric auxiliary
clauses becomes UNSAT after the accepted symmetry-breaking step. The reported
runtime and frontier tables have no shipped receipts and are not independent
performance evidence here.

No row, profile or cover status changed, and **no Ramsey bound moved**. No
full-row search was launched, no full-row proof was composed, and no new Lean
check was needed for this bounded audit.

Archive pin:

```text
attachments/there-s-this-paper-pajj/k58-nested-solver-2.zip
53,275,262 bytes
sha256 57e586f11489ce60676460c0cd6c5aa0751fc7a638e4af68fe9d91d2690752ed
```

Four independent audits of swarm `smx1dotch` were accepted after coordinator
replay. Two initial reports required narrow corrections (a false-clause count
and non-idempotent census controls); both corrections were rerun and checked.
The accepted reports and coordinator logs are preserved in
[`results/next-directions-2026-11-28/nested-cc/solver-2/`](../results/next-directions-2026-11-28/nested-cc/solver-2/).

## 1. Root caps: the mathematics and exact bytes hold

For root row `00457a253b04`, the archive's roster regenerates the expected
ordinary first-tier parent:

| artifact | result |
|---|---|
| parent SHA-256 | `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71` |
| parent header | `p cnf 17847 169339` |
| caps / added clauses / new auxiliaries | **681 / 58,243 / 27,590** |
| capped SHA-256 | `244746ab5cef6633fd2258d59f277dba6d79dc6c2a41db0fdc8c3967a633f695` |
| capped header | `p cnf 45437 227582` |
| auxiliary interval | `[17848,45437]` |

The actual `root_caps.py` producer generated this receipt; it is not an
estimate from a different counter. The original body is preserved byte for
byte after the header. The added variables are fresh, contiguous, and disjoint
from the parent's own auxiliary block. There are 313 direct units (272
positive, 41 negative), and all 134,995 host ALO/AMO/triangle clauses are
present.

### Why the cap follows

For a vertex $p\ne r$, colour $d$, and another root colour class $R_i$ with
$i\ne d$, let

$$S=\{x\in R_i\setminus\{p\}:\operatorname{col}(p,x)=d\}.$$

An edge inside $S$ can use neither $d$ (a triangle through $p$) nor $i$ (a
triangle through $r$). The other two colours remain, so six vertices would
contradict $R(3,3)=6$; consequently $|S|\le5$. Sequential counters then encode
the residual bound after explicit true/false units are simplified away.

The coordinator independently reran the tests on the emitted bytes:

* all **55,109 distinct parent clauses** required by the local $R(3,3)=6$
  arguments are present, with zero missing;
* the list of **681** counters and their **58,243 clauses** reconstructs
  in order;
* all 681 counter groups refute their explicit over-bound controls;
* for all ten occurring $(n,k)$ shapes, all **8,690** weight-$k$ assignments
  extend to the fresh counter cells; no free input literal occurs positively
  in its own counter, so all lower-weight assignments extend as well;
* exhaustive enumeration of the 32,768 two-colourings of $K_6$ finds zero
  triangle-free ones.

Together with disjoint fresh allocation, this supports the projection-level
statement that every parent model extends to a model of parent+caps. Therefore,
for this genuine parent,

$$\operatorname{UNSAT}(\mathrm{parent+caps})
\Longrightarrow \operatorname{UNSAT}(\mathrm{parent}).$$

That is a **semantic cap-strengthening argument**, not a DRAT derivation of the
caps. A checked DRAT proof against capped CNF proves capped CNF, not a full
original-row certificate without this additional argument. This audit did not
re-run the older Lean sequential-counter bridge.

The three skipped candidate triples are `(16,1,0)`, `(16,1,2)` and `(16,1,3)`.
They have nonempty, fully pinned physical candidate sets with five true pins;
their residual **free** sets are empty. Also, simplifying only direct units is
sound but not maximal: 935 residual literals in 216 caps are already excluded
through sibling AMO constraints. Ignoring that distinction spoils local
non-vacuity tests.

### Admission gap

`root_caps.py` only checks that the 57 root-class pins are positive units. It
does not require host ALO/AMO/triangle clauses or compare the input's hash to
the expected parent. A 57-pin-only CNF is accepted and receives 684 caps and
64,296 clauses, although those caps are not consequences of that input.

Under the report's explicit witness (57 pins plus
$\operatorname{col}(16,x,0)=1$ for $17\le x\le22$, everything else false),
**12** added clauses are false. This proves the missing-precondition gap. An
initial report saying "all 64,296" had a negative-literal evaluation bug and
was corrected and independently recounted.

Contradictory positive/negative pins are also accepted; this is harmless for
soundness but demonstrates that the admission guard is not a consistency check.
On one `bound<0` test the output contains one empty clause and no new variables,
while its receipt nevertheless claims `caps=180` and aux `[6613,14712]`.
The contradiction is correct, the receipt's description is not.

See [the exact execution and semantic checks](../results/next-directions-2026-11-28/nested-cc/solver-2/m1-cap-execution.md)
and [the hostile-input and provenance audit](../results/next-directions-2026-11-28/nested-cc/solver-2/m4-admission-guards.md).

## 2. Twin symmetry: valid lex constraints, an unchecked lift

The real parent reproduces three twin groups:

```text
[17..29]  (13 vertices)
[35..43]  (9 vertices)
[49..57]  (9 vertices)
```

Keys are `[1..15]`. Adjacent twins produce 28 pairs, each with 215 clauses:
**6,020 added clauses and 392 fresh guard variables**. The reported output
hashes also reproduce:

```text
parent + lex:  836c98e808f86f216d8d337b1ae72aeb052fea2626834fe9307262c5cfad0f71
capped + lex:  071c987791a58909e9607fdce2621d9d2eb180201d50531d944b2f5f182d5058
```

The lex encoding itself is correct in exhaustive exactly-one-colour tests:
136 of 256 vector pairs for two keys and 2,080 of 4,096 for three keys, exactly
the intended lex order. The member's independent reimplementation confirms the
28 edge-layer invariance checks with zero failures.

### The explicit counterexample

`twin_symmetry.py` examines only clauses all of whose variables are physical
edge variables. It never checks clauses containing auxiliary variables. Such
clauses amount to 34,031 of 169,339 parent clauses and 92,004 of 227,582 capped
clauses.

A small construction over the observed row layout gives a 57-clause input
with a complete satisfying assignment. The tool accepts its
edge layer and emits lex constraints. The output is UNSAT by unit propagation
because auxiliary clauses force opposite colours at the first key. Adding an
asymmetric physical clause instead is rejected, confirming that the edge check
has teeth while the auxiliary-layer gap is the actual escape. A separate real
`glucose3` control with ALO/AMO, the actual row pins and two auxiliary
constraints likewise gives **input SAT, accepted output UNSAT**.

Hence the tool's acceptance alone does **not** imply

$$\operatorname{UNSAT}(\mathrm{input+lex})
\Longrightarrow \operatorname{UNSAT}(\mathrm{input}).$$

To use that implication, establish that every input model remains a model after
the twin swaps needed to attain lex order. It is enough for the **relations**
projected on the physical variables to be invariant; the actual sequential-
counter clause sets need not be literally clause-invariant.

The cap relation family passed the member's 681-set checks over all 28 swaps.
That covers the cap layer, not automatically every other auxiliary layer. The
sending thresholds, support tables and colour-pivot-related layers still need
an explicit relational-invariance certificate on the exact composed query.
The archive's source commentary asserts these properties; the tools do not
check them. No unconditional capped+lex-to-row certificate is accepted here.

Minor interface issues also observed: `--keys 0` silently adds no clauses, a
no-key case can silently do nothing, and zero guard allocation can produce a
receipt interval `[nv+1,nv]` even when lex clauses were added.

See [the symmetry audit](../results/next-directions-2026-11-28/nested-cc/solver-2/m2-symmetry-audit.md)
and its [coordinator counterexample log](../results/next-directions-2026-11-28/nested-cc/solver-2/symmetry-toy.log).

## 3. Provenance stops at the external CNF

A normal `--row` invocation regenerates the frozen parent; it does not silently
admit a capped or symmetry-broken file. These strengthened CNFs enter via
`--cnf FILE` and are recorded as an external DIMACS source with a source hash.
`check_wall_row()` does not reattach such a run to the wall row on resume or
verify.

This is a defensible separation, but it must remain visible in all reports:

* a proof against `parent+caps` still needs the semantic cap argument and the
  genuine-parent precondition;
* a proof against `parent+caps+lex` additionally needs the exact-query
  relational-invariance argument for all relevant layers;
* a complete leaf tree still needs coverage and a composed replay;
* neither chain becomes an ordinary frozen-ledger case certificate merely
  because the external file's SHA is recorded.

The archive's `.caps.json` and `.symmetry.json` receipts explicitly state part
of this scope. They are not DRAT proof transports for these arguments.

## 4. `nested status`: what the numbers mean

The source and corrected controls establish the following exact semantics.

| field | actual meaning |
|---|---|
| `closed_leaves` | `CHECKED_UNSAT` **plus `CHECKED_SAT`** |
| `pending` | `NOT_RUN`, capped `OPEN`, and `CHECK_FAILED` |
| `pending_depth` | split levels below root, not necessarily cube length |
| `open_share_uniform` | branching-factor-weighted share of reachable pending leaves |
| `open_share_weighted` | lookahead-weighted share; infeasible children get zero weight |
| `spent_solver_seconds` | sum over **all** receipt files, including unreachable ones |

The shares are indicators, not probabilities or proof completion. An
unreachable test receipt increases `nodes` by one and `spent_solver_seconds` by
100 while leaving closed leaves, pending leaves and shares unchanged.

The 245-receipt pilot tree gives 109 closed leaves, 27 pending
(26 `NOT_RUN`, one `OPEN`) and maximum pending depth 38. Its status sum is
567.369 seconds, while the budget-accounting expression gives 567.657; the
0.288 difference is `conditional_cover_repair_seconds`. Status is read-only
and idempotent on this tree. This pilot validates schema/count semantics only;
it is unrelated to the new performance table.

`spent_solver_seconds` is a cumulative attempt/solve/replay/split charge, not
solver CPU and not necessarily elapsed wall time. Under resumptions it
accumulates, and under jobs it need not match wall time. `jobs` is not stored
in the plan, so a completed directory cannot recover its wall-clock
interpretation after the fact.

## 5. The published performance table is not independently supported

No `receipt.json`, run `plan.json`, node tree, cube file or per-cube log for the
new claims ships in the archive. The corrected project census ran the archived
`status()` on **187 project nested-like directories**, excluding the member's
own controls, with zero errors. No directory had closed leaves in `{83,145}`,
pending leaves in `{66,197}`, or maximum depth in `{36,86}`, and no non-control
tree had a 540-second plan budget. That census is necessarily a snapshot of
this workspace, not a universal nonexistence proof.

Consequently the following remain **narrative-only measurements**, not verified
or disproved by this review:

* 98.6/56.4 second and 104.7/58.4 second cap probes and their conflict counts;
* 83 versus 145 closes, 197 versus 66 pending, and depth 86 versus 36;
* four selected Kissat probes closing in 6–7 seconds or exceeding 1.1 million
  conflicts.

Raw leaf counts on two different trees, generated from two different CNFs,
with unstated per-leaf time/conflict budgets and an ambiguous attempt/wall
budget, do not establish a speedup. Checked SAT is included in "closed";
`OPEN` is tried-but-unfinished; depth alone is not progress. The separate
probe cubes are not a controlled sample.

See [the runtime audit](../results/next-directions-2026-11-28/nested-cc/solver-2/m3-runtime-evidence.md),
[status controls](../results/next-directions-2026-11-28/nested-cc/solver-2/status-controls.log),
and [the actual pilot status replay](../results/next-directions-2026-11-28/nested-cc/solver-2/pilot-status.log).

## Required work before stronger claims

1. **Prove the exact-query symmetry lift.** Supply relational-invariance
   certificates for every auxiliary family present, or generate the encoding
   under each swap and check its projection/extension mapping. Do not replace
   this with literal clause-set invariance, which positional counters fail.
2. **Bind strengthened proofs to their semantic premises.** Record the cap
   theorem/host precondition and the exact-query symmetry premise separately
   from ordinary wall-row receipts. Include them in any final certificate
   chain, with DRAT or another independently checkable derivation where the
   required proof standard demands it.
3. **Harden admission and receipts.** Check host clauses (or reject arbitrary
   external parents), bind expected parent hashes when a wall-row claim is
   made, and fix `bound<0` and zero-guard receipt fields. Warn on no-op
   symmetry. Preserve foreign-CNF behaviour only as an explicitly scoped
   external-query operation.
4. **Make status unambiguous.** Separate checked UNSAT from checked SAT and
   untried from failed/capped pending. Persist job counts and distinguish
   elapsed wall, CPU, solver and replay time. Do not count unreachable receipts
   in a summary presented as a coherent tree's workload.
5. **Release reproducible performance inputs.** For each matched comparison,
   publish exact CNF/producer hashes, ordered cube names, per-leaf budgets,
   seeds, jobs, wall/CPU accounting and receipts. Do not compare different
   strengthened parents as if only a solver heuristic changed. A larger
   controlled sample is a prerequisite for a general speedup claim.

## Reproduction and continuation

The committed logs use `.scratch/k58/.venv/bin/python`
(CPython 3.12.14, `python-sat 1.9.dev22`). The exact cap parent and generated
CNFs are retained outside Git at `.ultramath/smx1dotch/m1/.scratch/work/`.
Member-specific test sources are under the same swarm's member directories.
No changed attachment, solver source, frozen ledger or default run policy is
part of this review.

Useful paths if resuming outside this session:

* caps: `.ultramath/smx1dotch/m1/.scratch/{arc2,work}/`;
* twin symmetry: `.ultramath/smx1dotch/m2/.scratch/{arch,toolruns,toy}/`;
* status: `.ultramath/smx1dotch/m3/.scratch/arcfull/` and controls;
* hostile admission: `.ultramath/smx1dotch/m4/.scratch/{arch,lab}/`;
* earlier real receipt tree: `.scratch/nested-cc-pilot/run/`.

The substantive open issue is no longer whether the cap rule is mathematically
sound—it is—but exact composed-query symmetry invariance and proof provenance.
There is no evidence in this package that spending on a large symmetry-driven
search campaign is yet justified.