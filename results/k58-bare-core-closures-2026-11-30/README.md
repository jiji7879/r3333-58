# Bare-core case closures without the support-table premise

## Result

A complete rerun of cases 0–299 of the second-sender split against the **135,308-clause bare edge
core** gives **222 DRAT-verified UNSAT cases**. The core is

```
good 4-colouring of K58 + the 313 row unit pins
```

and contains no support table, threshold gadget, auxiliary variable, catalogue, or symmetry step.
Its sha256 is `b73ed403e0b2ff9079b27af0430374083229a3fa87f7bd0f35112922d3840cb5`.
Every case uses only its 43 edge-variable colour-1 indicators at vertex 17.

Independent comparison with the archived **58,754-case RUP census**, the **40,425-case AC list**,
and the previous **18 direct row-level closures** gives only 17 RUP overlaps and no AC or previous-18
overlap. Therefore **205 of the 222 cases are new exclusions**.

## Reproduction

`reproduce_pure_core.log` records the full 268.741-second audit. It verifies:

- all 18 historical CNF rebuild hashes exactly;
- every formula hash, unit-list hash, and proof hash matches the original records;
- all 222 claims return `s VERIFIED`;
- the remaining 78 results are explicitly reported as undecided, not as SAT or UNSAT;
- all 20 bounded-retention proofs re-verify from scratch;
- the 13-literal no-good is byte-identical, and its coverage is exactly three cases.

The per-case records are in `.ultramath/smx2ohdb1/m8/audit/pure_core/records.jsonl`.
Only 20 small proof files are retained; the others regenerate deterministically.

## The reusable 13-literal no-good

Case 7 minimises to 13 literals:

```
726, 1146, 2126, 3402, 3406, 3410, 3414, 3418, 3438, 3446, 3458, 3462, 3466
```

The formula hash is `98a82ad00d4448427d1c70b0f39e59af23d697d1a1af4a1f433859bc9b035e04`;
the proof hash is `42462ee12c7089f0fee188faf9d32b1f566fda2d93ba23f0d652c54e506cdb88`.
It verifies with `drat-trim` and is contained in the unit sets of **exactly 3** of the 125,248 cases:
7, 13319, and 63495.

Case 7 is already one of the 222 bare-core refutations, but the other two were not closed by any
previous layer. Appending their larger case unit sets preserves UNSAT, so **two more exclusions** are
obtained from the same proof.

## State immediately after this bare-core audit

- New bare-core-only cases: **205**
- Additional cases covered by the no-good: **2**
- **Total new exclusions: 207**
- Listed exclusions including all earlier layers: **62,573**
- Effective cases remaining: **62,675**
- Hard parents remaining: **8,110**

## Subsequent certified state

A separate 81-node pin-node audit adds **3,168** further exclusions after exact subtraction of this
audit and every earlier layer. At that point the totals were **65,741 listed exclusions**,
**28,787 effective cases remaining**, and **8,110 open hard parents**. A final 45-case hard-parent
audit adds **45** more, giving **65,786 listed exclusions**, **28,742 effective cases remaining**,
and **8,065 open hard parents**. See [the pin-node closure audit](results/k58-pin-node-closures-2026-11-30/README.md)
and [the 45-hard-parent audit](results/k58-new-hard-parents-2026-11-30/README.md).

No row/profile/cover/Lemma L or Ramsey-bound conclusion follows: these are individual case refutations,
not a proof that the whole row is UNSAT. The extra constraints in the complete `row.cnf` (including its
support table) still matter separately, but these particular exclusions do not depend on them.
