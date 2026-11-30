# Case 1100: certified unpinned closure of one hard parent

## Result and exact scope

**Case 1100 of the second-sender split for K58 row `00457a253b04` is UNSAT without any
placement assumption or symmetry argument**, subject to the explicitly imported premise that the
supplied two-class catalogue of good 3-colourings of $K_{16}$ is complete.

The parent formula is `capped.cnf + 47 case units`, sha256
`e421d684963a180c39ee4751c0fc3b635d4f77925b5114119ba361610a8878f8`.
Case 1100 was absent from both the earlier 58,754-case RUP certificate and the independently
replayed 40,425-case A/AC coverage. It is therefore a genuinely new exclusion: one of the 8,128
hard parents, not a row, profile, cover, Lemma L, or Ramsey-bound result.

The original supplied pinned proof was independently checked before this audit; its raw logs are
`supplied-sha-check.log` and `supplied-drat-trim.log`.

## Independent checks performed here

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

Its deleted 389 MB monolithic proof was **not regenerated** and is **not** relied on here. The
accepted closure consists of the 144 independently replayed refutations and the placement cover.

## Consequence and remaining work

Combining the earlier certified layers with this new parent gives 62,349 distinct listed exclusions,
leaving 62,899 effective cases, and reduces the hard-parent set from 8,128 to **8,127 open parents**.
This is a semantic combination of proof layers, not one combined DRAT file.

The nearest open problems are the other hard parents and any general mechanism that transports this
placement/guard argument to them. Nothing here closes another parent or moves a Ramsey bound.
