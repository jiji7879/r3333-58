# What the global-red certificate establishes

## Status

`NOT YET: the goal #1 is open` (ledger gate). Entry #2 is a verified finite
certificate audit; the remaining leverage goal is entry #5.

The supplied finite certificates are verified with the corrections below.
**No placement, cube, parent or global Ramsey bound is closed.** The live
question is now the shared-colour/template linkage across marked supports.

## Evidence

The principal graph really is a triangle-free 15-regular graph with alpha 16,
codegree 12 and the stated matching histogram. Both SAT models satisfy their
exact formulas, but have alpha 18 and 17; neither can extend to a good
four-colouring. The round-3 and variant statuses are UNKNOWN only.

The two-anchor equivalence holds. With the anchor edge green, the three possible
spoke-label classes have the claimed independence properties. Edges incident to
the BB class are forced green, with BB-to-BG and BB-to-GB edges using the other
anchor's blue spokes. The converse construction has a blue bipartite side and
no green triangle unless two BB vertices are joined by an L-triangle edge. The
two 27-edge, nine-vertex finite obstructions are exact and edge-minimal.

The two-nonred-colour cell semantics are implied by both hash-bound formulas:
all 1,456 ideal clauses for each of three cells, in each of the full and reduced
inputs, are UNSAT under negation (8,736 cases, 0 failures). Verbatim missing
clauses are not proof of weaker semantics; shortened pinned clauses matter.
Consequently the 2,016 pair and 1,092 triple additions are logical consequences
of the existing base. A run combining them with the K14 cap was UNKNOWN after
9,769,970 conflicts. That is a propagation benchmark, not stronger mathematics
or any placement verdict.

The six fixed-exterior exclusions are valid after removing both codegree
filters. The unrestricted support banks are 260, 204, 450, 527, 1011 and 530;
the recorded smaller banks are also reproduced. The (x,Q) condition survives
all six full banks. The concluding 17-sets are explicitly independent, not just
numerically counted. The fixed-graph exclusory mechanism needs no extra
codegree hypothesis. Its 15-regular and 14-support hypotheses are exactly those
of the archived profile; a free mark of lower degree is out of scope. Whether a
codegree cap is independently available is separate and not needed here.

For the two surviving clean exteriors this mechanism maximizes at 16. It cannot
repair them in the 15-regular setting. Degree-16 variants are guarded statements
only.

## Checked conclusions

- Complete manifest and independent original `verify.py`, pair, controls, support
  runs passed.
- Independent six-exclusion verifier passed, including both larger banks, the
  actual independent 17-sets, sharpness at 13, and val=16 on both clean graphs.
- Complete implication checker passed with no counterexample in either base.
- Compound CNF decoder passed all 98,280 triple and 2,016 pair clauses, with a
  modified-variable negative control; no incomplete solver trace was retained as
  a proof.
- No new full placement CNF is asserted UNSAT. The whole-cell and fixed-exterior
  certificates concern proper subsystems.

## Checks not supplied or still open

The 39-family external exclusions remain external. The full cross-cell marked
support/template linkage is not proved. Other cube placements, the remaining
parent families and the unreturned-ticket case are untouched. No claim of a good
four-colouring of K58 was found either.

## Practical next action

Test exact cell two-colourability while filtering red graphs and target the
shared-colour/K15-template compatibility of the twelve free marked supports.
Do not repeat affine pair copies, triple counters or unchanged large conflict
budgets and expect them to resolve that gap.

Reproduction and machine-readable receipts are in
`../../results/k58-global-red-audit-2026-12-03/`.
