# Item E, direction E2 — categories (2), (3), (4) at HEAD `a7dc2cb5523eb21da61a10cfe1299f3ada1c3c70`

Read-only audit of `jiji7879/r3333-58` (this working tree). No tracked file was
edited, no commit/push, no solver. One bounded check was run (§5).

Working-tree caveat: `lean/K58/Check.lean` and `lean/order.txt` are modified in
the tree (uncommitted; they add `GapFamilies`, `TicketBudget`, `WallDelimitation`).
Nothing below depends on them. The `.olean` files used are newer than their
sources (`Classification.olean` 2026-11-25 23:47 > `Classification.lean`
2026-11-23 01:00), so the check in §5 tests the committed sources.

## 1. Table

| cat. | exact current status | evidence path | checked here? | what is NOT implied | unchecked boundary |
|---|---|---|---|---|---|
| (2) K14/K15/K16 completeness, "115/2/2" | **K15 and K16: proved in Lean**, `K58.classified_15` / `K58.classified_16`, each from an imported 2-element critical catalogue with catalogue completeness `R4333.k15/k16CriticalCatalogue_complete`. **K14: not a Lean theorem anywhere in the repo.** 115 is a computational census (SAT/DRAT + canonicalisation), and it is the class count **up to all colour permutations**, not the arm alphabet (that is 332). | `lean/K58/Classification.lean`; `lean/K58/Templates.lean` (`Classified`); `lean/order.txt:32`; `lean/build.sh` + `lean/replay/build-catalogue.sh` + `lean/replay/catalogue-4.33.1.patch`; `lean/port/{README.md,PORT_NOTES.md,K58/ClassifiedPort.lean}`; `results/arm-alphabet-14/{README.md,VERIFY14.log,classes_sat14.json}` | **Yes** for the Lean part (§5: axiom report); **No** for the 178,836-proof DRAT replay (cited, not re-run) | It does **not** imply a K14 completeness theorem, nor that "115 types" is a cover of arm interiors, nor any `R_4(3)` bound: importing `CriticalCatalogues` imports the 3-colour catalogue only, not the upstream upper-bound development. | Upstream diff not reviewed line by line (patch is 7 files, +49/−49, API-level); the 115 census was not replayed here. |
| (3) degree cap and slot sorting | The **colour-degree cap is `d_c ≤ 16` and it is a theorem** (`K58.deg_le_sixteen`: neighbourhood in one colour is a triangle-free 3-colouring, `R(3,3,3)=17`), for any triangle-free 4-colouring of any `K_n`. The **withdrawn** items are three different things: same-colour intersection `≤5` (false, reaches 16 in valid K_50 colourings), the **global** mixture cap over all arms (per-arm only), and **"FIX plus slot sorting"** as a restriction (not a symmetry). A sorting is sound only as a *solution-dependent relabelling of the whole pinned object*, never as an extra ordering clause on pinned slots. | `lean/K58/DegreeCap.lean`; `review/ERRATA.md` ("The global mixture cap in a three-arm instance"; "\"FIX plus slot sorting\" is not a restriction"; "Auxiliary threshold clauses destroy the shape-555 twin symmetry"); `review/WALL_15141414_SWARM.md` §1.4, §14, §18, §19; `review/preferred-cover/{mathematics.md,original-export.md}` | **Yes** for `deg_le_sixteen` (§5); retractions read in full, not re-derived | `d_c ≤ 16` does **not** bound same-colour intersections, mixture over several arms, or "extremal slots"; nothing here closes a row or moves the bound. | I did not re-run the three-arm builds or the preferred-cover replays; the replacement statement for the slot-sort item is only as precise as the preferred-cover audit. |
| (4) multiset shortcut | **No file uses the phrase.** The documented position matches it in three places: conventions are **not interchangeable** (raw / sorted / preferred; a preferred UNSAT does not refute the raw cell; raw interfaces have no unique canonical label) — `review/preferred-cover`; the **115 vs 332** quotient (colour-agnostic types conflate colourings that differ at a pinned colour-0 arm) — `results/arm-alphabet-14`; and **Kempe invariance holds at multiset level only**, so labelled degrees may not be assumed — `review/WALL…` §2.7. The sound replacement is a solution-dependent representative (least present preferred pair, then sort the tail), not a multiset-level cover. | `review/preferred-cover/original-export.md` ("The conventions are **not** interchangeable restrictions"); `results/arm-alphabet-14/README.md`; `review/WALL_15141414_SWARM.md` §2.7; `lean/K58/ProfilesIncidence.lean` (profile = multiset of multiplicities, necessary only) | No (textual/source reading) | It does **not** refute covers built from a genuine whole-object canonicalisation, and says nothing about whether a particular row is open or closed. | I did not test any candidate cover script against this criterion. |

## 2. Category (2) in detail

* `lean/K58/Templates.lean:73-82` states `Classified n` and its docstring says
  *"it is not proved here"*. That comment is **stale**: `lean/K58/Classification.lean`
  proves `classified_15` and `classified_16` from
  `R4333.k15CriticalCatalogue_complete` / `k16CriticalCatalogue_complete`. The
  "2" and "2" are literal: each proof closes the catalogue membership by
  `rcases hC with rfl | rfl`, so each catalogue has exactly two entries, and
  `template_triangleFree_15/16` is `by decide`.
* **Framework.** `lean/build.sh` builds `order.txt` (110 modules, `Classification`
  at line 32) and, on first run, `lean/replay/build-catalogue.sh` fetches
  `milostatarevic/r3333-upper-bound` at `6c3f2fd0386335321801fa4079397d4a4c1962f3`,
  extracts `formal/src/{R4333Lean,r4333_upper}`, applies `catalogue-4.33.1.patch`
  and compiles the closure at Lean 4.33.1. The patch touches 7 upstream files
  (+49/−49) with API migrations (`List.mem_singleton.mp`, a `red_symmetric`
  helper, `decide +kernel`); the applied tree is present and compiled
  (`lean/replay/.catalogue/formal/src/R4333Lean/…` contains `red_symmetric` ×3;
  `…/lib/R4333Lean/CriticalCatalogues.olean` exists). A second, independent route
  is `lean/port/build_port.sh` (sandbox pinned to Lean 4.32.1, claimed 53–54 s,
  same axiom lines) — that route is not the default build.
* **K14.** `rg 'K14' lean/` finds only `lean/K58/Link14.lean`, a witness that a
  14-point link can have degrees `(5,5,3)`; there is no `classified_14` and no
  K14 catalogue in Lean. The 115 is
  `results/arm-alphabet-14`: `nauty-geng -t -d3 -D5 14` → 12,346,891 candidates,
  α-filter → 178,902, Kissat → 178,836 UNSAT / 66 SAT, all UNSAT proofs replayed
  against regenerated CNFs (178,836/178,836, `VERIFY14.log`), models
  canonicalised → 651 classes; 332 after the colour-2↔3 swap; 115 up to all
  colour permutations. The same pipeline returns 2 classes at n=15 (7,144/7,144
  proofs replayed) and 2 at n=16, matching the kernel templates — a genuine
  cross-validation, not an assumption.
* Arithmetic consistency (done by hand here): with 13 = 2·332 − 651 fixed points
  of a transposition, `651 + 3·13 = 690 = 6·115`.
* Scope: only **12 of the 651** are restrictions of the K15/K16 templates and
  only **7 of the 332** survive the colour-2↔3 swap, so template classification
  does not transport to a 14-vertex arm.

## 3. Category (3) in detail

* Sound: `lean/K58/DegreeCap.lean`, `deg_le_sixteen : TriangleFree G → deg G i a ≤ 16`
  for `G : EdgeCol V 4` (no `n = 58` hypothesis). The same proof is summarised for
  the older project at `artifacts/lean_verified_r43_m2.md` §3 (`four_deg_le_sixteen`).
* Withdrawn, and each was caught before being believed:
  1. `|N_a(x) ∩ N_a(q)| ≤ 5` — **false**; the same-colour intersection reaches 16
     in valid K_50 colourings (`WALL…` §1.4). A 0.1 s closure from it would be
     fabricated.
  2. Global mixture cap `|N_0(a) ∩ (all arms)| ≤ 5` in a three-arm instance —
     mixture is stated per colour pair; the three arms carry three different
     colours, so the union may carry 15, and the global cap makes the formula
     arithmetically UNSAT (`WALL…` §18, `ERRATA`). Sizes: global cap
     15,765 var / 91,770 clauses (three arms), 9,521 / 48,664 (two arms); per-arm
     14,535 / 89,040, UNKNOWN at 300 s.
  3. "FIX plus slot sorting" — a 5 s UNSAT withdrawn because sorting pinned slots
     removes models, not orbits (`WALL…` §19, `ERRATA`).
* The coordinator's clause "slot sorting can be sound depending on exact map" is
  **too weak a phrasing** for the current sources. `ERRATA` requires a symmetry
  break to be *"stated as an action on the whole pinned structure (positions,
  colours, template) and checked at clause level"*, and records that even the
  physical twin symmetry fails on the augmented `capped.cnf`. The only sound
  sorting currently documented is `review/preferred-cover`: the preferred label
  is computed from the outside word multiset, and the cover is obtained
  *solution-dependently* (choose the least present preferred pair, rename the
  witnessing outside vertices, sort the tail), exact at the unrestricted root
  only with the separately audited physical/auxiliary symmetry.
* A second, unrelated "16": **at most 16 extremal slots**, from the copy bound
  (at most two copies of a word) — a derived count in the branch, not a degree
  cap. And `WALL…` §14 corrects a *different* "16": for the critical class the
  bound is `|C_c| ≥ 30` (`K58.crit_thirty_structure`), while 16 is the honest
  bound without triangle-freeness.

## 4. Category (4) in detail

* Words "multiset shortcut" appear nowhere (`rg -i 'multiset shortcut'` empty).
  The load-bearing statements are:
  * `review/preferred-cover/original-export.md`: *"The conventions are **not**
    interchangeable restrictions"*; *"one preferred UNSAT does not in general
    refute the old raw cell having the same ten pins"*; *"raw interfaces have no
    unique representative map"*. So a cover stated in a sorted / multiset
    convention is not a cover of the raw cells unless the relabelling argument is
    made — which that audit does make, in solution-dependent form.
  * `results/arm-alphabet-14/README.md`: 651 / 332 / 115, and only 12 of 651
    template restrictions — colour-permutation-quotiented "types" must not be
    used as the arm alphabet.
  * `review/WALL…` §2.7: Kempe invariance keeps the **multiset** of
    `(d_a(v), s_a(v))` only, "so no argument may assume colour 0 is still the
    15-arm at r after normalisation".
  * `lean/K58/ProfilesIncidence.lean`: a profile is a *multiset of
    multiplicities*; the 48-vector filter and 44 witnesses are necessary
    conditions (4 of 48 refuted by DRAT). Profile-only counting admits models.
    (That is category (6)'s point, not a cover.)

## 5. The one bounded check (command, status, artifact hash)

Not a new proof: re-elaboration of existing declarations with the repo's own
oleans and the built catalogue, reporting their axiom closure (the check
`lean/build.sh` performs via `K58/Check.lean:79,153-154`).

```
cd $REPO/.ultramath/smx5hv156/m2
cat > check/axioms.lean <<'EOF'
import K58.Classification
import K58.DegreeCap
#print axioms K58.classified_15
#print axioms K58.classified_16
#print axioms K58.deg_le_sixteen
EOF
LEAN_PATH="$REPO/lean:$REPO/lean/replay/.catalogue/lib:$LEAN_PATH" \
  timeout 100 lean -j1 -o check/axioms.olean check/axioms.lean
```

Status **exit 0**, 1.4 s wall, output:

```
'K58.classified_15' depends on axioms: [propext, Classical.choice, Quot.sound]
'K58.classified_16' depends on axioms: [propext, Classical.choice, Quot.sound]
'K58.deg_le_sixteen' depends on axioms: [propext, Classical.choice, Quot.sound]
```

No `sorryAx`, no `Lean.ofReduceBool` (native_decide) in these closures.

Hashes: `check/axioms.lean`
`fa4b8252766ddd7fc588de57fb69d1857eb7e5abca5a794d006cb6bb39f393da`;
`check/axioms.olean`
`aedf7c8a48a2f052d41e7d559236874520bc0000e56e7632e42eea31f5bb4942`;
`lean/K58/Classification.lean`
`e1580ad6d822f11b84fd1212584854720708d48be66712497bdecbe748e21d33`;
`lean/K58/DegreeCap.lean`
`085d71ae50db14e3b5b971f86d9e09fa55b0e131f4ab714385a58cf0d56479c3`;
`lean/K58/Templates.lean`
`808cc658bb54b31d426d20caaa51e9f17b18060d59ed2cca9893ac4bf5ae470b`;
`lean/replay/catalogue-4.33.1.patch`
`8634b9131b45ee7a22cb8677007136f078bb2621573c6b9e0ef38275c1719658`;
`lean/replay/.catalogue/lib/R4333Lean/CriticalCatalogues.olean`
`ae84efaffebfc752a0cf18eac6f6dbb50f8b69fcb2a89071d749b32c70635a3f`;
`results/arm-alphabet-14/README.md`
`19e0b08ba3fc10c34f3fe26119a31c9b52e63003b4bc01b6e057a613e9324098`;
`results/arm-alphabet-14/VERIFY14.log`
`442104f6d57e71f58da989c25dcb331f9e30924e6c43bd793a6761bcb61bd5fe`;
`results/arm-alphabet-14/classes_sat14.json`
`8ce5b0b52cbb86e14f92b6a99aeb19553cca7628e03ac18bf3b1879e936f2c0b`;
`review/ERRATA.md`
`0bb63c9dd9895165779041cbe8464ba81fe8ca923c5f28359c60b5fd77365473`.

## 6. Bottom line and boundary

The three categories survive as stated only with corrections:

1. (2) is **two** claims, not one: a real Lean theorem at 15/16 (imported
   catalogue, 4.33.1 patch, clean axioms, checked here) and a **non-Lean**
   census at 14 (cited; 115 is the all-colour-permutation quotient, not the
   alphabet). Do not restate it as "K14/K15/K16 completeness is formalised".
2. (3) is not one cap: `d_c ≤ 16` is a theorem; the global mixture cap and the
   pinned-slot sorting are withdrawn as over-constrained; "sound depending on the
   map" must mean whole-object, clause-level checked, solution-dependent.
3. (4) exists only as a set of correctly-scoped statements (non-interchangeable
   conventions; 115 ≠ 332; multiset-level Kempe only). It blocks conflating
   conventions; it does not block a genuine canonicalisation argument.

Nothing here moves `51 ≤ R_4(3) ≤ 62`. No row is closed by this audit, and no
UNKNOWN/timeout is read as UNSAT.
