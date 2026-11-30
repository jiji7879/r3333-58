# Case 1100: certified unpinned closure of one hard parent

## Result and exact scope

**Case 1100 of the second-sender split for K58 row `00457a253b04` is UNSAT without any
placement assumption, catalogue-completeness assumption, or symmetry argument.** It now has two
independent closures: a catalogue-free two-formula complementary proof described immediately below,
and an earlier 144-placement proof whose only external mathematical premise was completeness of the
supplied two-class catalogue of good 3-colourings of $K_{16}$.

The parent formula is `capped.cnf + 47 case units`, sha256
`e421d684963a180c39ee4751c0fc3b635d4f77925b5114119ba361610a8878f8`.
Case 1100 was absent from both the earlier 58,754-case RUP certificate and the independently
replayed 40,425-case A/AC coverage. It is therefore a genuinely new exclusion: one of the 8,128
hard parents, not a row, profile, cover, Lemma L, or Ramsey-bound result.

The original supplied pinned proof was independently checked before this audit; its raw logs are
`supplied-sha-check.log` and `supplied-drat-trim.log`.

## Catalogue-free certificate: two complementary formulas

Let $p$ be the supplied placement on the 77 edges inside $N_1(17)$ not already pinned by the row.
The two CNFs are the parent plus, respectively:

- all 77 positive placement literals (`pos`, sha256
  `03a94b01c02fe308b22b388eb2d743f52e59165f606b51e0f2b5380b7966525f`);
- one 77-literal clause containing the negation of every one of those literals (`neg`, sha256
  `50b6ee20400ea6936db36c146df2b0b0005895c6c3f259e4dd0aec3a02d8c2eb`).

These cases are complementary: any assignment either agrees with $p$ on all 77 edges or differs on at
least one. `pos` proves that no parent model carries $p$; `neg` proves that every parent model carries
it. Both are DRAT-UNSAT, so the parent is UNSAT. No placement orbit or catalogue is used at all.

I reran the full `verify_all.py` audit in 98 seconds. It rebuilt the parent, both complement formulas,
all 144 orbit-branch formulas and the cover, matched every hash, and checked **all 147** stored
trimmed proofs with `drat-trim` (144 branches, one cover, `pos`, `neg`). Every result was
`s VERIFIED`; every placement agreed with the existing pinned edges, and the negative clause was not
a negated base unit. The negative trimmed proof has sha256
`e2dd0a56fc9c21d95401a7d9bb2db1bd798a4d17eebdb76793a68fe1cd31fe54`. The positive proof is the
supplied trimmed certificate, reproduced byte-for-byte. See `verify-all-complement.log` and
`two-proof-summary.json`.

This is the same single parent as below, not a second exclusion. Its significance is that the earlier
catalogue-completeness premise is no longer needed.

**Catalogue update.** The catalogue premise used by this earlier route has now been independently
proved: exhaustive nauty enumeration finds 388 triangle-free 5-regular graphs, of which exactly one
admits a triangle-free two-colouring of its complement, with 72 splits and exactly the two supplied
$K_{16}$ isomorphism classes. See [the placement census audit](results/k58-placement-census-2026-11-30/README.md). This is a proof only
for $K_{16}$: earlier $K_{14}$ and $K_{15}$ counterexamples have both been **retracted** after direct
isomorphism checks. Their completeness is now undetermined.

## Earlier independent check: 144-placement closure (catalogue premise)

### 1. Exhaustive placement set, replayed from the catalogue templates

The stopped run's embedding routine was rerun from the two catalogue templates and all six palettes,
with complete labelled bijections and every triangle asserted:

- 27,648 raw template embeddings, broken down as **0 and 27,648** by template;
- **144 distinct labelled placements**, exactly one $S_4\times S_3$ orbit;
- the resulting placements and representative matched the stopped run byte-for-byte;
- the exact same set fed every proof generator below.

This rerun took 198.781 seconds. It verifies the finite placement computation. It does **not** prove
that no other good $K_{16}$ 3-colouring exists outside the two supplied catalogue classes: that
completeness premise remains imported, exactly as in the cover.

### 2. All 144 placement refutations, regenerated

`cd .ultramath/smx2h1nhy/m2 && python3 verify_case1100.py --rerun` completed in 6 minutes 29 seconds.
Every input hash, generator identity, placement property and transfer check passed. All 144 formulas
were solved by Kissat 4.0.4 and every proof returned `drat-trim`'s **`s VERIFIED`**.

An independent before/after comparison of the original and regenerated records found:

- **0/144 CNF hash mismatches**;
- **0/144 proof hash mismatches** (every original proof regenerated bit-for-bit);
- 361.0 seconds wall time in the proof batch itself, maximum single Kissat time 8.72 seconds;
- 1,182,288,156 bytes of checked DRAT in total.

The complete log is `verify-rerun.log`; machine-readable totals are `closure-summary.json`. The
runner deletes most large CNFs/proofs after checking them; the proof set is reproducible, not an
archive committed to the repository.

### 3. No symmetry is needed for this closure

The 144 placement cases are exhaustive by the cover lemma and each is separately refuted. Thus the
parent is UNSAT even without transferring a proof between placements.

Separately, the report's semantic transfer ingredients were rerun successfully: row/capped edge
layers and case units are permutation-invariant, and 8,689 cap-bound subsets all extend to their
counter auxiliaries. These checks support the transfer argument but are not needed for the direct
144-refutation route.

### 4. Single-cover formula: encoding checked, large proof not replayed

The selector/disjunction formula rebuilt exactly with sha256
`ada9be4c598caeb3842ac2d9d36649e0141c27141730aa98cfc20fa6feb68a02`:
45,671 variables and 239,397 clauses, comprising `capped.cnf`, the 47 case units, 11,088 correct
placement-selector implications, and the expected 144-literal disjunction.

Its deleted 389 MB monolithic proof was **not regenerated** and is **not** relied on by either
independent closure. The earlier route used the 144 independently replayed refutations and placement
cover; the current catalogue-free route uses the two complementary refutations above.

## Consequence and remaining work

Combining the earlier certified layers, this parent, the 17 subsequent direct row-level closures,
the completed bare-core audit, and the subsequent 81-node pin-node audit now gives **65,741** distinct
listed exclusions, leaving **28,787** effective cases and **8,110** open hard parents. This is a
semantic combination of proof layers, not one combined DRAT file. See [the 18-case row-level audit](results/k58-row-level-closures-2026-11-30/README.md),
[the bare-core closure audit](results/k58-bare-core-closures-2026-11-30/README.md), and
[the 81-node closure audit](results/k58-pin-node-closures-2026-11-30/README.md), whose 3,168 new
exclusions were computed against the exact 62,573-case old union.

The nearest open problems are the other hard parents, exact $K_{14}$ and $K_{15}$ catalogues, and
proofs that scale across cases. No row, profile, cover, Lemma L, or Ramsey-bound conclusion follows.
