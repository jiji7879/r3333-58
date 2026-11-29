# d2 layer-robustness-and-admission (m4) — verified report

Archive: `attachments/there-s-this-paper-pajj/k58-nested-solver-2.zip`,
`sha256 57e586f11489ce60676460c0cd6c5aa0751fc7a638e4af68fe9d91d2690752ed`, 53,275,262 bytes (checked).
Interpreter: pinned `.scratch/k58/.venv/bin/python` = 3.12.14, pysat 1.9.dev22 (glucose3 present).
Sources read from `.scratch/arch/k58-solver/` (extracted, never modified). Controls in `.scratch/lab/`,
inputs/outputs in `.scratch/lab/t/` with receipts `*.caps.json`, `*.symmetry.json`.
Native work: a few seconds of process time per command; no solver campaign, no full row.

## 0. Novelty of the artifacts
`root_caps.py` and `twin_symmetry.py` are **absent** from `k58-nested-solver.zip` (2fba…) and present in `-2`.
`k52cc.py` 24895→28832 B, `palette_cc.py` 17095→17201 B, `NESTED_CC.md` 2788→5500 B. Both layers are new.
CLI: `k58.sh` dispatches `nested caps` → `root_caps.py` and `nested symmetry` → `twin_symmetry.py`
(`k58.sh` lines 160–165, after the `PYTHONPATH=nested-cc:nested-cc/frozen` export); `nested status` is a
`k52cc.py` subparser (line 267). Verified end to end: in a scratch copy of the bundle with `$PWD/.venv`
pointing at the pinned venv, `./k58.sh nested caps --help` and `./k58.sh nested symmetry --help` both
resolve to the new scripts. Both subcommands inherit `need_venv` (`k58.sh` line 45), i.e. they require a
`setup`-created `.venv` even though they only use pysat; neither touch `bin/kissat` or the ledger.
The `root_caps.py` docstring states the argument as "two vertices of S cannot be joined in colour d
(triangle through p) or colour i (triangle through r)" — i.e. it presupposes those triangle clauses, and
nothing in the code checks that they are present (§1).

## 1. What `root_caps.py` actually checks
`caps()` (lines 29–56) demands exactly one thing of the input: `lit(0,x,c)` is a positive unit for every
`x` in profile block `c`. It never looks for ALO, AMO, functional or **triangle** clauses, and never checks
that the file is a total 4-colouring of K58 at all.

H1 = `t/H1_rootpins.cnf`: `p cnf 6612 57`, the 57 root-row pins and nothing else.
→ **accepted**, rc 0, `caps=684`, `clauses_added=64296`, `auxiliary_interval=[6613,37392]`,
input sha `8b21e743…`, output sha `1bfe65d0…` (`t/H1_capped.cnf.caps.json`).
The caps do not follow from H1. Witness A = the 57 pins true, `col(16,x,0)` true for x=17..22, **every other variable false**
(so a negative literal of an unset variable is true). A satisfies all 57 clauses of H1 and falsifies
**exactly 12** of the 64296 added clauses, all of them the "literal ⇒ counter" clauses of the two caps that
contain those literals:

```
[-3169,14713] [-3173,14714] [-3177,14723] [-3181,14728] [-3185,14733] [-3189,14738]
[-3169,15253] [-3173,15793] [-3177,16333] [-3181,16873] [-3185,17413] [-3189,17953]
```
(3169 = `col(16,17,0)`; the six are the in-A literals of S(16,d=0,R_1) for p=16 and again for p=17.)
So H1 ∧ ¬C holds for each of the 12 under the single model A (glucose3: `H1 + [¬v : v ∈ C]` SAT for the
whole set at once). Hence `added ⊄ Cn(H1)`; and the constraint (p=16, d=0, i∈R_1) has **6 of its 13**
literals true under A against bound 5. So this is a missing *precondition* check, not a flaw in the
R(3,3)=6 cap argument.

*Correction (first submission had this wrong):* the earlier figure "64296/64296" came from testing
"satisfied" as `∃ v ∈ C : v ∈ A` with `A` the set of true **positive** literals, which counts a negative
literal `-v` of an unset variable as false when it is in fact true. Recomputed with the correct predicate —
`v` true iff (`v > 0` and `v ∈ A`) or (`v < 0` and `-v ∉ A`) — the count is 12, agreeing with the judge's
independent count. The consequence failure is unaffected (12 non-consequences are enough); the first added
clause in emission order, `[-285, 6613]`, is in fact **satisfied** by A through `-6613`, so it is not one
of the witnesses.

This matters for the documented `--cnf FILE` path (`NESTED_CC.md`: "Square, colour and paired-arm parents
can be run by exporting their CNF and passing `--cnf FILE`"): such a file is admitted iff it pins the row's
root row in the host numbering. Nothing else is verified.

## 2. Guard table (all runs recorded in `t/*.json` / `t/*.cnf`)
| input | verdict |
|---|---|
| H5: one root pin negated | **reject** rc 1 `ValueError: input does not pin this row's root classes` |
| H4: `[lit(0,16,0)]` and `[-lit(0,16,0)]` both units | **accept**, caps 684. Contradiction undetected; harmless (⊥ implies the caps), but the guard tests "present positively", not "consistent" |
| H3: honest header `nv=20000` with a pre-existing aux var 19999 | **accept**, aux `[20001,50780]` → new vars strictly above declared nv. `read_dimacs` rejects literals > nv, so a mis-declared header cannot be mis-allocated; the pin check itself forces `nv ≥ 6612` = max physical literal, so caps are never written over variables the input does not declare |
| H6: `host(58)` ALO+AMO+triangle (135 308 clauses) + the row's real 313 pins, nv 6612 | **accept**, `caps=681`, `clauses_added=58243`, aux `[6613,34202]` = **27590** aux vars |
| H2: 6 extra positive units inside S(16, d=0, R_1) ⇒ `bound=-1` | **accept**, receipt wrong, see 2a |

H6 independently reproduces the previously verified 681 / 58243 / 27590 from an input with **no** pentagon
cuts, **no** colour pivot and **no** prior caps. The cap layer is a function of (unit set, header nv) alone.
(681 = 684 − 3: the p=16, d=1, i∈{0,2,3} cases where bound=0 and every free literal is pinned false are skipped.)

### 2a. Receipt inconsistency on the `bound < 0` path (verified)
`caps()` returns `[[]], top, count` (line 49). On H2 it had already accumulated `count=180`, `top=14712`.
Emitted file `t/H2_bound_neg.capped.cnf`: `p cnf 14712 64` = 57 pins + **one empty clause** (64 clauses).
Receipt: `caps=180`, `clauses_added=1`, `auxiliary_interval=[6613,14712]`.
Logical content is right (input+caps is UNSAT), but in this path `.caps.json` **overstates the cap count** and
reports an aux interval containing no variable of the emitted file. Do not read `caps`/`auxiliary_interval`
from a receipt as a description of the output without cross-checking `clauses_added` and the header.

## 3. What `twin_symmetry.py` checks
Reproduced on H6 — groups `[17..29]`(13), `[35..43]`(9), `[49..57]`(9), keys `[1..15]`,
`clauses_added = 6020`, `edge_only_clauses_checked = 135308` — exactly the (13,9,9) / 15 keys / ~6020 of
`NESTED_CC.md`; and identical on `H6_host_pins.capped.cnf` (caps first, as documented): same groups,
`clauses_added 6020`, aux `[34203,34594]`, `edge_only_clauses_checked 135488` (= 135308 + the 180
physical-only cap clauses).

* The edge-only guard **does** fire: adding the non-unit physical clause `[col(1,17,3) ∨ col(1,18,0)]` gives
  rc 1, `ValueError: input is not symmetric under swapping vertices 17 and 18`.
* It is a **literal-id range filter**, not a semantic test: the *same* clause with one auxiliary literal
  added, `[6613, col(1,17,3), col(1,18,0)]`, is **accepted** and 6020 lex clauses are emitted.
* Twin detection uses unit clauses only (`abs(c[0]) <= physical`). A **unit** that breaks a swap therefore
  never fails the check — it shrinks the group: adding unit `[col(1,17,3)]` drops 17 from group 0 (12
  vertices, 5805 clauses) and the 17↔18 swap is no longer claimed. Correct, but the checker's coverage is
  exactly the swaps its own pin-based grouping chose; it cannot question that choice.
* Silent no-ops: `--keys 0` → rc 0, 0 clauses; H1 (57 root pins only) → 4 groups (15,14,14,14), `keys=[]`
  → 0 clauses added, output = input modulo canonicalisation. No warning.
* `--keys 999` → 26 keys (57 − 31 group members), 10640 clauses. Default 15.
* Both tools refuse an existing `--out` (rc 1, `output already exists`); the symmetry output is a full
  rewrite (comments dropped, clauses re-serialised), not a byte-prefix extension.

## 4. A concrete uplift failure caused only by aux clauses
`t/C2_amo_aux.cnf`: `p cnf 6614`, 11888 clauses = ALO+AMO on all 1653 edges (a functional edge colouring)
+ the row's real 313 pins + `[6613] [−6613 ∨ col(1,17,3)] [6614] [−6614 ∨ col(1,18,0)]`.
* glucose3 on the input: **SAT**.
* `twin_symmetry.py --keys 1`: rc 0, same (13,9,9) groups, 168 lex clauses, `edge_only_clauses_checked 11884`.
* glucose3 on the output: **UNSAT**.

So `UNSAT(output)` does **not** imply `UNSAT(input)` once an aux-variable layer breaks the twin symmetry.
The tool has no guard for this; the only warning is the `scope` field and docstring lines 19–24. I omitted
triangle clauses deliberately: the mechanism is entirely in the aux clauses, and the full physical layer
**is** checked and passes on H6.

## 5. But `caps` then `symmetry` is sound — with the right notion of invariance
The cap **clause set** is literally **not** invariant. Over the 28 twin swaps, **74783** of 58243 cap-clause
images are not in the cap clause set; every failure involves an aux literal (**0** of the 270 physical-only
cap clauses fails). A clause-set-invariance checker would reject the caps layer.

The cap **relation family** is invariant:
1. Recomputed the `(p,d,i) → (frozenset(free lits), bound)` family exactly as `root_caps.py` lines 40–55
   gives 681 entries; for each of the 28 swaps, mapping `p ↦ σ(p)` and each literal by the edge relabelling,
   **0/681 mismatches**, and the 313-pin set is swap-invariant (28/28).
   (A first version of this test permuted literal ids instead of vertices and reported 24 false mismatches;
   corrected, the result is 0. Recorded because the wrong version is easy to reproduce.)
2. The installed encoder is faithful: exhaustive over all 2^n assignments for (n,b) = (5,0),(5,1),(6,2),
   (7,1),(7,3),(9,4) and 400 random assignments at the real cap shape (n=13, b=5) — **0 mismatches** between
   "seqcounter encoding satisfiable under the assignment" and "≤ b true".

Hence the projection of the cap layer onto physical variables is exactly the at-most relation, which is
σ-invariant, so every twin swap lifts to an automorphism of (input + caps) by re-deriving the counter aux.
Therefore a symmetry-broken UNSAT of the caps-layered formula **does** lift to the caps-layered formula —
**conditional on the input row's own remaining aux layers (sending thresholds, support tables, pivot) being
σ-invariant as relations**. That is the doc's assertion; the tool cannot check it and I did not verify it,
so that step remains an unverified hypothesis, not a fact.

## 6. What these controls license, precisely
* Certifiable now: `UNSAT(capped + lex) ⇒ UNSAT(capped)` for the caps layer specifically (§5, given §5's
  hypothesis for the other layers); `UNSAT(capped) ⇒ UNSAT(parent + caps)`; caps are implied by the
  R(3,3)=6 cap theorem whenever the input is a total 4-colouring of K58 with the row's root row pinned.
* **Not** licensed: that the symmetry-broken run refutes the row itself; that caps added to `--cnf FILE`
  follow from FILE (§1); that any aux layer is twin-symmetric because the tool accepted the file (§3, §4).
* Explicitly missing: a DRAT derivation of the caps (the receipt says so); a twin-invariance certificate for
  any aux layer; any guard on ALO/AMO/triangle presence; a warning when symmetry adds 0 clauses.
* Preserved corrections: a fully pinned five-neighbour set at p=16, d=1 has an *empty free literal set*, not
  the empty logical set (visible here as the 3 skipped caps); an OPEN/queue state is not a refutation.

## 7. How the caps/symmetry layers attach to the run path (source-verified)
* `k52cc.py` `wall_row_input()` (lines 115–136) **regenerates** the frozen row and refuses `--row` together
  with `--cnf/--archive/--case`; `check_wall_row()` on `resume`/`verify` re-derives
  `digest(row_formula(row, tier))` and requires it to equal the stored `parent_sha256`. So a `--row` run can
  never be told to use a capped or symmetry-broken file.
* A layered file therefore enters only through `--cnf FILE` (`input_from()`, line 157ff) and its provenance is
  `{"kind": "dimacs", "source_sha256": …}` from `external_formula()`. `check_wall_row()` returns `None` for a
  non-`wall-row` source, so `resume`/`verify` never rebind it to the row. The run is a statement about that
  file, exactly as `NESTED_CC.md` says; relating it back to row 00457a253b04 is a separate argument, and the
  caps receipt's `scope` string is the only place that argument is even mentioned.
* `external_formula()` canonicalises (header re-rendered, comments dropped, clauses re-serialised) and then
  solves the canonical bytes while recording the raw-file sha. `root_caps.py` and `twin_symmetry.py` already
  emit exactly that canonical form, so for their outputs the recorded sha describes the bytes actually solved.
* Consequence: "capped UNSAT" and "row UNSAT" are joined only by the cap theorem plus the pin precondition
  check of §1; "caps+lex UNSAT" and "caps UNSAT" only by §5's relational invariance; and neither is joined to
  the original wall ledger by any receipt in this archive.
