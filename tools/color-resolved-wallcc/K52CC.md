# K52 recursive cube-and-conquer solver

This is a runnable solver for the supplied K52 case CNFs and ordinary DIMACS.
It supports exact four-way splits over colour groups and ordinary binary
fallback. Every open leaf/cube has its full ordered path added as explicit unit
clauses. It does not pretend an OPEN timeout is UNSAT.

## Quick start (Linux x86-64)

Requirements: a glibc-compatible Linux x86-64 system, POSIX `sh`, GNU `timeout`,
and CPython 3.10–3.13 including `venv`. The native solvers are included; other
architectures/operating systems are not covered by this package.

Unpack the archive, then:

```sh
./k52cc setup
./k52cc doctor
./k52cc smoke --out runs/smoke
```

`setup` creates **only a private `.venv` inside this package**. It installs
`python-sat==1.9.dev22` and `six==1.17.0` from included wheels with
`PIP_NO_INDEX=1`: no network or system installation is needed. To select another
supported interpreter, use `K52CC_PYTHON=/path/to/python3 ./k52cc setup` or
`./k52cc setup /path/to/python3`. If setup fails, choose a supported interpreter
and fresh bundle; no global Python packages are modified.

## Run the supplied case without finding the original ZIP

The package includes `cases/52_star_0.cnf.gz`. This **one capped pilot does not
predetermine closure of the template or of R_4(3)**; OPEN is a budget state, not a
refutation. Increase budgets or resume only after measuring their storage and
verification costs.

```sh
./k52cc run --cnf cases/52_star_0.cnf.gz \
  --out runs/star0 --policy palette --root-group 181 --next-group 173 \
  --seconds 60 --total-seconds 240 --check-seconds 120 \
  --conflicts 100000 --max-nodes 32 --outer-seconds 600
```

To use your own full archive:

```sh
./k52cc run --archive "/path/to/R3333_K52_six_unrestricted_cases_and_circulant_exclusions.zip" \
  --case 52_star_0 --out runs/star0 --policy palette \
  --root-group 181 --next-group 173 --seconds 60 --total-seconds 240 \
  --check-seconds 120 --max-nodes 32 --outer-seconds 600
```

For ordinary occurrence/unit-propagation binary splits, use `--policy lookahead`.
For isolated/default DRAT composition use `--method isolated`; compact mode
requires RUP-only replay via `--method compact`.

`--root-group`/`--next-group` are **literal IDs that must begin an exact-one group
verified from the current CNF**, not a K52 edge number and not a free assumption.
181–184 and 173–176 are suitable examples for `52_star_0`; do not assume those
parameters are best or even meaningful for an unrelated CNF.
They select groups to explore, not assumptions discharged without their sibling
branches. The optional `--cube` is a separate explicit assumption and is empty
by default. Neither K58 pins nor automorphisms of a whole colouring are imposed.
Each detected group has its at-least-one clause and all six pairwise negations.
If palette mode finds no such group in the current CNF, it fails explicitly.

A node split generates four child cubes `C_A + [l_i]`, where $l_i$ runs through
the selected exact-one group. A negative prefix from a previous colour
assignment is retained, not discarded: it is not a separate free assumption.
If no useful new colour group applies, a standard binary split uses a free
literal, which is also an exact cover. One writer is allowed per output
directory; `--out` must never be reused for two writers simultaneously. Locks
and construction are serialized, and atomic JSON checkpoints record cube order,
query hashes, process statuses, solver/checker identities and proof hashes.
All six supplied archive entries are checked for safe paths and the requested
member's SHA-256 is verified. Archive entries that are links, unsafe paths,
oversized, or high-ratio are refused. Maximum member size is 256 MiB.

## Resume, verify, budgets

```sh
./k52cc resume --out runs/star0 --total-seconds 600 --max-nodes 96 --outer-seconds 900
./k52cc verify --out runs/star0
```

Changing the case policy, group priorities, or composition method requires a
new run directory. Total-seconds and max-node increases survive restarts;
decreasing the node cap is refused. `--total-seconds` and `--max-nodes` bound
attempts and stored receipts, **not** every byte, replay, allocation, or
outer-process wall time. Use `--outer-seconds` for an actual OS-level time cap.
The outer kill is `timeout -k 5s`; it returns a nonzero status and does not
fabricate an UNSAT/OPEN summary. Completed node receipts remain available for
later verification/resume and a failed in-flight attempt remains unfinished.

For full cases, every child branch must refute (or a checked SAT model must
exist), exact coverage must replay, and the composed parent DRAT must replay
against the exact query hash. Direct witnesses are checked model-by-model against
all original clauses. `result.json`/`report.json` include the chosen case origin,
query and plan hashes, budget/accounting status and remaining pending branches.
No full parent proof is inferred from individual leaf certificates.

SAT leaves are checked against all input clauses; UNSAT leaves are
DRAT-verified. A literal zero-length DRAT is allowed only when the real checker
accepts an UP-inconsistent query. Nonempty proof-byte consumption remains
strict. Full subtree completion is checked again before composition. Native
CaDiCaL/Kissat subprocesses also have external deadlines in addition to their
cooperative time flags.

## Source layout and validation

Native binaries and exact hashes are checked by `k52cc doctor`.

```sh
./k52cc doctor
./k52cc smoke --out runs/smoke
.venv/bin/python tools/color-resolved-wallcc/test_k52cc.py
```

The smoke test forces only an initial driver OPEN so four actual child calls and
the parent composition are exercised. It does not claim a benchmark result.
Synthetic and random complete-parent controls use both isolated and compact
replay. The ordinary legacy `test_nested_cc.py`, `test_nested_external.py`,
`test_native_leaf.py`, `leafcert_selftest.py` and `selftest.py` paths are retained.

The package also includes the original K52 archive under
`attachments/there-s-this-paper-pajj/`. To verify downloaded bytes:

```sh
sha256sum k52cc-solver.zip
# Check MANIFEST.SHA256 for package content and k52cc-solver.zip.sha256 for the archive.
```

The packaged archive is not a certificate of a complete K52 case. It is a
solver program and its test fixtures; ordinary user output directories hold the
proofs generated by that invocation. No previously generated K58 proof archive
is bundled into this solver package.
