# Global-red certificate: independent verification and next leverage

## Verdict

**The 14b/111 placement remains open.** The new certificate is mathematically
useful, but its two SAT projections and six excluded exteriors are not placement
closures. This audit strengthens the six-exterior result and disproves the idea
that the new cell-local filters provide new logical strength over the supplied
base.

## What was independently established

1. All 32 archive payloads match the supplied hashes. The principal graph is a
   triangle-free 15-regular graph on 58 vertices with red independence number 16,
   maximum codegree 12 and matching histogram 12:52, 13:122, 14:261. Its three
   cells have red independence number 5. Both round-1/2 models satisfy their
   exact inputs (672,227 / 847,944 clauses) and have alpha 18 / 17, so neither
   extends to a good four-colouring.
2. The two-anchor $A,B,C$ partition condition is correct, including the
   `L_triangle` distinction and the anchor-orientation details. Both nine-vertex
   cores are non-red, 27-edged, not two-colourable, and two-colourable after
   each of the 27 single-edge deletions. The independent control agrees on all
   1,024 five-vertex labelled graphs and 300 larger generated examples.
3. **All 2,016 pair clauses and all 1,092 triple bounds are redundant over the
   base cell semantics.** Every one of 1,456 ideal cell clauses, in all three
   cells and in both the reduced continuation and the full physical job, is
   UNSAT under negation — 8,736 checks, no counterexample. Verbatim-missing
   clauses and clauses shortened by pins do not change that conclusion. This
   does not invalidate their semantics; it says their content was already there.
4. **The six exterior exclusions survive removal of both codegree filters.**
   Independent complete enumeration gives unrestricted banks
   260, 204, 450, 527, 1011 and 530, compared with reproduced filtered banks
   119, 160, 276, 380, 692 and 384. Each explicitly formed conclusion set really
   is red-independent of size 17. The original verifier never checked that union,
   and described the filters as necessary although its fixed-graph hypotheses
   do not supply them. The count needs red degree at least 15 at the free marks
   and at the selected exterior vertex, exactly as in the 15-regular branch.
5. For both surviving clean exteriors the best certificate of this shape has
   value 16, not 17. A hypothetical degree-16 vertex gives guarded stronger
   statements, but that does not close the current 15-regular case.

`verify_six.py` is the independent, no-archive-code verifier, and is included
with its exact graph inputs. `checks/six-independent.log` is its recorded PASS.

## What was tested and rejected as leverage

The following compound instance was built, decoded and checked byte-for-byte:

* the previously verified 527,515-clause K14 all-centre formula;
* 98,280 clauses for the exact 1,092 triple-bound encodings / 53,508 auxiliaries;
* 2,016 pair-obstruction clauses.

Total: 211,953 variables / 627,811 clauses, raw SHA-256
`a3df4e71f890d83173ea2be96b260df9ad57b3ed3b47f0bb31698f2bfef60ded`.
The independent decoder recognizes every generator counter and has a genuine
negative control that modifies a counter variable and detects the difference.
See `checks/combined-verification.json`.

A CaDiCaL 2.1.2 run took 1,200 seconds / 9,769,970 conflicts and returned
**UNKNOWN**, not UNSAT. Since the new local constraints are logically redundant
over the base, their effect on runtime is a propagation experiment, not stronger
mathematics. The incomplete DRAT trace was hashed and deleted, not certified.
No further run of those variants is recommended merely for a larger conflict
budget.

## Concrete next step

Use the small exact two-non-red-colour cell test when filtering red graphs: it
is inexpensive and subsumes the pair relaxation. To make new progress on the
placement itself, encode or prove the **shared-colour and K15-template linkage**
between the remaining twelve marked supports and the cross-cell red edges.
Extra red-independence bounds and more affine copies of cell-local obstructions
cannot close that missing condition. The separate upstream 39-exclusion
certificate set is still required for the global 39/41 claim.

## Reproduce

All paths here are relative to the project root unless passed as `$here`.

```sh
# 9.4 MiB archive source used for the structural checks:
sha256sum attachments/session-43ss/K58_14b_global_red_certificate.zip \
  attachments/session-43ss/K58_14b_two_anchor_proof.md

python3 results/k58-global-red-audit-2026-12-03/verify_six.py \
  results/k58-global-red-audit-2026-12-03/inputs

# Needs the pinned project Python + the two exact prior supplied formulas kept
# in .scratch/ as shown in verify_cells.py.
.scratch/k58/.venv/bin/python results/k58-global-red-audit-2026-12-03/work/verify_cells.py
```

`work/verify_combined.py` reconstructs the entire compound instance; its
arguments are the prior K14 base, triple output, the pair-only original, and
the final combined CNF. Those large generated artifacts remain under
`.scratch/k58-global-red-2026-12-03/`, not duplicated in the repository.
