# Validated all-centre K14 clauses for the first full T0 placement

## Result and scope

**The placement remains open.** This package proves the semantics of a new full
four-colour strengthening, generates and independently validates it, and records
one bounded solver attempt. It is not a cube, parent or family exclusion and does
not change any ledger count.

Two complementary Lean modules are now registered in the repository:

* `K58.T0K14.nonred_link_card` derives the 14-point non-red link from the encoder
  degree bounds;
* `K58.T0K14.commonNbr_le_four` is the common-neighbour form of the proved K14
  theorem;
* `K58.T0K14.common_support_le_four` is the guarded condition behind the CNF;
* `K58.S42K14.chart_excluded` and `chart_not_both` derive the A-red-link and the
  fourteen-point link from an explicit `T0Chart`, reducing the separate S42
  application to the two centre-spoke assumptions. Those two edges remain open.

All use only the standard axioms. The targeted Lean replay log is
`../../research/k58-cube131-placements/checks/t0-k14-final.log`. The complete
`lean/build.sh` exited 0, and the final explicit `K58.Check` recompilation passed
with the transport declarations in
`../../research/k58-cube131-placements/checks/final-check-direct.log`.

## Exact formula

The supplied base is `first-full.cnf`, 158,445 variables / 468,335 clauses:

```
0c89c4e6d65a95b4b872cf7c698539a04d05a2d88fdb3a2530a1bd27cb95d538
```

`joined.py` applies the common-support K14 cap only at selected core vertices.
The theorem applies at every outside-core centre as well. The generator therefore
adds these caps at 22 outside-core vertices, for all three pairs of centres and
all three non-red contact colours, at common supports of sizes 12, 12 and 9.
This is **198 gates / 59,180 new base-variable clauses**; no auxiliaries.

The result is 158,445 variables / **527,515 clauses**:

* raw SHA-256 `a8b6dfc54c745d713815f34780472c21ba4b1b4ec5b480b782bdab49c26e11b6`;
* deterministic gzip SHA-256 `63789c30a442f80d96fa9198e16ec8581b703ff26097dc4bac68353f8c537399`;
* added-payload SHA-256 `6a6e94a8e2b517b37dcb1acb3c3c709eca7205557c95e3781b149221b3043751`.

`verify.py` independently parses every added literal, reconstructs each gate and
its expected number of clauses, checks `new_already_in_base = 0`, and requires the
base clause bytes to remain an exact prefix after the count-only header change.
`verification.json` is PASS.

The generated CNF is retained at
`.scratch/k58-131-2026-12-03/first-full-k14-all-centres.cnf.gz` (and uncompressed
beside it), not duplicated into the repository.

## Solver outcome: no proof

CaDiCaL 2.1.2 ran on the exact 527,515-clause formula for 1,200 wall seconds:
**7,769,006 conflicts, exit 0, no `s SATISFIABLE` or `s UNSATISFIABLE`, UNKNOWN**.
Peak memory was 226.48 MB. The incomplete trace is retained only under `.scratch/`:

```
8a06b3133b37cac468956e73c39092d32d31110579362964b7fcd2b8b194b898
```

It is not a finished proof and is not a project artifact. See `solver.json` and
`cadical.log`. The 20-minute negative result neither closes nor weakens the
placement.

## Reproduce

From repository root, with the supplied December 3 bundle still under `.scratch/`:

```sh
D=results/k58-t0-k14-clause-semantics-2026-12-03
python3 "$D/extend_k14.py" \
  --input .scratch/k58-131-2026-12-03/bundle/first-full.cnf \
  --jobs .scratch/k58-131-2026-12-03/bundle-v2/sweep/full_jobs.json \
  --out .scratch/k58-131-2026-12-03/first-full-k14-all-centres.cnf.gz \
  --report "$D/generation.json"
python3 "$D/verify.py" \
  --base .scratch/k58-131-2026-12-03/bundle/first-full.cnf \
  --extended .scratch/k58-131-2026-12-03/first-full-k14-all-centres.cnf.gz \
  --jobs .scratch/k58-131-2026-12-03/bundle-v2/sweep/full_jobs.json \
  --generation "$D/generation.json" --report "$D/verification.json"
```

Targeted axiom replay (after the K58 K14 dependencies have been built):

```sh
export LEAN_PATH="$PWD/lean:$LEAN_PATH"
lean -j1 -o lean/K58/T0K14.olean lean/K58/T0K14.lean
lean -j1 -o lean/K58/T0Transport.olean lean/K58/T0Transport.lean
```

The theorem certifies the added clauses relative to exactly the same triangle-free
balanced-T0 premises as the base. The rest of the T0 classification and the
separate 39/41 upstream exclusions remain external dependencies; no assumption
has been silently removed from them.
