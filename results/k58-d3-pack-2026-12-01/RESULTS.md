# D3 pack: Lemma D at k = 3 for second-sender hard parents

Member m8, swarm `smx51s2by`. Direction: preferred 5 (a mathematically new
counting constraint from the Lean corpus, checked against exact row units and
triangle guards, tested on an OPEN hard parent).

**Outcome: a reusable, exact, audited constraint pack; a negative matched
measurement; no new parent exclusion.** Nothing below changes the second-sender
counts (65,796 / 28,732 / 8,055) or the frozen cover (101,594 / 11,585).

## 1. The constraint that was added

`K58.lemmaD_three_58` (`lean/K58/LemmaD.lean`, already proved, axiom-clean) is
the k = 3 instance of Lemma D. For a triangle-free 4-edge-colouring of `K_58`,
a centre `x`, a colour `c`, and partners `p 0, p 1, p 2` with

```
hD : for every d in {0,1,2},  d != c,  x != p d,  chi(x, p d) = d
```

it gives `24 <= |N_c(x) ∪ N_c(p 0) ∪ N_c(p 1) ∪ N_c(p 2)|`.

For a second-sender case of row `00457a253b04` take `x = 17`, `c = 1`. Then

* the row contains the unit literals `chi(0,v) = 1` for every `v` in
  `{16,...,29}`, and **all `4 · C(58,3) = 123,424` triangle clauses** (checked
  clause by clause, zero missing), so the hypothesis `hG : TriangleFree G` of
  every Lemma D statement is literally part of the CNF and needs no transfer;
* hence `chi(u,v) != 1` for all six pairs `u,v` in `{17,18,19,20}` (unit
  propagation from `chi(0,u)=1`, `chi(0,v)=1` and the triangle clause);
* the 47 case units pin every colour-1 indicator of 17 outside class 1, so
  `Z17 := N_1(17) = {0} ∪ A ∪ C ∪ D` and `|Z17| = 16` for shape 555
  (`15` for shapes 455/545/554 — see §6).

So in any model whose three edges `(17,18), (17,19), (17,20)` are rainbow with
the three non-1 colours,

```
| (Z18 ∪ Z19 ∪ Z20) \ Z17 |  >=  24 - |Z17|  =  8.                        (D3)
```

This is strictly the k = 3 form. The existing case-1500 D layer is the k = 2
form `no_two_near_copy` (outside union >= 3), which is *unconditional*: the
k = 2 theorem needs only that `17,18,19` are pairwise non-colour-1. The k = 3
form additionally needs the partners' colours at 17 to be distinct — the `hD`
hypothesis is not removable, and `triple_union_bound_58` deliberately proves
only the k = 2 numerical bound `19` when the colours at the centre may agree.
Consequence: **any strengthening beyond D2 forces a colour split at 17.** The
pack therefore emits the 6 permutations of `(0,2,3)` on the three partner
edges; each branch is a plain restriction of the exact parent and carries the
unconditional (D3) inside the branch.

## 2. Semantics: two-sided, machine checked

The extension adds only fresh variables, so the projection on the original
variables must be exactly unchanged in both directions:

| layer | contents | check |
| --- | --- | --- |
| OR layer | `q_v ↔ (chi(18,v)=1 ∨ chi(19,v)=1 ∨ chi(20,v)=1)`, 4 clauses × 38 candidates | all 16 truth patterns per candidate enumerated |
| counter | `#{v : q_v} >= 8`: at-least-k **suffix** counter with both implications, 276 aux vars, 1059 clauses | exhaustive over **all inputs and all aux assignments** for every `n <= 7` and every `k` (28 families); at the real size (38 inputs, k = 8) every tested input with ≥ 8 true has an explicit satisfying state assignment and every tested input with ≤ 7 true is refuted by unit propagation |

The counter size is worth recording: the repo's generalized Sinz
`at-most-(n-k)` construction for the same bound needs `37 × 30 = 1110`
counter variables against 276 here, for the same exact projection.

Candidates are exactly `58 \ (Z17 ∪ {17,18,19,20})` (38 points): the partners
cannot lie in their own or each other's colour-1 neighbourhoods, since those
edges were shown non-colour-1 above.

## 3. Exact identities

Row `research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf`
SHA-256 `9b408ba4…6fdd71`, 17,847 variables, 169,339 clauses.

The rebuilt parent `row.cnf + 47 case units` reproduces the **documented**
SHA-256 of the already-open parents, so the object identity is not asserted by
this package but checked against the earlier audit:

| case | parent SHA-256 (row + 47 units) | matches |
| --- | --- | --- |
| 1553 | `faac1b7ff2a7d4b3fa87d9e7701b6517c4a4e3fea6e53ae14364f9a05f38721d` | `results/k58-bare-parent-open-2026-12-01` |
| 1529 | `cfd0f5740a17994b17b2a11cb486f262b44c1e517726e768c1b389872a38871a` | same |

Branches of case 1553 (each = parent + 3 colour units; D3 variants add the
38 OR clauses × 4 and the counter, 18,161 variables, 170,600 clauses):

| permutation | pins | plain CNF SHA-256 | D3 CNF SHA-256 |
| --- | --- | --- | --- |
| 0,2,3 | 3333 3339 3344 | `d84f77a47e318a0e…` | `bfadbad5f9b1110d…` |
| 0,3,2 | 3333 3340 3343 | `56a6b091713d2d8c…` | `12bc1f7efe957777…` |
| 2,0,3 | 3335 3337 3344 | `280810813e0864cc…` | `f9e0f1edbbec4cc3…` |
| 2,3,0 | 3335 3340 3341 | `6e5321a7e1901a4b…` | `0802e2536e40110f…` |
| 3,0,2 | 3336 3337 3343 | `28cbabd1fbba8c98…` | `c4f6765bb57e8db8…` |
| 3,2,0 | 3336 3339 3341 | `62847f952a82033e…` | `8bb7a95765fe5512…` |

Full hashes are in `manifest.json`; `python3 build_d3_pack.py --case 1553
--expect-base-sha faac1b7f…8721d` rebuilds them byte for byte (and the same for
1529, which is how reusability across cases was checked).

## 4. Measured comparison (matched CaDiCaL 2.1.2, wall cap 180 s)

Same solver, same options (`-t 180 --realtime --no-binary`), same CNF except
for the D3 layer, one process at a time.

| branch | variant | verdict at 180 s wall | conflicts | solver CPU s | conflicts / CPU s |
| --- | --- | --- | ---: | ---: | ---: |
| 023 | plain | UNKNOWN | 1,250,396 | 64.7 | 19,323 |
| 023 | **D3** | UNKNOWN | 1,770,134 | 90.2 | 19,623 |
| 032 | plain | UNKNOWN | 1,368,374 | 69.9 | 19,587 |
| 032 | **D3** | UNKNOWN | 1,801,179 | 87.5 | 20,589 |
| 203 | plain | UNKNOWN | 1,504,898 | 79.5 | 18,925 |
| 203 | **D3** | UNKNOWN | 1,310,655 | 65.9 | 19,876 |

Wall time is the cap in all six runs; the *CPU* time actually granted differed
between runs (65–90 s of 180 s), because the shared VM was carrying other
members' jobs. That is why the comparable quantity here is conflicts per CPU
second, not conflicts at the cap. **No branch closed, and the constraint
changed neither the conflict rate (within ±5 %) nor the outcome.** It is not
possible to claim an optimization, and it is also not possible to claim the
constraint is useless in general — see §6.

Deterministic, solver-free measurement of propagation power (`measure_root.py`,
`root-propagation.json`), root unit-propagation closure:

| formula | root-fixed variables (of 17,847) |
| --- | ---: |
| parent `row.cnf + 47 units` | 2,025 |
| + 3 colour pins (plain branch) | 2,034 |
| + D3 layer (38 OR, counter) | 2,045 |

So the three colour pins buy 9 fixed literals, and the whole D3 layer buys 11
more. The constraint is effectively invisible to unit propagation in this
instance, which is the mechanism behind the absent search improvement: 1.8 M
conflicts of CDCL never reach a state where the counter's implications fire.

## 5. What is *not* claimed

* No new parent exclusion. 1149, 1529 and 1553 remain OPEN; nothing here is
  evidence of SAT or UNSAT.
* No row, profile, cover, Lemma L, marking or Ramsey-bound statement. The
  frozen cover and the second-sender counters are untouched.
* No solver-budget claim: each formula was run exactly once at one cap.
* The pack does **not** yet cover the 21 non-rainbow colour combinations of
  `(17,18),(17,19),(17,20)`, so it cannot exclude a parent on its own; a
  complete parent exclusion by this route needs all 27 combinations refuted.

## 6. Leading structural lesson (the reusable part)

0. **The D layer bound must be base-aware, and for 91.8 % of the case list it
   is one unit stronger than the value in use.** `lemmaD_58` gives
   `|O| >= 19 - |Z17|` and `lemmaD_three_58` gives `|O| >= 24 - |Z17|`, and
   `|Z17|` is *determined by the case tuple*: `|Z17| = 1 + |A| + |C| + |D|`,
   because vertex 0 is a row unit at colour 1 for 17 and no class-1 vertex is.
   Machine-checked over the whole case list (`shape_thresholds.py`,
   `shape-thresholds.json`):

   | shape | cases | `|Z17|` | k = 2 bound | k = 3 bound | k = 2 candidates |
   | --- | ---: | ---: | ---: | ---: | ---: |
   | 455 | 92,160 | 15 | **4** | **9** | 40 |
   | 545 | 10,912 | 15 | **4** | **9** | 40 |
   | 554 | 10,912 | 15 | **4** | **9** | 40 |
   | 555 | 11,264 | 16 | 3 | 8 | 39 |

   So 114,984 of the 125,248 cases (91.8 %) sit at `|Z17| = 15`, where the
   already-proved k = 2 theorem gives an outside union of at least **4**, not
   3, and the k = 3 theorem at least **9**. Both follow from theorems already
   in the Lean build; the only change is to instantiate `|Z_x|` with the value
   the case units pin instead of the worst case 16. This package instantiates
   the k = 3 form (and only in rainbow branches) for 1553 and 1529.

1. **The k = 2 bound is already tight where the *documented open* parents
   live.** 1149, 1529 and 1553 are all shape 555 with `|Z17| = 16`, so the
   k = 2 form gives exactly `19 - 16 = 3` and the base-aware refinement gains
   nothing there. That is why this pack has to reach for k = 3 on those three,
   and the measurement in §4 says the k = 3 count alone is not enough.
2. **Any refinement of D2 costs a colour split.** `no_two_near_copy` /
   `triple_union_bound_58` are unconditional; every refinement
   (`lemmaD_refined_pair_slack_58` giving `35 <= |Zx| + deg_f(x) + |O|`,
   `no_pair_low_passive_overlap_fourteen_58`, and the k = 3 form) needs the
   `hD` distinct-colour hypothesis at the centre. The refined pair slack is
   also *disjunctive* — it pays `|O|` against `deg_f(x)` — which is expensive
   to encode as cardinality and hostile to CDCL, unlike the monotone k = 3
   bound used here.
3. **Counting layers of this shape do not move these instances.** The
   measured root closure (+11 literals) and the unchanged conflict rate say
   that adding more of the same (e.g. six disjoint partner pairs each with
   `|O| >= 3`, which *is* unconditional) is unlikely to be the lever; the
   lever has to be a constraint that is visible to propagation, or a
   decomposition that strictly shrinks the search space (the 27-branch split
   does, but only by the pins — 9 root literals each).

## 7. Reproduce

```sh
cd .ultramath/smx51s2by/m8
python3 build_d3_pack.py --case 1553 \
  --expect-base-sha faac1b7ff2a7d4b3fa87d9e7701b6517c4a4e3fea6e53ae14364f9a05f38721d
python3 measure_root.py
python3 run_pilot.py --case 1553 --cap 180 --variants d3,plain   # 12 runs, ~36 min wall
```

`run_pilot.py` writes a DRAT trace, keeps it only on `s UNSATISFIABLE`, and
replays it with `drat-trim -p -U -W -I`; every non-verdict trace is deleted in
the same call, so no incomplete trace survives. Files: `build_d3_pack.py`,
`run_pilot.py`, `measure_root.py`, `manifest.json`,
`manifest-case1529.json`, `pilot-results.jsonl`, `root-propagation.json`,
`logs/`, `out/`.

The next concrete step this package enables is cheap and needs no new theorem:
build the D3 pack for a case of shape 455/545/554, where the same proofs give
9 instead of 8 and the k = 2 layer gives 4 instead of 3, on a case first shown
to be absent from the accepted 65,796-ID union.
