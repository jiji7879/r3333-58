# K58 nested solver: package and validation

## Deliverable

[`.scratch/k58-nested-delivery-v7/k58-nested-solver.zip`](.scratch/k58-nested-delivery-v7/k58-nested-solver.zip)

- **52,106,032 bytes** (about 49.7 MiB).
- SHA-256: `df1d6c18e9860c0071f9aea9f8037198239e601451ccdcc1377b4776fa3cb03f`.

This **v7 build supersedes v6**. Comparison against the user's attached solver exposed
two controller defects in v6: a worker-completion scheduling check could stop
before submitting newly queued children, and the initial `run` path omitted
`report.json`. Both are fixed here, with a frozen-row regression that checks
first-run descendant progress and report publication. These were scheduler and
metadata bugs, not proof-artifact substitutions. No case or Ramsey claim in the
earlier report was a completed closure.
- Original massive archive pin: `cc78f1d9f6f7901615b264c9ceaa3319bd152cd4caccc381a74ed742538bdb6a`.
- 651 inherited files copied byte for byte. The original `k58.sh`, its ledger,
  and its ordinary `run`/`wallcc` paths are not changed.

This is a new **`./k58-nested`** entry point. It is separate from the K52
four-child `k52cc` driver: it uses binary nested decisions for frozen K58 rows,
without importing K52 group literals or the K52 palette policy. It does not
claim to recover, migrate, or certify the abandoned K52 checkpoint.

## Build and run

Supported target: glibc-compatible Linux x86-64, CPython 3.10–3.13 with
`venv`/pip, GNU `timeout`, `bash`, and POSIX shell. The private interpreter
creates `.venv` inside the package. Offline setup uses the supplied wheels
with `PIP_NO_INDEX=1`. Actual relocated testing used CPython 3.12.14 here;
other interpreter versions and host systems have not been demonstrated.

```sh
unzip k58-nested-solver.zip
cd k58-solver
./k58-nested doctor
./k58-nested smoke --out runs/nested-smoke
```

If another supported interpreter is needed:

```sh
K58_NESTED_PYTHON=python3.12 ./k58-nested doctor
```

A bounded frozen-row invocation **without an initial cube**:

```sh
./k58-nested run \
  --row 06861a3df60c08e409dd61965819af321f109e9b82bfd3bc5d05b2645362ec06 \
  --tier first --out runs/nested-pilot \
  --depth 4 --frontier 64 --max-nodes 96 --workers 2 \
  --seconds 60 --conflicts 1000000 --total-seconds 86400 \
  --check-seconds 120 --storage-gb 16 --outer-seconds 90000
```

The historical specialised pilot can be reproduced with an explicit
`--cube=-1413,1014`; use a different output directory. These are chosen
assumptions, not unit consequences of the query. Its exact original parent hash
was `90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae`;
its cube-amended frozen query hash was
`8791f627a2e567785018d46b1a6fa15ced009fc0490b3bab4f218108182460a8`.

## Technical changes

1. `HashedNestedRun.node_dir()` hashes the immutable plan ID, full logical node
   name and ordered cube. The on-disk component is `r` plus 64 hex characters
   (65 bytes), irrespective of tree depth. Logical paths and cubes remain
   untruncated in receipts. Mismatched read-back metadata fails closed.
2. Bounded breadth scheduling replaces unrestricted depth-first descent:
   `--depth`, `--frontier`, `--max-nodes`, `--workers`, and a true GNU
   `--outer-seconds` deadline are explicit controls. The initial depth default
   is 4, not an unbounded deep descent.
3. Parallel worker reservations cover planned per-leaf attempts. `total-seconds`
   remains recorded attempt/check/split accounting, not an exact whole-process
   wall or CPU deadline. Some replay/allocation work is additional.
4. `storage-gb` checks a stored-size threshold before starting further work. It
   does not guarantee a hard allocation ceiling for in-flight proofs or
   transient checker allocations. Snapshotting tolerates native temporary-file
   cleanup. Monitor actual free space as well.
5. Construction and writer locks protect outputs. Each leaf is a fresh native
   CaDiCaL query, with a checked SAT model or DRAT replay against the parent
   plus its complete ordered cube. Each binary split's coverage is checked.
6. The existing `NestedRun` local-artifact and parent-DRAT composition rules are
   reused. No incomplete, SAT below a bounded tree, failed-check, or OPEN tree is
   exported as a root refutation. Metadata for receipts and resource caps is
   preserved after the core result independently of verification replacement.

More detail and exact flag examples are in `tools/k58-nested/K58_NESTED.md`,
also packaged as `K58_NESTED.md`.

## Fresh-location checks

Archive: `.scratch/k58-nested-delivery-v7/k58-nested-solver.zip`.
Resolved test location: `.scratch/k58-nested-release-check-v5/k58-solver`.
Logs and `validation.json` are in `.scratch/k58-nested-release-check-v5/`.

From the exact downloaded bytes, all of these passed:

- SHA-256 and `NESTED_SHA256SUMS`; the root launcher was present and executable
  both in ZIP metadata and after extraction. Original files matched the supplied
  massive ZIP contents byte for byte. The new runtime has no K52 entry files.
- Fresh HOME and interpreter creation, with no package-index downloads.
- The unchanged massive bundle's bundled example: **5/5 replayed**. That is an
  example-suite result, not a statement that all K58 rows are closed.
- Nested smoke: seven SPLIT receipts, eight actual checked UNSAT leaves,
  composed parent DRAT replay, and rejection of a truncated parent proof.
  Split choices were prescribed only for this toy; it is not a K58 benchmark.
- New control suite: long logical path names, frontier caps, cached-SPLIT
  reconstruction on resume, immutable native policies, one-writer exclusion,
  and a measured one-second outer timeout. The test confirms that a logical
  name longer than 1,000 characters does not become a filename.
- Affected legacy suites: `test_nested_external.py`, `test_nested_cc.py`,
  `test_native_leaf.py`, `leafcert_selftest.py` (22/22), and `selftest.py`.

### Actual K58 pilot at the relocated location

The frozen row above was used with the explicit `[-1413,1014]` cube, tier
`first`, depth 2, frontier 14, at most 7 receipts, 2 workers, 2-second leaves,
1,000 conflicts, and a real outer deadline. Repeatable pending cubes were:

```text
r11 [294,730]
r10 [294,-730]
r01 [-294,730]
r00 [-294,-730]
```

After resume it had **3 SPLIT + 4 OPEN = 7 receipts**, **2.554 recorded
attempt/split seconds**, and approximately 14 MiB of saved files. Its status and
subsequent verification were both **OPEN**. No `parent.drat` was emitted. This
confirms frozen-row source reconstruction, hashing, parallel execution, cap
semantics, and resume/replay plumbing. The small conflict cap, not the two-second
timer, accounted for the very short attempts. It is not a speed comparison,
whole-row proof, storage win, or claim of general recursive advantage.

## Status and trust limits

No complete K58 wall row was closed by this work. No Ramsey bound moved.
`OPEN` is never a refutation, and locally checked leaves are not a percentage
of an entire case. All full-root claims require every leaf, coverage certificate
and composed parent proof to replay against the exact query. Native `drat-trim`
remains a native proof checker, not a formally verified Lean checker.

The next meaningful performance test is a matched, shallow K58-row comparison
against the existing flat massive solver with the same input policy and
comparable budgets. No large deep campaign or general speedup is warranted by
this implementation and interface validation alone.
