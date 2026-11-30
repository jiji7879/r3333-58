# Independent audit of the K58 row `00457a253b04` certified state (member m2, direction d4)

Scope: verify existing claims, produce no new case closures. Everything below was recomputed with
code in this directory; no prior audit script was imported. Inputs are the retained artefacts named
in `reproduce.sh`; hashes of the two input formulas are printed by `work/caps.py`
(`row.cnf` = `9b408ba4…fdd71`, 17,847 vars / 169,339 clauses; `baseline.cnf` = `7f1ddb1d…47991`,
45,527 vars / 227,690 clauses; `edgeonly.cnf` = row + the 378 cuts).

## 1. What passed (machine-checked here)

**(a) The 18 row-level case closures: 18/18 complete pass.**
For each of `1089, 1090, 1092…1097, 1099, 1100, 1102…1109` I rebuilt `row.cnf` + that case's 47
units (4 guards `11598, 12076, 12554, 13032` + 43 colour-1 indicators of vertex 17 derived from
`(shape, A, C, D)` by my own encoder, `var(i,j,c) = 4·idx(i,j)+1+c`). Results:

* all **18/18 formula sha256** equal the recorded `formula_sha256`;
* all **18/18 retained trimmed proofs** decompress to the recorded `trimmed_sha256`;
* `drat-trim` (compiled here from upstream `drat-trim.c`, sha256 `d834b649…c2ee`) prints
  **`s VERIFIED` 18/18** on *my* rebuilt formulas (`logs/verify_retained.json`).
* 11 of the 18 were additionally **re-solved from scratch** by kissat 4.0.4 within 500 s with a
  fresh DRAT proof, again `s VERIFIED` (`logs/cases18.jsonl`). The 7 not re-solved in budget
  (1090, 1099, 1104, 1105, 1107, 1108, 1109) are covered by the retained-proof check above; my
  re-solve timeouts are measurements, not evidence.
* Cadical 2.1.2 could not close `row + 47 units`, `row + 43 indicators` or `row + 15 no-good`
  in 330 s each, while kissat closes them in 9–40 s. Solver choice matters here; this matches
  m1's note that cadical is far worse on this family.

**(a′) Case 1100 in its three forms, fresh proofs.** With my builder, kissat 4.0.4 and `drat-trim`:
`row + 47 units` (79.7 s), `row + the 43 colour-1 indicators` (75.0 s) and `row + the 15 no-good
literals` (77.5 s) are each UNSAT with `s VERIFIED`. This re-derives the 15-literal no-good by a
fresh proof whose formula and units are mine (`logs/cases_single_*`), independently of the
retained certificate; the 47-unit formula hash equals the recorded `8bdac436…`.

**(b) The 378 pentagon cuts are entailed by `row.cnf` — 378/378.**
For each length-5 cut clause I refuted `row.cnf` + its five negated literals with cadical 2.1.2
(10 s cap each, 3 workers, 121 s wall) and checked every proof with `drat-trim`: 378/378
`s VERIFIED` (`logs/batch_cuts_031653.json`). This converts the layer that the AC replay had to
carry as "previously accepted cap/cut semantics" for the **cut** half into a machine-checked
implication `models(row) ⊆ models(row + 378 cuts)`.

**(c) Coverage arithmetic over the retained 125,248-case list reproduces exactly.**
Recomputing each node's coverage as *literal containment of the node pin set in a case's 47 units*
(not from any recorded coverage file) gives:

| layer | nodes | cases |
|---|---|---|
| A (guards + class-0 neighbourhood of 17) | 30 (of 101) | 30,720 = 30 × 1,024 |
| AC (+ class-2 neighbourhood) | 250 (of 1,185) | 9,705 |
| union | 280 | **40,425**, disjoint layers, **equal to the recorded `covered_cases.json`** |

Also reproduced: 125,248 contiguous case ids with shape counts 555: 11,264, 455: 92,160,
545: 10,912, 554: 10,912; the 8,128 hard cases in the documented per-shape split
(555: 1,024, 455: 5,120, 545: 992, 554: 992); and that the 15-literal no-good
`¬x(17,{1,3,6,7,12,31,35,36,37,38,45,48,49,50,51})=1` covers **exactly one** case, 1100, of the
125,248 (`logs/coverage_audit.json`). The 18 closed cases are not in the 40,425.

## 2. What did NOT verify — the cap layer, and why it matters

`baseline.cnf` = `row.cnf` + 378 cuts + 57,973 clauses of **651 cap counters**. I extracted the 651
components independently (union-find over auxiliary variables; 0 geometry mismatches): each is an
at-most-`k` encoding over the atom set `{(w,x)=p : x ∈ class q, x ≠ w, (w,x) not pinned to p}` with
`k = 5 − pre`, i.e. the claim is *"w has at most 5 colour-p neighbours in class q"*.

**The missing implication.** The earlier campaigns verified the *encoding* (every size-`k` atom
pattern extends; the counter forbids `k+1`), but never that `row.cnf` (or `row + 378 cuts`) entails
the cap. Without that, `baseline` is *stronger* than the row and `UNSAT(baseline + pins)` does not
transfer. My check is the direct one: refute
`edgeonly.cnf + (at least k+1 atoms true)` with an exact selector encoding (`t_T → ⋀T`, one clause
`∨_T t_T`), checked by `drat-trim`.

Result at a uniform 12 s kissat cap, all 651 components attempted:

| k, atoms | verified UNSAT | attempted |
|---|---|---|
| 1, 10 | 15 | 15 |
| 3, 11 / 12 / 13 | 20 / 20 / 10 | 20 / 20 / 10 |
| 4, 13 / 14 | 20 / 10 | 20 / 10 |
| 5, 13 | 63 | 106 |
| 5, 14 | 72 | 345 |
| 5, 15 | 105 | 105 |
| **total** | **335** | **651** |

316 components are **open at 12 s** (0 returned SAT), so 335/651 cap entailments are now
machine-checked and 316 remain unproved (`logs/caps.jsonl`, resumable). Two further facts make this
the real bottleneck rather than a formality:

* **caps are not RUP.** On four sampled components, unit propagation alone refutes only 3/30, 10/30,
  15/30 and 17/30 of sampled `(k+1)`-atom subsets; the caps need search.
* **solver-sensitive.** Component 15 (`w=2, p=1, q=2, k=5`) is open at 600 s under cadical 2.1.2 but
  `s VERIFIED` in 9 s under kissat; component 1 takes 41 s, component 300 98 s. A 651-component
  full pass at those times is hours, not minutes.

**Consequence for the count.** Of the 62,366 listed exclusions, the 3,594 cases that are new in the
AC layer (9,705 AC cases minus the 6,111 already in the 58,754 RUP layer) are certified only
*conditionally* on the caps: 335/651 of those implications are now checked, 316 are not. The 18
row-level closures and the 378 cuts are unaffected.

## 3. What I could not audit at all

**The 58,754-case RUP layer has no retained per-case certificate.** I found no case-id list,
manifest or proof set for it in the repository (bounded search: the literal `58,754`/`58754`, and
files with ~58,754 entries). It is quoted from the owner's triage. So the total 62,366 is not
re-derivable end-to-end from the retained artefacts; what is re-derivable is its internal
arithmetic — 40,425 (verified above) + 3,594 AC-new + 18 (verified above) = 62,366, given the
58,754 figure.

**Consequently the audit-verified floor is 58,772** = 58,754 (imported, unverified here) + 18
(row-level, verified here). 62,366 should be quoted with the AC-transfer caveat until the remaining
316 cap entailments are proved (or the 3,594 cases are closed at the row level instead).

## 4. Files

| path | what |
|---|---|
| `summary.json` | machine-readable totals of every check |
| `reproduce.sh` | exact reproduction, steps 0–5, cheapest first, all resumable |
| `work/caps.py` | independent extraction of the 378 cuts and 651 cap components; `work/caps.json` |
| `work/batch.py` | generic base+units refutation runner with `drat-trim` verification (used for the cuts) |
| `work/case*_row.py`, `work/run18.py`, `work/verify_retained.py` | 18-case rebuild / fresh solve / retained-proof verification |
| `work/runcaps.py`, `work/capcheck.py`, `work/enc.py` | cap-entailment checks and encodings |
| `work/coverage_audit.py` | coverage, shape, hard-family and no-good arithmetic |
| `logs/` | `verify_retained.json` (18/18), `cases18.jsonl`, `batch_cuts_*.json` (378/378), `caps.jsonl` (651), `coverage_audit.json` |

## 5. Limits of this report

No claim about the row as a whole, about any Ramsey number, or about any *open* case. Timeouts are
never used as evidence. The 18-case verification shows the retained proofs are proofs of *these*
formulas; it does not re-establish that the 47-unit case split is the right case list (m1's d5) or
that `row.cnf` encodes the intended combinatorial object (m8's d8).
