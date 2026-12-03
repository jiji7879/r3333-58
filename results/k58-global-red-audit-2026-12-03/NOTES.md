# Verified content and limits of the global-red certificate

1. Applied checks, not assumptions. The archive has 32 payload hashes all passing.
   `verify.py`, `test_pair.py`, `controls.py` and `supports.py` pass. The graph is
   15-regular, red-triangle-free, alpha 16, codegree 12 and has private-edge
   matching histogram 12:52, 13:122, 14:261. Round 1/2 models satisfy 672,227 /
   847,944 clauses respectively and have alpha 18 / 17. They do not extend to
   good four-colourings. r3 and its two tested variants are only UNKNOWN.
2. Two-anchor lemma. Interchange colours so the anchor edge is green. The spoke
   pairs are BB, BG or GB. BG and GB vertices are independent in L; edges incident
   to BB are green, respectively via the other anchor's blue spokes. Every green
   triangle inside L therefore has at least two BB vertices. A partition with BB
   independent in L_triangle and BG/GB independent in L constructs the required
   join colouring, proving the converse. The nine-vertex core then forces equality
   between vertices 17 and 20, while the other triangles force them to be the
   distinct classes of 24 and 21. The checker's independent 27 single-edge deletion
   tests all pass, so this particular finite obstruction is correct and minimal.
3. Semantics, not spelling. The reduced continuation omits some ideal triangle
   clauses verbatim and other clauses are shortened by positive pins. That fact
   alone says nothing about logical weakening. Independently testing every one of
   the 1,456 ideal clauses for every cell, against both the full physical job and
   the reduced 938,442-clause formula, gave UNSAT on negation in all cases. Hence
   the 2,016 pair and 1,092 triple restrictions are implied over either base.
   They may alter propagation but do not change satisfiability. A twenty-minute
   CaDiCaL analysis of all of them together with the K14 cap returned UNKNOWN;
   this is not a measurement of new logical strength and not a proof.
4. The six exterior exclusions are correct after removing the advertised support
   filters. The independently enumerated unrestricted banks are respectively
   260, 204, 450, 527, 1011 and 530, larger than the reported and independently
   reproduced 119, 160, 276, 380, 692 and 384. Every transformed support through
   x misses Q; each explicitly formed concluding union is red-independent of
   size 17. Marks share the root red vertex and are pairwise non-red, needed free
   marks are counted without duplication by red degree at x, and their supports
   miss Q as a consequence of the full bank. No codegree premise is needed for
   this conclusion. Whether the extra codegree filters are useful independently
   is a separate question, not needed for the exclusion.
5. Effectiveness boundary. For both clean alpha-16 exteriors, the best value of
   the fixed-exterior certificate is 16, not 17. Cell-local obstructions exclude
   those two specific graphs, but no support re-assignment exclusion follows by
   this red-independence test. At a hypothetical degree-16 version of x the value
   reaches 17, but that is a guarded statement, not a 15-regular closure and not
   evidence for a changed profile. The residual bridge is shared colour/template
   linkage between marked links and cross-cell red edges.
6. Advice. Use the small exact two-nonred-colour cell test during red-graph search;
   it dominates the coarser pair filters. Do not fund more affine copies or triple
   counter variants over this base. Encode or prove cross-cell shared-colour /
   K15-template linkage to constrain the twelve remaining marked supports. Keep
   the original 39-family external evidence as a separate dependency.
