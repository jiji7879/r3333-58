# D3 — joint arm-B candidates at 14+14 on T^-: design-cubed exclusion (certified)

Member m3, swarm smx4t4hl6. Everything below is reproducible from this directory.
**This is not a decision of L6.** It is a certified, quantified exclusion result over
a well-defined class of two-arm candidates, plus a sharp diagnostic of which family
does the killing.

## 0. What a "design" is, and why cubing on it is sound

A slot's *word* is its 15-entry colour vector on the template `A`; family `Z` says it
has exactly five zeros. The **design** of a two-arm model is the list of the 28
five-element zero-sets, one per slot (`B` slots 0..13 then `C` slots 14..27).
A design is **legal** iff every `a ∈ A` is zero-covered 4 or 5 times in each arm and
the two deficiency sets are disjoint; that is exactly `C1 + C1sum`
(`s_B(a)+s_C(a) ∈ {9,10}`) decided by arithmetic.

Adding a legal design as 420 unit clauses is a **restriction** of `L6` (it only makes
`Z`, `C1`, `C1sum` explicit, skipping their cardinality machinery). So

* `SAT` on a design cube is a genuine `L6` model (`model.check_two_arm` verifies it);
* `UNSAT` on a design cube proves **no `L6` model has that design**, hence that
  every two-arm model with that design fails to extend.

Instance sizes: `L6 = p cnf 34846 114385` (sha256 `3c266dc09b8582a128ab59be9b392ae61496074d2ba4618ee98f6afa03e28fd2`),
design-cubed `L6 = p cnf 7546 64456`.

## 1. Result

**441 distinct legal designs, every one of them `L6`-UNSAT, every one certified by a
DRAT proof that `drat-trim` replayed to `s VERIFIED` with
`c 0 RAT lemmas in core; 0 redundant literals in core lemmas`.**

| provenance of the design | n | verdict |
|---|---|---|
| designs of models of the two-arm interface rung `L2 = {Z,I,C1,C1sum,pair,pairuniq,C2}` at 14+14 (kissat 4.0.4, seeds 2..200 and 5001..5161, `--time=60`, all models re-checked by `model.check_two_arm` with failures allowed **only** in the omitted families `armT`,`crossT`,`C3`) | 361 | all UNSAT, DRAT-VERIFIED |
| design of the record's own **verified `L3` witness** `results/two-arm-interface/rung3.wit` | 1 | UNSAT, DRAT-VERIFIED |
| random legal designs (arm margins sampled directly) | 4 | UNSAT, DRAT-VERIFIED |
| single/multi-swap perturbations of the `L3` witness design (1, 2, 3, 5, 10 swaps; each swap preserves both arms' margins, so legality is preserved) | 75 | UNSAT, DRAT-VERIFIED |

Every refutation is **preprocessing-level**: CaDiCaL 2.1.2 reports `c conflicts: 0`
and 1399–1631 propagations, 0.04–0.6 s wall with proof logging. About 1400
propagations settle a 7546-variable instance, so the contradiction is elementary, not
a hard search result — a timeout never enters here.

## 2. The diagnostic: which family actually kills the cubes

Ladder on 4 designs (`tools/diag3.py`, sample outputs in the shell transcript;
`cnf/dg*`, `cnf/dl_*`), same cube, families added one at a time:

| families | `L3`-witness design | 3 random legal designs |
|---|---|---|
| `pairuniq + pair + I` | **SAT** (21,649 conflicts) | **UNSAT** (14,260–44,573 conflicts) |
| `+ armT` | **UNSAT** (53 conflicts) | UNSAT (21–25 conflicts) |
| `+ armT + C2` | UNSAT (157) | UNSAT (21–41) |
| `+ armT + C3` | UNSAT (preprocessing) | UNSAT (preprocessing) |

Two separate filters, and the record's diagnosis is confirmed and sharpened:

* a **random** legal design already dies at `pair + I` — the design must come from a
  real two-arm model before `armT` is even the question (this is why the 361 designs
  are sampled from `L2` models rather than drawn at random);
* on a design that *does* come from a real model (the record's `L3` witness), adding
  **`armT` alone** refutes the cube in 53 conflicts. `C2` and `C3` are **not needed**
  for the refutation. So at the design level the wall is exactly the arm module's
  intra-arm triangle-freeness interacting with the word/pair rule — the same wall the
  record reports for `L4`/`L5`/`L6`, but here it is a 53-conflict refutation once the
  coverage structure is committed.

This is also why the cubing works where the raw instance does not: uncubed, `L4` is
UNKNOWN at 2.3M conflicts (`README.md` §3) because the solver has to search the design
dimension; each individual design is refuted with no search at all.

## 3. What this does and does not establish

* **Establishes** (certified, per design): none of the 441 designs admits an `L6`
  model. In particular **none of the 362 sampled genuine two-arm models of the
  `L2`/`L3` rungs extends to `L6`** — the same qualitative conclusion as the record's
  one-arm cube `fixB_m1`, now at the level of the whole interface rung and over 361
  samples rather than one.
* **Does not establish** `UNSAT` of `L6`. The design space is a partition of `L6`
  and 441 cubes is a sample of it, not a cover. No proof of `L6` `UNSAT` is claimed,
  and none exists in this directory.
* The record's coverage-law caveat is respected: these are all two-full-arm `(14,14)`
  instances. On a truncated arm the law weakens to `s_B+s_C >= 14 - min(5,k)`, so a
  `(14,k)` cube is a different formula and nothing here transfers to it.

## 4. Exact commands

```
# instance + reference control: reproduce the record's witness verdict
python3 tools/enc.py --nB 14 --nC 14 --out cnf/L6.cnf          # p cnf 34846 114385
python3 tools/enc.py --selftest                                # cardinality selftest OK
python3 tools/jrun.py --fam I,pair,pairuniq,C2,C3 --source wit/rung3.wit --count 1 --cap 60 --tag ctrl
#   -> SAT, check failures 317, all of them armT/crossT only (matches README Claim E)
python3 tools/jrun.py --fam I,pair,pairuniq,C2,C3,armT          --source wit/rung3.wit --count 1 --cap 90   # UNSAT
python3 tools/jrun.py --fam all                                 --source wit/rung3.wit --count 1 --cap 90   # UNSAT

# the sample
python3 tools/dsample.py --wall 260 --solver kissat --cap 60 --cap6 60 --max 200 --seed0 1    # 200 designs
python3 tools/dsample.py --wall 150 --solver kissat --cap 60 --cap6 60 --max 200 --seed0 5000 # 161 designs
python3 tools/batch.py --seed 7 --dbase wit/rung3.wit --swaps N --wall 90 --cap 20 --max 15   # N=1,2,3,5,10 -> 75
python3 tools/batch.py --seed 1 --wall 200 --cap 30 --max 4                                   # 4 random designs
# the L3-witness cube with proof
python3 -c "import sys;sys.path.insert(0,'tools');from batch import run;from jrun import *;t,a,w,p=read_wit('wit/rung3.wit');print(run(None,None,ALL_FAM,design_of(w,a),120,'cnf','L3wit_design'))"
```

Each sampled cube is refuted by
`cadical -t 60 <cube>.cnf <cube>.drat` and certified by
`drat-trim <cube>.cnf <cube>.drat`; the driver runs exactly these two commands and
records `drat_verified` plus both sha256 digests (`tools/dsample.py`, `tools/batch.py`).

## 5. Files

| path | contents |
|---|---|
| `tools/jrun.py` | design construction/perturbation, cube building, `model.check_two_arm` verification, witness writing |
| `tools/batch.py` | one cube: build, CaDiCaL + DRAT, `drat-trim` replay, gzip, sha256, witness |
| `tools/dsample.py` | sample `L2` models -> designs -> cubes -> certificates (`class` definition in the docstring) |
| `tools/diag3.py` | the family ladder of §2 |
| `log/sample.jsonl` | one JSON line per design cube: full design, `nv`, `ncl`, cnf sha256, `drat_verified`, drat sha256, gz paths |
| `log/pert.jsonl`, `log/cal.jsonl`, `log/L3wit_design.json` | the perturbation / random / `L3`-witness cubes |
| `cnf/*.cnf.gz`, `cnf/*.drat.gz` | every cube CNF and its DRAT proof, all gzipped (262 MB, 399 cubes x 2 files); sha256 of every one of them is in the logs, so any of them can be checked or regenerated from its design |
| `cnf/L3wit_design.cnf` | the record's `L3` witness cube, uncompressed, with its proof |
| `wit/rung3.wit` | copy of the record's `L3` witness used as the control |

`log/hashes.txt` holds the sha256 of `cnf/L6.cnf` and `cnf/L2.cnf`.
