# Eighteen hard cases proved directly on `row.cnf`

## Result

The following 18 cases of the second-sender split are UNSAT, each by its own Kissat 4.0.4 DRAT proof
rebuilt against and verified on **row.cnf itself**:

```
1089, 1090, 1092, 1093, 1094, 1095, 1096, 1097,
1099, 1100, 1102, 1103, 1104, 1105, 1106, 1107, 1108, 1109
```

Case 1100 was already closed. The other **17 are new exclusions**, so the proof layers now exclude
**62,366** of the 125,248 listed cases, leave **62,882 effective cases**, and leave **8,110 hard
parents open**. No row, profile, cover, Lemma L, or Ramsey-bound conclusion follows.

This corrects a rejected earlier submission whose capped-to-row implication was backwards. Nothing
here uses that implication, a projection theorem, a symmetry step, or a placement cover.

## Independent audit

`python3 scripts/verify_all.py` completed all 18 checks with **0 failures in 189 seconds**; its output
is `verify_all.log`. This included:

- `row.cnf + the 43 colour-1 indicators of case 1100` is UNSAT;
- `row.cnf + the 15 positive indicators` is independently UNSAT;
- the 15-literal proof fails against the bare row and on the one-literal-dropped negative control;
- the no-good covers exactly case 1100 of all 125,248 cases;
- all 18 individual `row.cnf + case's 47 units` proofs verify with `drat-trim`.

In addition, I recomputed every formula hash and every unit-list hash from the independent
second-sender case enumerator, and every decompressed proof hash: **zero mismatches in all three
sets**. The two direct no-good proof hashes also match their records. The proof files remain under
`.ultramath/smx2h1nhy/m6/data/rowcensus/proofs/`; exact per-case records are in
`.ultramath/smx2h1nhy/m6/data/rowcensus/records.jsonl`.

The capped-level historical statements remain segregated and are not used for the row closures.

## The 15-literal no-good

The positive indicator literals at vertex 17 for

- class 0: `{1,3,6,7,12}`;
- class 2: `{31,35,36,37,38}`;
- class 3: `{45,48,49,50,51}`

are jointly impossible with `row.cnf`. Their negations therefore form a valid 15-literal consequence
of `row.cnf`. It covers **exactly case 1100**, because all three support sets are saturated; it gives
no other case for free. Dropping all five class-2 literals would cover 63 cases, and likewise for
class 3, but that weaker statement is not the no-good proved here.

The remaining 14 cases in the same 32-case group stayed open at 180 seconds in the weaker 15-literal
row-level form. Those are timeout measurements only, not evidence of SAT or UNSAT.

See `summary.json` for the closed IDs, exact set delta and current counts, and
`verify_all.log` for the full checker output.
