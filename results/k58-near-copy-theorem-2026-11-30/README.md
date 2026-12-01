# Theorem C and the two conditional parents: final scope (30 November 2026)

> **Update (1 December 2026):** parent 1166 is now closed by an independent direct
> `row.cnf + 47 units` DRAT proof, so Theorem C was not needed to close that parent. The current totals
> are **65,788 exclusions / 28,741 − 1 = 28,740 effective cases / 8,063 open hard parents**. See
> `results/k58-case1166-row-closure-2026-12-01/README.md`. The scoped analysis below is preserved as
> the pre-closure audit and does not change 1092's earlier certification.

## Accepted: Theorem C

Theorem C is proved: in a good 4-colouring of $K_{58}$, four distinct vertices pairwise not joined in
colour $c$, with colour-$c$ degrees 15 or 16, cannot have three partners whose colour-$c$
neighbourhoods each intersect the first in at least 15 vertices.

The self-contained mathematical proof is `theorem-c-proof.md`. The kernel-checked formalization is in
`lean/K58/TheoremC.lean`, with integration at commit
`1dcc8875a017e62b8e995e9cab0d551261039864`. The complete integrated build passed and
`#print axioms K58.theoremC` reports exactly `[propext, Classical.choice, Quot.sound]`, with no
`sorry`, `native_decide` or new axioms. The retained build output is `theoremc-integrated-build.log`.

## Not accepted: a blind +2 parent increment

The advertised Theorem-C route needs, for each parent $P$ and each $x=18,19,20$, a checked refutation
of the at-most-14-overlap formula. Then all three overlaps are at least 15, the degree cap supplies
15/16 critical degrees, and Theorem C applies. **None of the six advertised guard CNFs or DRAT proofs,
`near_copy.py`, or `k58-near-copy.zip` was found.** A scan of 263 ZIP archives is recorded in
`artifact-scan.log`. The existing capped base also retains the unresolved 10-pivot + 291-support
clauses, so even valid capped DRATs would not automatically be row-level exclusions.

The exact ledger reconstruction changes the arithmetic materially:

- **1092 is already certified** by its earlier direct `row.cnf + 47 units` proof and cannot be counted
  again. A fresh replay of that old certificate passes independently: formula SHA-256
  `de50e4f19bc2a5ea5661182b4c7e1f12fd04148750709950a4170c759f1b9b9b`, 39,558,774-byte proof,
  `s VERIFIED`, 0 RAT lemmas. That establishes only the existing entry, not the new near-copy route.
- **1166 is absent** from the current union and remains open. No new proof for it was supplied here.

Thus the certified state stays **65,787 exclusions / 28,741 effective cases / 8,064 open hard
parents**. Theorem C alone supplies no formula identity, no guard encoding, no DRAT and no
capped-to-row bridge. No row/profile/cover/Lemma-L/Ramsey-bound claim follows.

`PARENT_CONDITIONAL_AUDIT.md` gives the full evidence requirements, including the direct 16-clause
form of at-most-14 overlap. `identity-ledger.json` carries both exact parent tuples and $Z_{17}$ sets.

## Reproduce

```sh
python3 results/k58-near-copy-theorem-2026-11-30/verify_scope.py
python3 results/k58-near-copy-theorem-2026-11-30/verify_direct1092.py
bash lean/build.sh  # full Theorem C integration check; see retained log first
```

The first command checks current union membership and retained checker records. The second reruns the
separate old case-1092 DRAT (about nine seconds); it does not run the unavailable near-copy proofs.
