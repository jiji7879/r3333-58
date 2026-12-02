# m2 — exact near 199.62 proof attempt

## Outcome

**Bounded UNKNOWN, not a certified refutation.** On the exact parent-1500 / $F_{18}$ / level-2 cube `199.62`, the sole actual solver invocation ran Kissat 4.0.4 with proof capture for 3300.031 wall seconds (3212.83 process seconds) and printed exactly `s UNKNOWN`. It did not print SAT or UNSAT. No complete DRAT file or drat-trim verdict for this branch exists. Consequently this report makes **no near-case, $F_{18}$, parent-1500, row-cover, or Ramsey-bound closure claim**.

The requested continuous 10-hour run could not be performed in this member's execution context. A pre-launch native `shell_exec(background:true)` request was rejected before any command ran with `background jobs are for a session's own agent, in the VM`; foreground tool calls have a hard 3600-second ceiling. I did not evade that refusal with `nohup`, `setsid`, `&`, or a second solver job. Instead, one safe 3300-second attempt was made, leaving 300 seconds for ordinary timeout finalization. This was the only near solver invocation by m2.

## Exact target identity

The frozen input is:

- `../../../research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf`
- SHA256 `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`
- 17,847 variables and 169,339 clauses.

Independent zero-based enumeration gives parent 1500 as shape `555`:

- $A=\{1,3,6,7,12\}$;
- $C=\{32,34,35,36,37\}$;
- $D=\{44,45,47,48,49\}$.

Thus the non-root part of $Z_{17}$ is
$\{1,3,6,7,12,32,34,35,36,37,44,45,47,48,49\}$. The four guards and 43 signed colour-1 literals at vertex 17 give 47 parent unit clauses.

The selected attachment record has key `199.62` and cube

- $A=M=\{1,3,6,7,12\}$;
- $C=\{32,35,36,37\}$;
- $D=\{44,45,46,47,48\}$.

It is encoded as exactly **43 signed colour-1 cube units at vertex 18**, 14 positive and 29 negative. This is not the separate earlier 50-literal positive-placement object. Recomputed intersections, including the fixed root 0, are `shared_with_17=14` and `shared_with_16=12`; $|Z_{16}\cup Z_{17}|=20$.

The $F_{18}$ guard is a Sinz sequential at-most-13 counter on the 15 non-root $Z_{17}$ inputs. Together with the fixed colour-1 root edge, this is the at-most-14 meaning of $F_{18}$. It adds 365 clauses and fresh variables 17848–18029 inclusive, without collision with row or parent auxiliaries. Exhaustive projection checks on 152 small input assignments passed. A first transcription error in the final overflow row was caught by these tests and corrected before any solver launch.

Clause accounting is

$$169339_{\rm row}+47_{\rm parent}+365_{\rm counter}+43_{\rm cube}=169794.$$

The final formula `near_1500_x18_199_62.cnf` has 18,029 variables, 169,794 clauses, and SHA256

`648e8507a30a1d9a680409e285b86cc7b19be1e8c95221ca9c52c0b6039aa22e`.

`build_near.py` reparses the emitted artifact and checks every clause against its independently constructed list. The attachment's own exporter, copied unchanged into `reference_export/`, generated a byte-identical file. The independent m1 board audit subsequently reported the same parent, counts, and hash.

## Capture/checking pipeline and controls

`proof_runner.py` provides:

- one Kissat process with `--unsat --factor=false --time=BUDGET --flushproof=true`;
- binary DRAT compressed directly by Kissat to a `.drat.gz` path;
- a 6 GiB address-space cap for the actual run, 30-second live status updates, and a 20 GiB free-disk guard;
- compressed and decompressed sizes/SHA256 values and gzip validation through EOF;
- streamed decompression into a separately compiled drat-trim with `-i -W` for any UNSAT claimant;
- acceptance only on checker exit 0, all bytes fed, `s VERIFIED`, and no warning;
- explicit `BOUNDED_UNKNOWN` handling, with incomplete proofs hashed, marked non-evidence, and deleted;
- direct clause checking of any reported SAT model.

Passing `.gz` directly to drat-trim was rejected as a certification route after a smoke test produced a binary-prefix warning. All meaningful checks stream the raw binary proof on stdin instead.

The checker was built from unmodified `drat-trim.c`, source SHA256 `d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee`; binary SHA256 `76b4b33f8b4f5d1bbe7343c332d1de8fe010cfa6475d07c2c837886c84bdf735`. Kissat's binary SHA256 is `b77de62fb1945d2ffab165b1f05e25c9e8ae7fc43de3a4fb8346fc2c9954097f`.

Three short controls, unrelated to the near solver budget, passed:

1. A four-pigeon/three-hole formula produced a 54-byte raw binary DRAT, fully replayed with `s VERIFIED`, zero RAT lemmas in the core, and no warning (`smoke/php4b.result.json`, `smoke/php4b.drat-trim.log`).
2. That proof against a different satisfiable formula was rejected with checker status 80 and a failed RAT-pivot warning (`smoke/negative-proof-check.log`).
3. A SAT smoke formula produced a complete assignment which was independently checked against every clause (`smoke/sat-run.result.json`).

These are pipeline controls only and say nothing about the near branch.

## Actual run and non-evidence disposition

The actual command is frozen in `launch_near_foreground.sh`; its essential arguments are:

```sh
bin/kissat --unsat --factor=false --time=3300 --flushproof=true \
  near_1500_x18_199_62.cnf near_1500_x18_199_62.partial.drat.gz
```

Started: `2026-12-02T03:24:59.450123+00:00`. Solver exit and partial-proof finalization completed by `2026-12-02T04:20:29.822638+00:00`.

| item | retained value |
|---|---:|
| solver return code | 0 |
| solver result line | `s UNKNOWN` |
| wall time | 3300.031 s |
| process time | 3212.83 s |
| conflicts | 75,740,949 |
| decisions | 275,201,676 |
| restarts | 3,438,547 |
| maximum RSS | 128,401,408 bytes (122 MiB in Kissat's report) |
| disk/RAM guard | not triggered |

The partial binary DRAT was validated as a complete gzip stream through EOF, but it is **not a complete refutation proof**:

- compressed: 4,715,623,280 bytes, SHA256 `6a297d98101171389d043f874e81049ed76172eb71ff41dc5f89c8bc09627d1f`;
- decompressed: 7,592,024,929 bytes, SHA256 `f7b0796cd92a3ad21713ae7835311eb3419f23aa41b250e21414bd8c970c34ee`.

It was then deleted as `PARTIAL_PROOF_NON_EVIDENCE`. `near_1500_x18_199_62.result.json` preserves these values, `proof_is_evidence:false`, and the UNKNOWN verdict. The complete solver log remains in `near_1500_x18_199_62.kissat.log`. There is deliberately no retained partial/final near DRAT or near checker log.

`audit_run.py` independently rechecks the formula hash, receipt, exact result line, statistics, absence of retained proof/checker artifacts, and controls. Its output is `near_audit.json` and `audit_run.log`; result: `PASS_EXACT_BOUNDED_UNKNOWN_RECEIPT`. `sha256sum -c provenance-before-launch.sha256` and `sha256sum -c provenance-actual-run.sha256` both pass.

## Resource delimitation for any future 10-hour capture

Observed compressed proof growth was about 1.429 MB/s. Purely linear extrapolation gives 47.91 GiB compressed and 77.13 GiB raw at 36,000 seconds. At actual launch, only 21.67 GiB stood above the required 20 GiB free-disk floor. These figures are **not bounds on proof size**; they show only that a future full-length capture should provision a larger proof destination in addition to a supported long-running executor. `launch_near.sh` preserves the unexecuted 36,000-second configuration for audit/reproduction under fresh authorization; it was not run, and no further near job should be inferred or launched from this report.

## What remains open

This is delimiting execution evidence for one exact engine/configuration/budget only. UNKNOWN does not imply satisfiability, unsatisfiability, intrinsic hardness, or a mathematical obstruction. The 154 records alone are not complete $F_{18}$ evidence, and the attachment does not include the older reported 29,716 proofs. All other residual cases and that historical proof/provenance chain still have to be certified before $F_{18}$ can be assembled, after which the accepted model-equivalence work for $F_{18}/F_{19}/F_{20}$ and parent-level semantics must be applied explicitly. Case/parent 1500 therefore remains OPEN.

## Reproduce local non-solver audits

From this member directory:

```sh
python3 audit_run.py
sha256sum -c provenance-before-launch.sha256
sha256sum -c provenance-actual-run.sha256
python3 build_near.py \
  --row ../../../research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf \
  --open-json ../../../.scratch/k58-row-update-7/K58-row-update-7/1500_x18.open.json \
  --output near_1500_x18_199_62.cnf \
  --manifest near_manifest.json
cmp near_1500_x18_199_62.cnf reference_export/out/1500_x18_case199.62.cnf
```

Do not rerun either near launcher as part of these audits: the actual attempt reported here is the direction's sole solver run.
