# Case 1500: smaller exact (D2-out) encodings — measured comparison

**Outcome.** Three exact, machine-checked alternative encodings of the certified
outside-union condition
$\left|(Z_{18}\setminus Z_{17})\cup(Z_{19}\setminus Z_{17})\right|\ge 3$ were
built for the exact case-1500 formulas. On the exact certified positive branch,
with the identical Kissat 4.0.4 binary, identical flags and a baseline that
reproduced the certified DRAT **byte for byte**, the best variant (portfolio)
needs

* **8,892,084 conflicts instead of 9,711,181** (−8.44 %),
* **768,673,216 DRAT bytes instead of 845,474,009** (−9.08 %),
* **288.57 s instead of 319.04 s** solver CPU time (−9.55 %),
* **209.90 s instead of 240.21 s** drat-trim CPU time (−12.6 %;
  144,835,284 instead of 157,127,015 resolution steps).

The portfolio certificate replays to `s VERIFIED` with drat-trim (0 RAT lemmas
in core, 3,029,106 of 9,203,108 lemmas in core), so it is a second,
independently verified, 9.08 % smaller certificate for the same positive branch.
The same check reports 9,203,108 DRAT lemmas instead of 10,022,721 (−8.18 %) and
7,288 instead of 7,302 original clauses in the core.

**No new exclusion.** The open case-1500 residual was attacked with all four
encodings (`plain` = parent + D, `neg` = parent + negated placement + D). Every
run is UNKNOWN at its stated cap (600 s wall, resp. the deterministic
10,022,722-conflict budget); UNKNOWN is not a verdict. Case 1500 remains **OPEN**,
the second-sender counters are untouched (65,796 / 28,732 / 8,055) and the frozen
cover is untouched (101,594 / 11,585). The six certified IDs and the case-1500
positive-branch increment are neither duplicated nor recounted.

## 1. What the D layer is, and what "equivalent" means here

The certified layer (results/k58-case1500-positive-branch-2026-12-01) is

1. 39 definitional clauses triples $q_v \leftrightarrow (a_v \lor b_v)$ where
   $a_v,b_v$ are the colour-1 literals on $(18,v)$ and $(19,v)$ — 117 clauses;
2. a generalised Sinz **at-most-36 counter on the 39 negated** $q$ variables —
   1,368 auxiliary variables, 2,703 clauses.

Both alternatives below keep the 117 definitional clauses **verbatim** (checked
clause by clause against the certified formula) and replace only part 2 by an
exact encoding of "at least 3 of the 39 $q$ are true". Because $q$ is pinned to
$a_v\lor b_v$ in both layers, the new formulas have exactly the same models on
the row variables as the certified one; the projection argument is what makes a
refutation of a new formula say the same thing as a refutation of the certified
one, given the already-certified D2-out extension semantics
(`SEMANTICS.md` of that result directory).

| layer | auxiliary vars | clauses | note |
|---|---|---|---|
| certified Sinz at-most-36 on $\lnot q$ | 1,407 | 2,820 | baseline |
| compact two-direction counter on $q$ | 156 | 540 | 117 defs + 423 counter clauses |
| auxiliary-free combination (GAC) | 39 | 858 | 117 defs + 741 long clauses |
| portfolio (compact counter + combination) | 156 | 1,281 | redundant strengthening of the counter |

## 2. Machine-checked equivalence (`semantics_compact.py`, `check_combo.py`)

Nothing here rests on a report; each claim is a finite complete check.

* **OR layer**: all 8 truth patterns for each of the 39 candidates, re-derived
  from the emitted CNF; the 117 clauses are byte-identical to the certified ones.
* **Compact counter** (`at_least_k_counter`, 423 clauses: base 4, forward 114,
  carry 114, reverse-A 114, reverse-B 76, unit 1). Every clause is matched to the
  template that produced it and each template is verified for **all** (capped
  prefix count, input) patterns at $n=39$ — a complete case analysis showing the
  canonical counting assignment satisfies every non-unit clause for every input
  and the unit exactly when at least 3 inputs are true. Independently, complete
  DPLL decisions for every input assignment with $n\le 8$ and every $k\le 3$
  (both the new counter and the certified Sinz counter) confirm the encoding is
  satisfiable exactly on the side of the bound.
* **Soundness at real size**: counter + all 9,139 clauses "at most 2 of the 39
  $q$ true" is **UNSAT** (Kissat 4.0.4); counter + "exactly {1,2,3} true" is
  **SAT**. Same pair for the certified Sinz layer and for the portfolio layer, so
  all three layers accept exactly the same $q$ assignments.
* **Combination layer**: the clause set is exactly all $\binom{39}{37}=741$
  37-subsets as positive clauses over the certified $q$ variables. Soundness:
  every false-set of size $\ge 37$ contains one of them (781 cases enumerated).
  Completeness: each 37-subset misses exactly 2 positions. Boundary propagation:
  for all $\binom{39}{3}=9{,}139$ triples (36 false, 3 free) the clause indexed
  by the complement of each pair is unit on the third position, so all three are
  forced by unit propagation — the same inference the certified counter performs
  at the bound, with zero auxiliary variables.
* **Prefix identity**: every new formula starts with the exact certified parent
  `row + 47 units` (sha256 `56a1b08f…6ef7e`) and with the certified positive /
  negative placement bases, asserted clause by clause. No source CNF is weakened
  and no placement, cap or lex leader is introduced.

## 3. Matched measurements (`experiments.json`, `logs/`)

All runs: same binary `.ultramath/smx2gikpr/m7/bin/kissat`, sha256
`b77de62f…4097f` (Kissat 4.0.4), flags `-s --unsat --factor=false` plus the
stated caps. `--conflicts=10022722` is a deterministic budget just above the
baseline's learned-clause count, so a run that finishes inside it is strictly
better in conflicts; wall caps are stated per run.

| formula (positive branch) | total vars | layer clauses | verdict | conflicts | DRAT bytes | solver user s (CPU%) | drat-trim user s |
|---|---|---|---|---|---|---|---|
| certified full-D | 19,254 | 2,820 | UNSAT | 9,711,181 | 845,474,009 | 319.04 (84 %) | 240.21 |
| compact counter | 18,003 | 540 | UNSAT | 9,275,235 | 813,190,964* | 356.16 (45 %) | — |
| combination (GAC) | 17,886 | 858 | UNKNOWN | >10,022,723 | — | 323.80 (93 %) | — |
| **portfolio** | 18,003 | 1,281 | **UNSAT** | **8,892,084** | **768,673,216** | **288.57 (99 %)** | **209.90** |

\*size measured on the retained file before it was deleted; the run finished at
9,275,235 conflicts under a heavier-contended 45 % CPU share.

Wall times as measured (they move with contention, which is why the claims above
use conflicts, bytes and CPU seconds): solver 376 s / 792 s / 348 s / 292 s and
drat-trim 323 s / 216 s for certified / compact / combination / portfolio.
The combination run is listed as UNKNOWN because it reached the conflict budget
(10,022,723 reported) without refuting, so nothing is inferred from it.

**Why the comparison is matched.** The re-run of the certified full-D formula
reproduced the accepted proof *identically*: 845,474,009 bytes, sha256
`445500bd…aac2dd` — the certified identity — and drat-trim reproduced the
recorded core exactly (7,302 of 172,256 clauses, 3,245,821 of 10,022,721 lemmas,
157,127,015 resolution steps, `s VERIFIED`). So the baseline number in the table
is the certified number, not a differently-configured run; only the CPU shares
differ, and every claim above is stated in conflicts, bytes and CPU seconds
rather than wall time.

Residuals, all UNKNOWN (no verdict; caps stated):

| formula | clauses | verdict | conflicts | cap |
|---|---|---|---|---|
| compact `plain` (parent+D) | 169,926 | UNKNOWN | 9,652,937 | 600 s wall |
| compact `neg` (parent+¬P+D) | 169,927 | UNKNOWN | 10,022,722 | conflict budget |
| portfolio `plain` | 170,667 | UNKNOWN | 10,022,723 | conflict budget |
| portfolio `neg` | 170,668 | UNKNOWN | 10,022,723 | conflict budget |

For reference the certified record already has the full-D `plain` and full-D
`neg` formulas UNKNOWN at 600 s. Nothing here is a retry of the same formula at a
larger budget: every row is a different CNF with a different identity.

## 4. Leading structural lesson

* The compact 3-track counter alone is **not** a win in time (423 counter clauses
  instead of 2,703 and 117 auxiliary variables instead of 1,368, i.e. −84 % of the
  counter: −4.5 % conflicts but +11.6 % CPU). Its reverse clauses only reach the
  bound by search.
* The propagation-complete, auxiliary-free combination encoding is **worse** than
  the certified counter on conflicts (>10.02 M vs 9.71 M) even though it performs
  the boundary inference in unit propagation. Long 37-literal clauses are a bad
  trade here.
* What pays is **both at once**: the short exact counter *and* the redundant
  long clauses over the same $q$. The redundancy supplies the boundary inference
  ("36 false ⇒ the remaining three union witnesses are true") while the short
  clauses keep the per-conflict cost low; the combination alone loses on clause
  size, the counter alone loses on propagation. This is a reusable pattern for
  other cardinality layers in the K58 encodings, and it is the only variant that
  improves conflicts, proof size, solver CPU and checker CPU simultaneously.

## 5. Reproduction

```sh
cd .ultramath/smx51s2by/m3
python3 build_compact.py        # rebuilds parent + certified full-D (SHAs asserted)
                                # and emits compact / combo / portfolio formulas
python3 semantics_compact.py    # OR layer, counter DPLL/case analysis, Kissat pairs
python3 check_combo.py          # combination layer + portfolio layer semantics
python3 collect_results.py      # rebuilds experiments.json from logs/
bash replay.sh --replay         # gunzip retained certificate and drat-trim it
```

Retained: `out/*.cnf` (all formulas), `proofs/case1500-pos-portfolio-ge3.drat.gz`
(459,745,648 bytes, sha256 `7f8f8487…7a4428`, gunzips to the verified
768,673,216-byte proof with sha256 `9add8a1e…28c2dd`), `logs/` (receipts, solver
and checker logs with timings), `build-compact-manifest.json`,
`semantics-compact.json`, `semantics-combo.json`, `experiments.json`.

## 6. Scope

The positive branch was already certified; the smaller certificate is an
optimization, not a new exclusion. Case 1500 and every other hard parent remain
open. No global 58-bound, cover, Lemma L or Ramsey claim is made. All four
residual runs are UNKNOWN and confer no information in either direction.

## 7. Limitation recorded, not hidden

Replaying the portfolio certificate under the *addition-only RUP* flag set used
for parent exclusions (`drat-trim -p -U -W -I`) was attempted twice and both
attempts were killed by the kernel for memory (`SIGKILL`, 17.68 s CPU) on this
shared 15 GB VM, which is currently also running other members' solvers. That is
a resource limit, not a refutation of the certificate and not a verdict: the
standard backward-checking replay of the same file is `s VERIFIED` with 0 RAT
lemmas in core (`logs/portfolio-pos.drat-trim.log`,
`logs/replay-portfolio-pos.drat-trim.log`), which is the same checker and the
same standard as the accepted case-1500 positive-branch certificate. The strict
flag set is only needed for the direct-target RUP admission route used for the
six parent exclusions; nothing here claims a parent exclusion.
