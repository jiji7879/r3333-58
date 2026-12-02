# Revision closeout

Start with [proof.md](proof.md), the adjudication of item E and the tested,
bounded hygiene follow-up. [notes.md](notes.md) and the append-only
[ledger.md](ledger.md) preserve the claims and their checks.

Headlines:

* the pair-level $K_{58}$ abstraction really is SAT, not an unsatisfiable global colouring;
* K15/K16 have Lean classifications, but the K14 census is not a Lean theorem and
  **115 is not the arm alphabet (332)**;
* the degree cap is 16, while the global mixture cap and pinned-slot sorting were
  over-constrained; multiset conventions are not interchangeable;
* exact non-extension proofs for the eight named K50 corpus queries are finite
  obstructions only, not a K51 proof;
* receipt metadata without a checker is no longer marked CERTIFIED; semantic DRAT
  replay and the optional real CaDiCaL secondary solve are explicit separate gates;
* all 113 ordered Lean modules compile cleanly, with 528 registered `Check` targets.

The small fresh proofs and tiny controls are in `checks/sources/e1-k50/`.
The pair-level source checker is in `checks/sources/e1-pair/`, and the accepted
Lean/K14/multiset review in `checks/sources/e2-m2/`. No full-cover replay or
upstream catalogue rebuild was run. Old and unrelated working files were not committed.
