# Certified partial-D pin-node closures (30 November 2026)

## Result and exactly corrected totals

**81 DRAT-verified pin nodes** on the previously audited baseline `B` cover **4,509** listed cases of
row `00457a253b04`. After removing every case in the previously certified **62,573-case union**, these
nodes add **3,168 genuinely new exclusions**:

- shape 555: **1,409**;
- shape 545: **1,495**;
- shape 455: **264**;
- hard parents: **0**.

Updated certified state:

| quantity | before | now |
|---|---:|---:|
| listed exclusions | 62,573 | **65,741** |
| effective cases remaining (94,528 minus exclusions) | 62,675 | **28,787** |
| open hard parents | 8,110 | **8,110** |

**Latest state after the subsequent hard-parent closure layer:** those 45 verified cases add 45 more exclusions with **0 overlap** with the 65,741-case union, giving **65,786 exclusions**, **28,742 effective cases remaining**, and **8,065 hard parents**. See [the 45-hard-parent audit](results/k58-new-hard-parents-2026-11-30/README.md).

This is another semantic proof layer, not one combined DRAT certificate. It is not an UNSAT of the
row, a closed profile/cover, Lemma L, a Ramsey-bound result, or a hard-case closure. As with the A/AC
layer, transfer from `B` uses the earlier cap/second-sender semantics rather than a new syntactic
inclusion claim.

The submitted report's 3,246 figure omitted the later bare-core work. The exact global recomputation
found 3,168 additions. It also mixes stale references to 73 nodes with the actual list of **81**.
Those numerical inconsistencies do not invalidate the proofs, but the old count must not be copied.

## Independent checks

The judge independently performed all of the following, rather than only checking the reported sums:

- Rebuilt and DRAT-checked all 81 compressed retained proofs: **81/81 `s VERIFIED`**, zero failures.
- Matched **81/81 rebuilt formula hashes against the original solver's recorded CNF hashes**, not just
  against a hash calculated during the same replay.
- Recomputed every covered case as direct literal containment of a node's pin list in one of the
  125,248 47-literal case unit sets. All 81 coverage lists match exactly; their union has 4,509 cases.
- Reconstructed the accepted historical RUP ledger: **58,754** conflict cases and **66,494** non-RUP
  cases, together the whole case list. All 24,301 direct propagation proofs are included, and AC adds
  exactly 3,594 cases beyond RUP.
- Re-derived the old union as **62,573** from RUP (58,754), AC (40,425), the 18 direct row closures,
  the 222 pure-core cases, and two extra no-good cases. The 222 pure-core cases have 17 RUP overlaps,
  so their contribution is 205 before the two no-good additions.
- Recomputed the new set as `covered(81 nodes) − old_union`, with 3,168 elements and zero hard parents.

The old 58,754 RUP certificate is not the entire propagation partition: a separate independent full
run found 62,630 propagation conflicts and contains every RUP ID. Historical incompleteness of that
partial certificate is not used to hide any overlap—the new set was formed by explicit ID subtraction.

## Reproduce

The compact semantic audit (all case coverage, all CNF hashes, old/new identities):

```sh
python3 results/k58-pin-node-closures-2026-11-30/verify.py
```

Add `--proofs` to decompress and re-check all 81 retained DRAT proofs as well. Proofs remain outside
Git in the recorded swarm work directories; no large proof archive is committed here.

## Files

- `nodes.json`: all 81 node IDs, exact pin lists, original CNF/proof hashes, coverages and exact new
  coverage after subtracting the previous union.
- `new-cases.json`: the 3,168 additional exclusion IDs.
- `summary.json`: the independently recomputed totals.
- `rup58754.json`, `ac40425.json`, `direct18.json`, `bare-core-222.json`: the explicit set ledgers used
  to avoid double counting.
- `independent-proof-replay.log`: the 81-proof replay.
- `independent-coverage-replay.log`: the independent CNF/coverage/global-set audit.
- `verify.py`, `code/k58m7.py`: the packaged verifier and independent case enumerator.
