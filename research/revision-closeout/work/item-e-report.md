# Item E: finite claims and their precise non-implications

## Adjudication

Item E is finite and read-only in method. A three-member swarm inspected the
material at max reasoning; **one report was accepted after independent checks.
The other two ended with no usable submission**, so no "no finding" conclusion was
inferred. The coordinator checked the remaining categories directly. The small
additional computations here were finite witness checks and eight tiny extension
refutations, not a new queue, case split or wall-profile experiment.

The interval is unchanged: **the repository's published claim is $51\le R_4(3)\le62$.**
No full $K_{58}$ colouring, full $K_{51}$ colouring, parent closure, or proof of
$R_4(3)\le58$ resulted. Where a historical broad formulation was too strong, this
is a correction of scope, not a mathematical disproof of the intended branch.

| category | what the surviving evidence establishes | what was independently verified in this item | what is not implied |
| --- | --- | --- | --- |
| Pair-level order-58 abstraction | **SAT**. With the T template, $A$ has 15 points and the three usual arms have 14 each. Every word has exactly five 0s and independent ordinary parts, every column is covered exactly 14 times, and every pair has an admissible separating colour. | Rebuilt the actual partition into three words and ran the independent predicate checker: **861/861 pairs**. See `checks/e1-pair-construction.log` and the preserved construction/checker. | Its projection has **4,914** monochromatic triangles inside $X$ and three distinct extremal words among 42 slots. It is **not** a good $K_{58}$ colouring. This proves only that the specified pair-level relaxation cannot refute the branch; it does not decide two-arm or three-arm instances, add the copy cap, or reverse harder-run SAT at bounded theories. |
| K15/K16 classification | `K58.classified_15` and `classified_16` exist and prove `Classified` using the two-element pinned critical catalogues, with `propext`, `Classical.choice` and `Quot.sound`. | Re-elaborated `check/axioms.lean` myself and read the actual two-case derivation. Accepted m2's scoped proof, preserved at `checks/sources/e2-m2/proof.md`. | This does not formalise a K14 classification, turn the catalogue import into a K58 SAT bridge, or transfer the two templates to the arm alphabet. Upstream patch-by-patch and full upstream rebuild were outside this read-only item. |
| K14 | **651 / 332 / 115** for (vertex-only / colour-2 swap / all-colour) quotients in the computational census. The arm alphabet is **332**, not 115. | All **651** representative matrices pass independent triangle and degree checks; all three comment rows were removed explicitly to count **332** typed arm rows. JSON identities are in `checks/e2-k14-witnesses.json`. | The complete 178,836-proof replay was not rerun here, nor was the 115 quotient re-canonicalised independently. It is not a Lean theorem. The 115 representative list is not a finite two-template cover of the 14-arm. |
| Colour-degree cap and slot sorting | The actual cap is $d_c\le16$, not 15. The **withdrawn** constraints include same-colour intersection $\le5$, a global mixture cap of 5 over several arms, and "FIX plus slot sorting" as a standalone symmetry break. | `deg_le_sixteen` was elaborated with the standard axioms (general $K_n$). The source corrections distinguish the per-colour-pair lemma from the global union. | Sorting is sound only for a whole-object relabelling with proved support, not as an ordering constraint on pinned slots. The preferred-cover account uses a **solution-dependent** preferred representative, vertex relabelling, and separate physical/auxiliary invariance; it is not a universal cap or a licence on arbitrary debug `CNFs`. |
| Multiset shortcut | Raw/sorted/preferred conventions are not interchangeable. Colour permutations can erase pins; raw interfaces need not have a unique raw representative. The formal profile built from multiplicities is necessary only. | The 115 versus 332 distinction was checked from the actual census. The preferred-cover/ERRATA claims were read for scope, not re-proved by another cover run. | A multiset-level quotient does not refute a labelled instance. Conversely this does **not** rule out a proper solution-dependent canonicalisation, nor prove that any particular candidate cover is sound. |
| Eight named $K_{50}$ one-vertex non-extensions | For each fixed valid $K_{50}$ base, the exact extension constraint gives **200 variables and 1,575 clauses**. Eight named corpus bases **u00000–u00007** are UNSAT. | Rebuilt each CNF from the old vertices, generated fresh DRAT, and strictly replayed all **8/8** with `drat-trim`. `checks/e1-k50-eight.json` retains raw source/proof hashes; the bytes and `.col` inputs are preserved. | This is a local obstruction only. The earlier phrase "eight known K50s" is not a classification. Nor does the later corpus of 3,985 reported bases remove the vast set of possible bases. It cannot decide nonexistence of $K_{51}$, and this item does not identify a canonical eight-member historical list from those three artifact files alone. |
| Degree/profile-only counting | **SAT positive relaxations**. The two retained positive PB/codegree witnesses meet all **2,084,549** clauses each, with maximum red codegree 14, but carry exactly **1,607** and **1,549** monochromatic triangles. Thus triangle-freeness is essential. | The retained per-model verification records show 0 falsified clauses, full model assignment, exact matrices, ordinary degrees 13–14 and no codegree violation; the numbers and examples were reread against `work/pbwit/*.matrix.txt`. | They prove no row unsatisfiable and no general impossibility for all degree profiles. They demonstrate precisely why codegree/profile-only counting cannot be a wall refutation; other incidence or full triangle constraints, or a different structured argument, is needed. |

## Earlier enumeration and natural restatements

1. The phrase "K14/K15/K16 completeness proofs hold" needs to be split. **K15/K16
   have current Lean proofs** from the imported catalogues. **K14 is a computational
   census with retained logs and concrete witnesses.** The plain summary confuses
   two proof systems and two quotients.
2. A pair-level model being SAT is not equivalent to a physically valid global model.
   Monochromatic-triangle counts are not decoration: they show which omitted full-branch
   module matters. Similarly, the positive PB witnesses explicitly falsify the hypothesis
   that degree/codegree alone creates a contradiction.
3. The original degree-cap/slot-sorting inconsistencies were conflated by the summary.
   Use the corrected local statements; do not reintroduce a global intersection/mixture
   cap or a sorting axiom into pinned slots.
4. Corpus non-extension searches cannot produce an exhaustive K50 obstruction cap.
   Finding thousands of non-extending named bases, while verified individually, is still
   not an enumeration of all possible bases. In particular the choice of a named small
   corpus is just a construction-family restriction, not a proof about $K_{51}$ generally.

## Checks intentionally not rerun

* all 178,836 K14 enumerator proofs and canonical quotient construction;
* the generated Lean replay tree, full upstream catalogue rebuild, or its full semantic paper proof;
* the preferred-cover replay/frozen-mapping proof and the three-arm builds mentioned in those warnings;
* the whole larger K50 extension corpus, the whole 11,585-row cover, or any wall profile.
* any check on notes left unfinished by the two abandoned swarm directions.

These bounds are the result's scope rather than general scepticism about their prior
verification elsewhere. Finite positive witnesses and selected fresh refutations make
concrete what the old shorthand meant, and where it must not be used.

## Files

- E1: `checks/e1-pair-construction.log`, `checks/e1-k50-eight.json`, `work/pbwit`.
- E2: `checks/e2-lean-axioms.log`, `checks/e2-k14-witnesses.json`.
- Preserved member report and its independent axiom script: `checks/sources/e2-m2/`.
- Preserved construction, small K50 bases, exact fresh CNFs and DRATs:
  `checks/sources/e1-pair/`, `checks/sources/e1-k50/`.
- The underlying corpus/ledger and prior population checks are cited, not re-counted here:
  `.ultramath/smwikrjou/m6/RESULTS.md`, `.ultramath/smwikrjou/m2/LEDGER.md`,
  `results/arm-alphabet-14/README.md`, `review/ERRATA.md`,
  `review/preferred-cover/original-export.md`.
