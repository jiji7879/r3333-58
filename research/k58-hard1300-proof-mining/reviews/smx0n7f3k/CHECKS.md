# Coordinator checks for `smx0n7f3k`

1. Read all accepted reports and implementations; compared their inventories with the original, independently checked source/proof identities.
2. Regenerated/re-read exact hashes for rank1298 and rank1289, then replayed the named parent queries and control CNFs with `drat-trim -I -W -U`, never `-w`.
3. Independently implemented naive propagation support recovery and tested 56 real candidates, including maximum-support cases. Also used a toy whose reason chain includes auxiliary variables, to test auxiliary detection instead of accepting a zero count blindly.
4. Independently replayed five depth-one/two target queries for m4, including a two-alternative case split. Checked all 610 distinct shared clauses at each of ranks 1297/1300/1289 for aux activation at the visible endpoint (1,830 checks with zero aux unit/dead flags).
5. Recompiled m2's propagation engine, ran 3,104 naive-vs-C parser/propagation comparisons, rebuilt the proof trails, and replayed its binary-pin and star-four examples with forced strict RUP checks. Ran the final classifier a second time: both banks had 3,722 conflict-surviving clauses, each irredundant under their literal and proper-subclause checks.
6. Checked cohort-kind counts from the TSV and corrected the scope in this README to the actual TTT population (rather than accepting an imprecise blanket-profile label).
7. Confirmed the width semantics: the 2,346 earlier common candidates span all widths at most four, of which 269 are exact width four. The additional m4 portfolio is widths 4–8 total 610; it is not a competitive count with the previous pool.

The checked result is a bounded finite analysis, not an absence theorem for other cases, guards, profiles, widths beyond the tested inventory or proofs of greater than two decisions. The case-specific tails and star residue remain open. No new full-parent solver search, production ledger edit, archive commit, Lean theorem or further model call was used by the coordinator.
