# Reproduction entry points

The full corrected admissibility and symmetry report is below. Independent
forward replays for all six normalized parent archives are in
`logs/coordinator/`; `replay/summary.json` records their exact identities.

```sh
# Audit the independent receipts and exact archive identities
python3 results/k58-forward-rup-verification-2026-12-01/verify.py

# Replay fresh drat-trim forward checks on all six targets
python3 results/k58-forward-rup-verification-2026-12-01/verify.py --replay
```

Default mode validates the existing receipts; `--replay` re-runs every
check (substantial CPU cost, not a speed benchmark). `-f -U` is used for the
**file-wide RUP-only** claim; `-p -U` alone says nothing about non-core
lemmas. The "optimized proofs are not supported for forward checking"
diagnostic is informational, not a failed verdict.

# d10 — Admissibility audit of the RUP-only (`-U`) admission standard

**Central result (unchanged): the campaign's admission invocation
`drat-trim CNF PROOF -p -U -W -I` enforces RUP only on lemmas that reach the
backward core. Lemmas outside the core are never tested, so a file carrying a
RAT-only step is reported `s VERIFIED ... 0 RAT lemmas in core`. The strict
standard is `-f -U` (forward: every lemma, in file order). All six
second-sender archives pass the strict standard, so their RUP-only property is
file-wide, not only core-wide.**

Correction from the first submission: the blanket claim "a clause over a
variable absent from the exact target is never RUP" is **false** and is
withdrawn. The correct, narrower statement is §2 below, together with its
concrete limit (a tautology on a fresh variable is RUP).

## 1. The gap, with a two-line witness

Files: `work/scratch/adm/Fa.cnf`, `Pa.drat`, `Pa_aux.drat`, `Pa_taut.drat`,
`Pa_aux2.drat`.

`Fa.cnf` = at-most-one + at-least-two of {1,2,3}, UNSAT and not
unit-refutable:

```
p cnf 3 6
-1 -2 0
-1 -3 0
-2 -3 0
1 2 0
1 3 0
2 3 0
```

`Pa.drat` = `1 0 / 2 0 / 0`, every step RUP. `Pa_aux.drat` prepends one lemma
`-4 5 0` over two variables that occur in no clause of `Fa.cnf`.

| invocation | verdict | note |
| --- | --- | --- |
| `Fa.cnf Pa.drat -p -U -W -I` | `s VERIFIED` | positive control |
| `Fa.cnf Pa.drat -f -U -W -I` | `s VERIFIED` | positive control, forward |
| `Fa.cnf Pa_aux.drat -p -U -W -I` | **`s VERIFIED`, `0 RAT lemmas in core`** | non-RUP lemma skipped (outside core) |
| `Fa.cnf Pa_aux.drat -f -U -W -I` | **`s NOT VERIFIED`**, `c RUP check failed`, `c failed at proof line 1` | strict check catches it |
| `Fa.cnf Pa_taut.drat -f -U -I` | `s VERIFIED` | **limit of the claim**: `4 -4 0` is RUP |
| `Fa.cnf Pa_taut.drat -f -U -W -I` | rejected | `-W` fails it as a *tautology warning*, a different mechanism |
| `Fa.cnf Pa_aux2.drat -f -U -I` | `s NOT VERIFIED` | two fresh counter links `-4 5 0`, `-5 4 0` |

## 2. The corrected fresh-variable claim

**Proposition.** Let `F` be a clause set, `v` a variable occurring in no clause
of `F`, `l` a literal on `v`, and `C` a **non-tautological** clause containing
`l`. If `C` is RUP with respect to `F`, then `C \ {l}` is RUP with respect to
`F`.

*Why.* The RUP test propagates `F` under the negation of `C`, which assigns `¬l`
and the negations of the other literals. No clause of `F` mentions `v`, so no
clause inspection or propagation can use the value of `v`; every clause that
becomes unit or falsified does so because of the other assignments. A conflict
therefore arises from the other literals alone, which is exactly RUP of
`C \ {l}`. ∎

Consequences, stated in their correct scope:

* A fresh-variable clause is RUP only if its fresh literals are **droppable**,
  so RUP can never *introduce* a genuinely new variable-dependent clause.
* **Tautologies are the counterexample to any absolute phrasing**: `4 -4 0`
  contains a literal on a fresh variable and is RUP (assuming `4` and `¬4`
  conflicts immediately); it carries no information, and `-W` rejects it as a
  tautology warning rather than as a RUP failure.
* The clauses a sequential counter or totalizer actually emits are the counter
  links `-s s'` with **both** variables fresh and neither droppable. Those are
  not RUP; `Pa_aux.drat` and `Pa_aux2.drat` are direct witnesses under `-f -U`.
* Therefore an **auxiliary-variable re-encoding or fresh-variable elimination
  cannot contribute its counter clauses to a certificate for the exact
  `row + 47 units` target**. It remains a legitimate search aid and a
  legitimate positive-control benchmark; an admitted exclusion still requires
  the refutation re-derived on the original CNF. This is a claim about those
  clauses, **not** a blanket rule that every auxiliary clause needs RAT.
* Admissible additions are the resolution consequences of the exact target:
  BVE resolvents, unit consequences, subsumption, and vivification
  (strengthened clause = one RUP step).

Methodological recommendation in the same narrow scope: use `-f -U` (or an
explicit per-clause RUP check of every addition) for any **file-level** "RUP
only / no RAT" claim; `-p -U` certifies the extracted core only. Ordinary DRAT
verification without `-U` remains admissible as a soundness check — it is just
a weaker statement about the proof.

## 3. Positive audit: the six certified archives under the strict standard

Forward `-f -U -W -I` on the exact `row.cnf + 47 case units` targets rebuilt
from `results/k58-six-parent-exclusions-2026-12-01/certified-targets/`.
Per-case logs retained (not only timings):
`logs/strict-forward-case{1044,1047,1189,1198,1281,1285}.log` and
`logs/strict-forward-summary.txt`.

| case | normalized raw bytes | backward `-p -U` (campaign) | strict forward `-f -U -W -I` | verdict |
| --- | ---: | ---: | ---: | --- |
| 1044 | 28,020,798 | 23.45 s | 140.54 s | `s VERIFIED`, `0 RAT lemmas in core` |
| 1047 | 26,493,174 | 29.97 s | 137.02 s | `s VERIFIED`, `0 RAT lemmas in core` |
| 1189 | 28,088,646 | 33.19 s | 222.65 s | `s VERIFIED`, `0 RAT lemmas in core` |
| 1198 | 8,696,977 | 7.22 s | 35.44 s | `s VERIFIED`, `0 RAT lemmas in core` |
| 1281 | 20,997,926 | 17.95 s | 105.19 s | `s VERIFIED`, `0 RAT lemmas in core` |
| 1285 | 24,243,090 | 24.90 s | 154.35 s | `s VERIFIED`, `0 RAT lemmas in core` |

**Wall-time caveat:** the strict-forward runs were executed two at a time on a
4-core shared VM, so their walls are contention-inflated upper bounds; the
backward walls are the campaign's own coordinator figures, not measured here.
Repeat runs of the same archive varied (1198: 24.5 s solo, 26.5 s, 35.4 s,
40.2 s under different contention), so the ratio "3–9×" is an order of
magnitude, not a matched measurement. The stable fact is the verdict: all six
are RUP-only **file-wide**, stronger than the recorded core-level statement.

## 4. Symmetry negative on the row (corrected presentation)

Scripts `work/wl_row.py`, `work/wl_nonunit.py`; logs `logs/wl-full-row.log`,
`logs/wl-nonunit-row.log`. The `edge_of(guardvar)` crash in the first version
was a **diagnostics-only** bug: guard variables are block variables with ids
above `P = 4*C(58,2) = 6612`, so they are not edge ids. Fixed: the guard
diagnostics now label them as block variables.

* Full row (`row.cnf`, sign-labelled incidence graph): **discrete** — 187,186
  stable colours on 187,186 nodes, stable at round 17; all 17,847 variable
  nodes sit in singleton classes. Hence `Aut(row.cnf) = 1`.
* Non-unit part alone: **NOT discrete** — 151,058 classes over 186,873 nodes.
  It is *not* claimed discrete. What matters is narrower and does hold: **all
  43 case-pin variables `var(17,y,1)` lie in singleton classes** (43 of 43).
* Consequence, correctly scoped: a clause-set isomorphism between two exact
  parent targets must restrict to an automorphism of the non-unit part (it
  preserves clause size), fixes every case-pin literal by those singleton
  classes, and therefore forces the two 47-unit sets to be equal. So distinct
  parents are pairwise non-isomorphic and no symmetry transport exists. This
  is an isomorphism-level statement only.

## 5. Scope

No new exclusion, no counter change, no cover change, no row or Lean claim.
This is a standard-and-tooling result plus one upgrade of an existing claim:
the campaign's admission flags do not support a file-level "RUP only" reading,
the strict forward standard does, and the six accepted certificates meet it.
