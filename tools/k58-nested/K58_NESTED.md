# `k58-nested`: bounded recursive cube-and-conquer

This is a **new opt-in entry point** added to a copy of the K58 massive solver.
It does not alter `k58.sh`, the existing cover runner, its ledger, or the flat
`wallcc` implementation. Its recursive nodes are **binary**, not K52 four-way
colour groups. No K52 literals or strategy are imported.

Requirements: glibc-compatible Linux x86-64, CPython 3.10–3.13 with `venv`/pip,
POSIX `sh`, `bash`, and GNU `timeout`. Tested with CPython 3.12.14 on this Linux
VM; other hosts and interpreter versions have not been demonstrated.

## Start

```sh
./k58-nested doctor
./k58-nested smoke --out runs/nested-smoke
```

The launcher uses the original bundle's offline setup with `PIP_NO_INDEX=1`.
It creates only a private `.venv` in this package; it does not change system
Python packages. If the default `python3` is unsupported, select one explicitly:

```sh
K58_NESTED_PYTHON=python3.12 ./k58-nested doctor
```

## Bounded frozen-row pilot

Choose a **frozen K58 row**, not a K52 case. The following explicit example does
not impose an initial cube. An empty `--cube` is the default.

```sh
./k58-nested run \
  --row 06861a3df60c08e409dd61965819af321f109e9b82bfd3bc5d05b2645362ec06 \
  --tier first --out runs/nested-pilot \
  --depth 2 --frontier 14 --max-nodes 7 --workers 2 \
  --seconds 60 --conflicts 1000000 --total-seconds 240 --check-seconds 120 \
  --storage-gb 4 --outer-seconds 400
```

To reproduce the specialised, explicitly assumed historical experiment, add
`--cube=-1413,1014` and use a new output directory. Those are **assumptions**, not
parent units or derived pins. Closing that specialised query does not close the
parent row or establish a Ramsey bound. The source regenerated in validation had
row hash `90d06e…56ae` and cube-amended query hash `8791f627…460a8`.

`--row` accepts a full ID or a unique prefix in the frozen ledger. `--tier retry`
selects the frozen retry recipe if explicitly requested. It is not an implicit
K58 degree-balance policy.

## Meaning of the caps

- `--seconds N`: native CaDiCaL wall cap for each fresh leaf attempt (cooperative
  `-t`, plus a subprocess deadline). Solver overhead and final proof replay can
  use additional time. Conflict caps can make it return earlier.
- `--conflicts N`: independent per-leaf conflict cap. A cap is not UNSAT.
- `--total-seconds N`: cumulative recorded attempts/checks/splits. It is not an
  exact CPU or wall deadline; parallel reservations prevent using it as one.
- `--depth N`: maximum number of nested binary decisions below the queried root.
  It does not count the separate explicit initial cube.
- `--frontier N`: bound on queued, in-flight and deferred nodes. Breadth expansion
  stops rather than silently growing past it.
- `--max-nodes N`: number of receipts, including the query root. Some nodes may
  be withheld under this cap; they are not treated as closed.
- `--workers N`: concurrent native attempts. One output-directory writer only.
- `--storage-gb N`: checked stored-size threshold for starting new work. It is
  **not a hard process allocation limit**: an in-flight proof, verifier, or
  temporary files can transiently exceed it. Use the filesystem free-space and
  external process limits as well.
- `--outer-seconds N`: an actual GNU `timeout --kill-after=5s` on the complete
  driver, including verification. A timeout returns nonzero and does not emit
  a fabricated parent result.

The K58 backend constructs a fresh CNF for each leaf: the exact frozen parent
plus every ordered cube literal. `query.cnf`, proof hashes and receipt metadata
bind the actual local query; SAT models and DRATs are checked before being used.

## Resume and inspect

```sh
./k58-nested resume --out runs/nested-pilot --total-seconds 600 --depth 4 \
  --frontier 64 --max-nodes 96 --workers 2 --outer-seconds 900
./k58-nested status --out runs/nested-pilot
./k58-nested verify --out runs/nested-pilot --outer-seconds 3600
```

Every `run`, `resume` or `verify` publishes `report.json` after releasing its
leaf workers. An initial capped run must also schedule the children produced by
its OPEN root split before it can stop through resource caps, rather than stop
at a transient idle point between a completed worker and its queued children.

Changing per-leaf seconds,
cumulative budgets are retained by the existing `budget.json` mechanism; repeat
explicit structure-limit increases when invoking a later resume. `status` and
`verify` also take the writer lock, so an active search must be waited out or
stopped intentionally. OPEN results are never refutations.

## Why hashed node directories?

Old nested prototypes stored the full binary branch name within `nodes/`. A deep
250-character branch then hits Linux `NAME_MAX`. A `k58-nested` directory uses a
SHA-256 key of the immutable plan ID, full logical branch name, **and ordered
cube**, always 65 safe characters including the `r` prefix. The logical values
are stored untruncated in receipts. Any disagreement in the read-back full
metadata fails closed; a key is not substituted for verifying those bytes.

`nodes/` contains all receipt directories with the hashed `r...` component. The
base verifier's `r*` inventory therefore still enumerates actual receipts, while
all proof/query/context associations are checked against the logical node/cube.

## Bounds of a proof

An UNSAT leaf requires binary DRAT replay against the frozen parent plus its
ordered cube. SPLIT coverage replays independently. Every split has two children
using complementary literals. A full root result requires every reachable branch
closed, every cover replay, and an exported parent DRAT checked against the exact
original query. `--method isolated` is the default; `--method compact` requires
RUP-only replay with `-U`. Parent composition runs only after all queued leaf
workers have finished.

A local leaf, a closed subtree, or a node's depth is not a percentage of the
case. The small toy control prescribes its binary split choices and forces some
driver attempts OPEN to exercise recursion; native leaves and every proof/cover
replay are real. It is not a K58 speed benchmark. Native `drat-trim` checking is
not a formally verified Lean checker.

## Validation commands

```sh
./k58-nested doctor
./k58-nested smoke --out runs/nested-smoke
.venv/bin/python tools/k58-nested/test_nested_k58.py
```

Tests include a complete 7-split/8-leaf binary toy proof, parent corruption
rejection, long logical-path addressing, frontier/cached-split resume,
immutable policy and actual outer timeout. A frozen-row first-run regression
checks that newly queued children are actually scheduled and that the initial
`report.json` exists with the exact query hash. Legacy nested/native/leaf suites
are retained for the included generic runner. No completed K58 wall row is
certified by this packaging work, and no Ramsey bound has moved.
