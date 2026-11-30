# Shared-special overlap audit for K58 row `00457a253b04`

Count $k$ **only from class 2 and class 3**:

$$k=|C_{17}\cap\{30..34\}|+|D_{17}\cap\{44..48\}|.$$

The table file `hard_parents_by_overlap.tsv` is copied from UPDATE_4. The independent case enumerator
matches **all 8,128 rows with zero index, shape, set or $k$ mismatches**. It also reproduces the owner's
full hard-parent strata: $k\le3$: 1,408; $k=4$: 1,680; $k=5$: 2,014; $k\ge6$: 3,026.

## Exact outcome table

The main set is the 45 new hard-parent closures. The timeout set is the 1,068 `open` rows from the
same attempt series. Repeated proof rows do not affect the case counts; known prior closures 1096/1097/1100
are not counted as new.

| $k$ | New closures (555 / 455) | Open at cap (555 / 455) | Evaluated | New closures / evaluated |
|---:|---:|---:|---:|---:|
| 0 | 0 / 0 | 1 / 1 | 2 | 0% |
| 1 | 0 / 0 | 10 / 10 | 20 | 0% |
| 2 | 1 / 1 | 44 / 44 | 90 | 2.22% |
| 3 | 18 / 13 | 99 / 94 | 224 | 13.84% |
| 4 | 11 / 0 | 199 / 0 | 210 | 5.24% |
| 5 | 1 / 0 | 251 / 0 | 252 | 0.40% |
| 6 | 0 / 0 | 210 / 0 | 210 | 0% |
| 7 | 0 / 0 | 105 / 0 | 105 | 0% |
| 8–10 | 0 / 0 | 0 / 0 | 0 | not attempted |
| **total** | **31 / 14** | **919 / 149** | **1,113** | **45 / 1,068** |

Most `open` rows are at a 30 s cap; case 1500 supplies the separate 600 s pilot. These rates are attempt
statistics, **not** universal closure probabilities or evidence that an open parent is satisfiable.

## Does the UPDATE_4 rule hold?

**Mostly yes as a qualitative ordering, not as an exact partition.**

- 43 of 45 new closures have $k=3,4,5$, broadly fitting the prediction.
- There are **two direct-closure exceptions at $k=2$**: case **1059** in the first block and **14501** in
  the four-set block. Both have $(k_C,k_D)=(1,1)$. Therefore “$k\le2$ must time out directly” is false.
- All other four-set closures are $k=3$. So the low-overlap tendency carries over there too, but does not
  require an exact $k\ge3$ rule.
- All new direct closures are at 30 s. No new case has $k=0$ or $k\ge6$.
- The $k=3$ stratum has the largest direct-closure rate here ($31/224=13.84\%$); $k=5$ has only $1/252$.
  Low $k$ is not itself a proof of refutability—timeouts are common throughout.

### The exact two $k=2$ exceptions

| case | block | $k_C$ (class-2 specials) | $k_D$ (class-3 specials) | total $k$ | direct proof wall time |
|---|---|---:|---:|---:|---:|
| 1059 | A={1,3,6,7,12} | 1 | 1 | 2 | 23.07 s at cap 30 s |
| 14501 | A={1,3,6,7} | 1 | 1 | 2 | 28.93 s at cap 30 s |

The 14 four-set closures are 13 at $k=3$ and 14501 at $k=2$:
14356, 14359, 14382, 14408, 14446, 14503, 14505, 14510, 14593, 14597, 14625, 14629, 14785 at $k=3$;
and 14501 at $k=2$.

## One-sided and two-sided records

| case | $k$ | positive placement | negated blocking clause | closure |
|---:|---|---|---|---|
| 1024 | 0 | UNSAT | open at 150 s | **not closed** |
| 1025 | 1 | UNSAT | open at 150 s | **not closed** |
| 1100 | 3 | UNSAT | UNSAT | previously certified, not counted new |
| 1500 | 6 | open at 600 s | open at 600 s | **not closed** |

The $k=0,1$ cases do refine the owner’s low-overlap rule on ``pos`` but also expose its limit: the
negation is the bottleneck. There is no two-sided closure at $k=2$ supplied by these runs. ``open`` is
always a timeout, never evidence of satisfiability or UNSAT.

## Complete artifacts

- `unit-attempts.tsv`: all **1,117** unit attempts with raw result, per-class special counts, cap and
  new-closure flag. Includes the 1,068 timeout rows.
- `by-k.json`: exact case lists grouped by $k$, shape and cap, the 14-case block, and two-sided statuses.
- `attempt-rates.tsv`: the complete rate table above.
- `shape-cross-tab.tsv`: the per-shape split above.
- `summary.json`: machine-readable summary.
- `verify.py`: recomputes all checks from the original m6 records and verifies every table. Current global
  totals **65,786 exclusions / 28,742 effective cases / 8,065 open hard parents** come from the 45-case
  audit, not directly from this overlap analysis.

Run `python3 results/k58-overlap-2026-11-30/verify.py`. No timeout or attempt count is promoted to an
UNSAT result; no row/profile/cover/Lemma L/Ramsey-bound inference follows.
