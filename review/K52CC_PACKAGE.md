# K52 recursive cube-and-conquer solver package

## Deliverable

`.scratch/k52cc-delivery-v2/k52cc-solver.zip`

- Size: **25,780,012 bytes** (about 24.6 MiB).
- SHA-256: `87e659491df9f1937d9d46ccd1b461f12c1ff194da3376b5bc4d71c6fc75d3bc`
- 73 content files; generated test environments and produced run evidence are excluded from the ZIP.
- Reproducible builder: `python3 tools/k52cc_packaging/build.py --output NEW_DIRECTORY`.

The ZIP includes two executable launch files, the native CaDiCaL/Kissat/drat-trim
binaries, all solver code needed by the existing controls, CPython 3.10–3.13
offline wheels, `cases/52_star_0.cnf.gz`, and the original six-case supplied ZIP.
It includes the frozen/index/cache fixtures required by the legacy controls.
It does not add a generated `.venv`, `.scratch` run, newly created raw proof, or
pre-existing `selftest-work` directory. The original supplied ZIP is bundled
unchanged. This solver ZIP remains out of Git.

**Supported platform:** glibc-compatible Linux x86-64, POSIX shell, GNU
`timeout`, and CPython 3.10–3.13 with `venv`/pip. Fresh setup was exercised with
CPython 3.12.14 here. Other versions, operating systems, and machines were not
tested; the package is not offered as a Windows/macOS static executable.

## Run

```sh
unzip k52cc-solver.zip
cd k52cc-solver
./k52cc setup
./k52cc doctor
./k52cc smoke --out runs/smoke

./k52cc run --cnf cases/52_star_0.cnf.gz \
  --out runs/star0 --policy palette --root-group 181 --next-group 173 \
  --seconds 60 --total-seconds 240 --check-seconds 120 \
  --max-nodes 32 --outer-seconds 600
```

Then, in the same output directory:

```sh
./k52cc resume --out runs/star0 --total-seconds 600 --max-nodes 96 --outer-seconds 900
./k52cc verify --out runs/star0
```

Choose a different output directory for each new strategy. Only cumulative time
and node increases may change on resume; immutable solver/group/proof policies
cannot be silently rebound. `outer-seconds` uses an actual GNU timeout, with
nonzero exit status rather than a manufactured result.

`setup` creates a private `.venv` inside the bundle and installs pinned wheels
with `PIP_NO_INDEX=1`; it does not touch system packages. Select another host
interpreter through `K52CC_PYTHON=/path/to/python3 ./k52cc setup` if `python3`
is not a supported CPython version. No connectivity is needed for setup.

## Fresh-location validation

Built ZIP: `.scratch/k52cc-delivery-v2/k52cc-solver.zip`.
Unpacked and tested at `.scratch/k52cc-release-check-v2/k52cc-solver`, with a
fresh HOME and private interpreter environment. Closed-loop test logs and
`validation.json` are under `.scratch/k52cc-release-check-v2/`.

All of these exited successfully:

1. Archive SHA-256 and `MANIFEST.SHA256`; content count; absence of symlinks;
   executable bits in both ZIP metadata and extracted filesystem.
2. Offline `./k52cc setup` and `./k52cc doctor`. Hashes match CaDiCaL
   `a4a6dc…e48b`, Kissat `b77de6…097f`, and drat-trim `48891f…3bce`.
3. `./k52cc smoke`: four real leaf UNSAT proofs, complete palette parent DRAT
   replay, checked SAT model, and rejected truncated parent proof.
4. `test_k52cc.py`: archive/hash/path/hostile-input guards, one-winner concurrent
   construction, writer exclusion, immutable-resume refusal, parent replay,
   model check, and actual one-second outer timeout.
5. `test_nested_external.py`, `test_nested_cc.py`, `test_native_leaf.py`,
   `leafcert_selftest.py` (22/22), and `selftest.py`.
6. Direct K52 palette run and subsequent verification, plus an independent run
   selected from the original six-case archive.

The direct final-candidate K52 control used
`--seconds 5 --total-seconds 20 --check-seconds 30 --max-nodes 9`.
It had six locally DRAT-checked UNSAT leaves and three split receipts,
9.115 s of recorded attempt/split work, and this exact pending frontier:

```text
r213 [183,174,48]
r22  [183,175]
r23  [183,176]
r3   [184]
```

Its final status and subsequent disk verification were **OPEN**, with query
SHA-256 `1a660925135154c8557a0aa7526d5138b2aaf8d3e9939293d5e6e9d0c13601fe`
and no parent proof. The original-archive pilot (3 s leaves, 8 s cumulative,
5-node cap) had two locally checked leaves, three splits, and eight pending
branches; it was also **OPEN** with no parent proof. These timings are this
machine's controls, not a speed prediction for another machine.

## Scope of a result

Palette choices are detected from a positive four-literal clause plus all six
pairwise at-most-one clauses in the current formula, not from a K58 degree or
root assumption. Exact-one permits exhaustive four-child colour cubes;
nested paths retain every ordered ancestor literal. If no free new colour
choice is applicable, ordinary binary lookahead is an explicit alternative.

All terminal UNSAT leaves require real DRAT replay against the frozen parent
plus their ordered cube. SAT models are checked against all clauses. A complete
UNSAT root additionally needs every reachable child, every split cover replay,
and the composed parent DRAT replay against that exact case query. Writer and
construction locks protect the evidence directory from concurrent writers.

**No whole K52 template case has been closed, and no Ramsey bound has moved.**
OPEN means a budget/cap stopped a run; it is not UNSAT. A checked local leaf is
not a measure of case completion. Native `drat-trim` verification is not a
formally verified Lean checker. Large budgets can require substantial proof
storage, and neither `total-seconds` nor `max-nodes` bounds every transient
write or process; use `outer-seconds` and separately monitor free disk.

## Completed external review

All four Ultramath `smx0vew60` reports were read and judged after independent
checks and accepted as bounded audits, not case solutions:

- Exact-one versus signed binary chain: 360 exhaustive model-space semantic
  checks; a verified AMO-only false-closure witness; and replay of a separately
  stored four-leaf/three-split parent proof. Its `controls.py` B assertion was
  also rerun clean and exits 1 because real solver calls terminate children
  early, so that helper's claimed full-chain assertion is not relied upon.
- Archive/input and locking audit: the old race reproduction now gives exactly
  one creator, and new direct current-code controls confirm the repair.
- Adversarial NestedRun audit: independently rerun, 12/12 passing controls.
- Case inventory: independently rerun, 69/69 passing assertions. Literal groups
  173–176 and 181–184 are exact-one with all four hues live in all six inputs;
  this establishes admissibility, not optimality. Two `_2` inputs have 1297
  groups, not 1296.
