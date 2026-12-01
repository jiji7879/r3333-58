# Checks

Run from the repository root:

```sh
python3 research/k58-counterexample-theorems/checks/finite_template_check.py
```

Expected result: `R3 finite H lemma: 24/24 cases PASS`, catalogue totals `112/96/83/71`, and a written `finite_template_check.json` with `status: PASS`.

The checker regenerates all templates from the frozen encoder. It verifies the 11-set independent pool and the unique distinguished H in all 24 kind/arm/colour cases, the order-16/order-15 catalogue restrictions, U-subset-T, the explicit order-15 Lean list, and the 9+9 T15 non-path exclusions.

The kernel-checked transport source is one directory above:

```sh
export LEAN_PATH="$PWD/research/k58-counterexample-theorems:$PWD/lean:$LEAN_PATH"
lean research/k58-counterexample-theorems/AxiomCheck15.lean
```

Building `SupportTransport15.lean` takes roughly 100 seconds on this VM. Its full axiom query was independently run before inclusion and printed only `[propext, Classical.choice, Quot.sound]` (the list length is axiom-free). The delivered source has SHA-256 `e7f642eed7592f9ff2151b67d7e7d855cc54a6096bc9e19be66415c94c0cb21b`.

Additional coordinator replay covered the full star-candidate family, DRAT core, arm-vector DP, SAT catalogue realisations, GAP/Sage groups, and parent unit/hash checks. Those receipts and large queries are recorded in `proof.md`; large untrusted-input artifacts are deliberately not committed.
