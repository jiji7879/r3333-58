# Independent AC proof replay for K58 row 00457a253b04

This audit concerns the 250 verified-UNSAT class-0+class-2 (`AC`) node records in
`.ultramath/smx2bfozl/m1/work/levAC/results.jsonl`. Their original DRAT files had been deleted,
so the original proof hashes alone were not treated as evidence.

## What was rerun

- Rebuilt every one of the 250 formulas from `work/baseline.cnf` and its retained node pin list.
- Re-ran Kissat 4.0.4 with DRAT output and checked every proof with `drat-trim`.
- **248/250** regenerated proofs were byte-identical to their original recorded proof hashes, and
  all 250 rebuilt CNF hashes matched.
- The two remaining nodes timed out at the original 12-second setting and were rerun at 150 seconds:
  - `AC|1,3,5,10|30,32,33,35,36`
  - `AC|1,3,8,10|30,32,33,35,36`
  Both returned UNSAT and passed `drat-trim`. Their fresh proof hashes are retained in
  `proof-records.json`; byte identity with the deleted originals is not claimed for these two.
- Checked all 250 current proof files against the freshly logged proof hashes.

The regenerated proofs are retained in:

- `.ultramath/smx2bfozl/m1/work/levAC_replay/` (248 proofs)
- `.ultramath/smx2bfozl/m1/work/levAC_retry/` (2 proofs)

The 252 temporary reconstructed CNFs (250 first-pass plus two longer-cap retries) were deleted only
after all checks. No DRAT file was deleted.

## Exact coverage

All 125,248 case identities were compared with the independent case enumerator used for the accepted
propagation census. Exact literal containment was then checked for every covered case of every one
of the 280 A/AC nodes.

- 30 A-level nodes exclude 30,720 cases (already covered by the existing RUP certificate).
- 250 AC-level nodes exclude 9,705 cases, disjoint from the A-level set.
- Total: **40,425 distinct cases**.
- **3,594 of these are new** beyond the 58,754-case row-level RUP certificate.

Combining the two differently certified layers therefore excludes 62,348 distinct listed cases,
leaving 62,900 effective cases. This is a semantic combination, **not** a single DRAT certificate:
the AC proofs use `work/baseline.cnf` (`row + 378 pentagon cuts + 57,973 cap-counter clauses`, sha256
`7f1ddb1dc0b6494c4be7de382bc0e3ecbbc27e0238192b0e7f87cd5b1ce47991`). Transfer to the row uses the
previously accepted cap/cut semantics. This audit did **not** rerun the 651-cap or 378-cut soundness
campaigns.

No unrun case is claimed UNSAT, and no row, profile, cover, Lemma L, or Ramsey-bound conclusion
follows. See `summary.json` for the machine-readable totals and `proof-records.json` for every node,
formula hash, proof hash and checker verdict.
