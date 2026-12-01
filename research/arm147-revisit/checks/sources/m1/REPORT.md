# m1 / d2 — the deficiency-profile orbit route on the `U` template: complete census, complete case split, measured as infeasible per class

**Status: no decision of `(14,7)+XT`. Certified sub-result: the profile split is complete with
327 classes on `U` (1527 on `T`), every class is a *complete* sub-case, all pins are calibrated
against the 12 verified witnesses, and the pilot measurement is that a pinned class costs the same
as the full instance (UNKNOWN at 180–300 s). Zero classes closed. The exact gap is quantified in §7.**

Everything below was computed by my own code in this directory (`aut.py`, `dpin.py`), on top of a
verbatim copy of the coordinator's `enc.py` (no source change).

---

## 1. Baseline reproduced, coordinator hash verified myself

* My copy of `enc.py` with the coordinator's defaults on the **T** template, `--slots 14,7`, gives
  `N=21`, `vars=8993`, `clauses=33597` — byte-size and header identical to the recorded baseline
  `p cnf 8993 33597`, family by family: `(1)` 6405, `(2)` 2205, `(3)` 2775, `(4)` 11130,
  `(T)` 1197, `(XT)` 2793, `(E5)` 3507, `(E6)` 3585. Sum 33597. ✔
* `sha256sum` of `.ultramath/smwrmwgf7/m4/cnf/A_T_14_7.cnf`
  = `6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d`, i.e. **the coordinator's
  hash is confirmed by me**, not taken on trust.
* Template file hashed: `k15_template_Uminus_aut10_m4.col`
  = `ca76faa3e3ac97015826081333f885876cc613fcf1d7313e01f40c8b9cdae8fb`.

## 2. Exact automorphism groups (`aut.py`, exhaustive backtracking with colour-degree refinement)

A permutation of the 15 template vertices is admissible iff it preserves all three edge colours
(the encoder's clauses use colour *labels*, so label permutations are **not** automorphisms of the
instance).

| template | order | element orders | cycle types on 15 points |
| --- | ---: | --- | --- |
| `Tminus` | **2** | 1×1, 1×2 | `1^15`, `1^3 2^6` |
| `Uminus` | **10** | 1×1, 5×2, 4×5 | `1^15`, `1^3 2^6` (×5), `5^3` (×4) |

`U` is therefore `D5 = C5 ⋊ C2` (4 elements of order 5, 5 involutions). This confirms the
coordinator's `T=2, U=10` independently and refutes the old section-9 figures 32/160.

## 3. The case split is complete — by arithmetic, not by assumption

Family `(1)` of the encoder gives exactly five `0`s per slot. So over the 15 columns of the 14-arm

    sum_{a in [15]} |N_0(a) cap B| = 14 * 5 = 70,

and family `(3)` gives `4 <= |N_0(a) cap B| <= 5` on a 14-arm. If `x` columns equal 4, then
`4x + 5(15-x) = 70`, i.e. **`x = 5`**. Hence

    D := { a in [15] : |N_0(a) cap B| = 4 }   always has |D| = 5,

and the `C(15,5) = 3003` sets `D` **partition the model set of the baseline instance**. Pinning `D`
is exactly `atmost(4)` on `a in D` (family `(3)` already gives `atleast 4`) and `atleast(5)` on
`a not in D` (family `(3)` gives `atmost 5`). No model is lost and none is added — this is a valid
complete cover, unlike a pinned sample.

## 4. Orbit census of the 3003 profiles

| template | orbits of 5-subsets | Burnside | orbit sizes | check |
| --- | ---: | ---: | --- | --- |
| `U` | **327** | 327.0 | 3×1, 48×5, 276×10 | 3 + 240 + 2760 = **3003** ✔ |
| `T` | **1527** | 1527.0 | 51×1, 1476×2 | 51 + 2952 = **3003** ✔ |

Burnside (coefficient of `x^5` in `prod (1+x^{len})` over the cycle type, averaged over the group)
and explicit orbit enumeration agree exactly, and the orbit sizes sum to 3003 — so the census is
exact, not a sample. Representative `D`s are in `orb_U.json` / `orb_T.json` (orbit reps + the full
generator list), the three rigid `U` profiles are `[0,4,6,11,12]`, `[1,2,5,13,14]`, `[3,7,8,9,10]`.

## 5. Calibration: the pins never exclude a real model

For each of the 12 verified witnesses (`wit/{T,U}minus_14,{1..6}.json`) I recomputed `D` from its
own 14-arm (all 12 give `|D| = 5` with column profile `[4,4,4,4,4,5,...]`), built the `D`-pinned
instance at that witness's own rung, pinned **all** its words, and solved: **SAT 12/12**, ~0.0 s
each. This is the over-constraint test: had the pins been off by one, the witness would have been
excluded. `dpin.py calib` reproduces it.

## 6. Measured cost of a pinned class — and a warning about the sort

All runs: kissat 4.0.4 (`.scratch/satcheck/bin/kissat`), one solver process at a time, cap stated;
`UNKNOWN (cap)` is a cap, never a verdict.

| instance | sort | extra (E1/E2/E3) | vars | clauses | result |
| --- | --- | --- | ---: | ---: | --- |
| `U` (14,6), `D=[1,2,5,11,14]` — **known SAT** | no | no | 8809 | 31796 | **SAT 22.7 s** |
| `U` (14,6), same `D`, same instance class | yes | no | 9079 | 36368 | UNKNOWN at 120 s |
| `U` (14,6), same `D` | yes | yes | 35635 | 89523 | UNKNOWN at 240 s |
| `U` (14,7), `D=[0,1,2,3,4]` (orbit size 10) | no | no | 9643 | 34887 | UNKNOWN at 300 s |
| `U` (14,7), `D=[0,4,6,11,12]` (rigid) | no | no | 9643 | 34887 | UNKNOWN at 180 s |
| `U` (14,7), `D=[1,2,5,13,14]` (rigid) | no | no | 9643 | 34887 | UNKNOWN at 180 s |
| `U` (14,7), `D=[3,7,8,9,10]` (rigid) | no | no | 9643 | 34887 | UNKNOWN at 180 s |

Two things follow, both measured with everything else fixed:

1. **The lex sort is harmful in the free-arm setting.** Row 1 vs row 2 is the same pins, same
   families, same solver: `SAT 22.7 s` becomes `UNKNOWN 120 s` when `sort=True` is added. m4's
   report found the opposite in its *pinned-arm* setting; both can be true, but the break must not
   be carried over to free-arm instances without re-measuring (posted as finding `f6`).
2. **Pinning `D` does not make a class cheaper.** The pinned `(14,7)` instances are the same
   difficulty as the unpinned baseline (UNKNOWN 600–1500 s there, UNKNOWN 180–300 s here on 4 of
   327 classes), for `+0` information about the arm: the pin constrains only 15 column sums, leaving
   all fourteen arm words free.

## 7. Exact verdict on direction d2 and the remaining gap

* The cover is **complete and certified**: 327 classes on `U` (1527 on `T`), disjoint, union = all
  models, mechanically generated by two cardinality families.
* **Closed classes: 0.** No class is UNSAT (no DRAT exists to replay) and none is SAT.
* Sampled classes: 4 of 327 on `U` (1 of the 276 size-10 orbits, 3 of 3 rigid orbits) at caps
  180–300 s; all UNKNOWN.
* Projected cost of the route as specified: `327 × (>= 300 s)` sequential solver time per template
  ≈ **27 h+ on `U` alone** (`1527 × 300 s ≈ 5.3 days` on `T`) with **no evidence that any class is
  decidable at that cap**, since the pinned instance is not measurably easier than the unpinned one.
  Therefore d2 as a route to a *decision* is not feasible; it is feasible only as a *partition*, and
  a partition of an undecided instance decides nothing.

**Not claimed.** Nothing here closes any case of the frozen 381, nothing here says anything about
`(14,7)+XT` SAT or UNSAT, no timeout is reported as a verdict, and the 4 sampled classes are a
pilot, not a cover.

## 8. Reproduce

```
cd .ultramath/smx4ztpw5/m1
python3 aut.py                     # §2, §4 (0.04 s)
python3 dpin.py calib              # §5, 12/12 SAT
python3 dpin.py p7 U 300 0         # §6 row 4
python3 dpin.py p7 U 180 "293;313;326"   # §6 rows 5-7 (the rigid orbits)
python3 dpin.py ctl U 1,2,5,11,14 240 1 1    # §6 row 3
python3 dpin.py ctl U 1,2,5,11,14 180 0 0    # §6 row 1
```
Kept artefacts: `cnf/ctl_U_1-2-5-11-14_e0s0.cnf` (SAT, sha256 `4551287d…d22e635`),
`cnf/ctl_U_1-2-5-11-14_e1s1.cnf` (UNKNOWN at 240 s, sha256 `1e1889da…7c4ab`),
`cnf/D_U_0-1-2-3-4.cnf` (the k=7 class instance, sha256 `c835f513…9daeb35ba` — kept so the pins can
be audited; its solve log is `log/D_U_0-1-2-3-4.log`). The remaining UNKNOWN k=7 CNFs were deleted
after the run (they are rebuilt bit-for-bit by the command above).
