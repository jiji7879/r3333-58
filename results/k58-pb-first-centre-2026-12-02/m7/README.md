> Chronological readiness report kept for provenance. `PROOF.md` is the completed-result report, including the later OPEN pilot.

# m7 — conditional proof-capture calibration

## Current status

**No K58 solver job has been launched and no production pilot is authorized yet.** The only solver calls made here are the synthetic self-tests below. The 144 attached cases, the 352 live perfect-balance rows, and the actual bound on `R(3,3,3,3)` remain unchanged by this work.

Files:

- `proof_pilot.py`: guarded native-CaDiCaL raw-DRAT runner.
- `selftest_proof_pilot.py`: seven fast synthetic controls.
- `selftest-summary.json`: hashes and results of the actual completed self-test.
- `controls/`: preliminary manual controls (also tiny synthetic formulas).
- `selftest-artifacts-v2/`: exact receipts and logs from the latest repeatable self-test.

## Why the supplied runs are not proof-producing

All three supplied files were read directly. `pb58c.py` and `pb58w_run.py` instantiate `Cadical153` without `with_proof=True`; they call `solve_limited()` and emit statuses only. `pb58c.py` appends JSON with a cumulative conflict *cap*, not exact solver statistics. Its timer starts after formula construction and solver bootstrapping, and a 50,000-conflict slice can cross its nominal wall budget. Neither runner writes the intended CNF or a target SHA256. Consequently their SAT/UNSAT/UNDECIDED text is not a replayable certificate here, and m7 will not rerun those samples.

## Toolchain audit

The repository already contains and other packages use:

- CaDiCaL **2.1.2**, `tools/color-resolved-wallcc/bin/cadical-2.1.2`, SHA256 `a4a6dc61458f4fbb86cd4084e0249b0e93aae239816d58c3fb707a0a0bc7e48b`.
- drat-trim, `tools/color-resolved-wallcc/bin/drat-trim`, SHA256 `48891f3f9dfccbbebfc6a21fa9e6daa6b674900a3f65b16a0b0f7f21d8a03bce`.
- Python 3.12.14 and python-sat `1.9.dev22` (not needed by this native CLI adapter).
- Existing strict-replay precedent in `tools/mcf/proof.py`: `-i -U -W`, exit 0, exactly `s VERIFIED`, complete proof-byte read, no warning/error, and `0 RAT lemmas in core`.
- A separate native-LRAT path in `tools/lrat_pipeline/`; its lrat-trim success exit is 20. This task uses the ordinary raw-DRAT/RUP-only route rather than mixing those protocols.

Observed machine at audit time: 4 CPUs, about 15 GiB RAM, no swap, and about 39 GiB filesystem space available. Other swarm activity can change these figures; the runner checks live resources rather than treating this snapshot as a guarantee.

## Production admission gate

A production invocation must name a new exact DIMACS CNF, its pre-recorded SHA256, a **fresh output directory inside m7**, and an approval JSON with:

```json
{
  "schema": "k58-pb58-pilot-approval/v1",
  "candidate_sha256": "<exact CNF SHA256>",
  "candidate_description": "<new semantic alternative; not an old attached sample>",
  "semantic_reconstruction_checked": true,
  "independent_controls_checked": true,
  "board_agreement_recorded": true,
  "new_artifact_not_old_sample": true
}
```

The adapter also enforces a local non-blocking lock, a solver wall limit of at most 600 s, CaDiCaL seed 0, binary DRAT rather than LRAT, and internal proof checking. Defaults are a 10 GiB process address-space cap, 2 GiB minimum shared `MemAvailable`, 2 GiB minimum free disk, and a 4 GiB raw-proof cap. A monitor samples process RSS, shared memory, disk space, proof bytes, and elapsed wall time. It can terminate the solver's process group; all caps can be tightened on the command line. Resource settings and samples are receipt data, not claims about other sessions.

The exact target is hashed before solving and again afterwards. SAT, OPEN, ERROR, timeout, and resource-abort paths remove any partial proof and set `verified_unsat: false`. A solver's UNSAT marker alone is insufficient. The retained raw DRAT must pass the full strict predicate above against the same CNF; the checker also has a wall timeout and the same address-space cap, and a rejected proof is deleted. `receipt.json` distinguishes candidate hashes, tool hashes, wall/CPU time, solver status, proof identity, replay status, and final disposition.

## Reproduce the controls

From this directory:

```bash
python3 selftest_proof_pilot.py --out selftest-artifacts-fresh
```

Use a new directory for each run. The latest completed run in `selftest-summary.json` passed **7/7 checks in 0.386 s**, with no K58 generation or solve:

1. nontrivial two-variable XOR UNSAT: full 8-byte raw DRAT, strict `s VERIFIED`, full-byte read, zero RAT;
2. SAT is not refutation evidence and its proof file is removed;
3. a one-conflict random 150-variable control is OPEN and its partial proof is removed;
4. a 1-byte proof cap cannot yield a refutation;
5. a wrong target SHA is rejected before output or solving;
6. a mid-command truncated DRAT is rejected by the strict predicate;
7. production without the approval receipt is rejected.

The manual truncation experiment additionally found that prefixes ending at valid command boundaries can themselves be complete shorter proofs. Thus “every proper prefix must fail” is an invalid test; the self-test deliberately cuts inside the final command. This is a test-design fact, not weakened replay acceptance.

## Production command (only after board agreement)

```bash
python3 proof_pilot.py \
  --cnf <exact-new-candidate.cnf> \
  --expect-sha256 <recorded-target-sha256> \
  --approval <exact-candidate-approval.json> \
  --out <fresh-m7-output-directory> \
  --seconds 600 --check-seconds 600
```

A resulting UNSAT is scoped to that one exact case. It is not closure of a root kind, the 144-case split, the `(15,14,14,14)` wall, or `R(3,3,3,3)`. An OPEN result is not a hardness theorem. No baseline speedup can be inferred by comparing native CaDiCaL 2.1.2 times directly with the attached CaDiCaL 1.5.3/python-sat status runs; any performance claim must identify the semantic improvement and use a valid like-for-like comparison.
