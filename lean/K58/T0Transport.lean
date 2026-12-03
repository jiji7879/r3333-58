/-
K58 T0 placement transport for the S42 support.
Member m4, swarm smx7co87u, direction d2.

## What this file does

`K58.S42K14.excluded_of_inputs_three_core` (`lean/K58/K14Final.lean`) closes the
S42 support from `K58.S42.Inputs` plus **four** hand-supplied facts:

  (a) `(nbr G 51 2).card = 14`
  (b) `G.col 1 51 = 2`
  (c) `G.col 2 51 = 2`
  (d) `∀ e ∈ endpoints, G.col 1 e = 0`

Two of the four are placement data of the T0 chart, and are derived here:

* (a) is the colour-2 degree of `51`, i.e. the T0 branch profile `(15,14,14,14)`;
  it becomes `card_nbr_two_of_chart` (`card` is `deg` by definition).
* (d) is the A-red-link `A = N_0(1)`: the five endpoints `17,30,34,44,45` are
  vertices of the fifteen-point red link of `1`
  (`AFin = {0,16,17,18,19,30,31,32,33,34,44,45,46,47,48}`).  `K58/S42K14Audit.lean`
  names (d) as "the one T0 fact this file has to assume".  It is derived here from
  the red-link identification `RedLinkOne`, which is a single statement about `G`.

The chart is stated in the graph `G : EdgeCol (Fin 58) 4` itself (`T0Chart`), not
in an abstract edge function, so the transport from the T0 placement into
`K58.S42.Inputs` is an explicit field rather than a change of setting.

## What remains, stated and not hidden

`chart_not_both` proves, from the same chart and triangle-freeness alone,

  `¬ (G.col 1 51 = 2 ∧ G.col 2 51 = 2)`.

So the whole S42 application is now a statement about the two edges `(1,51)` and
`(2,51)`: **produce both centre spokes and the chart is excluded; produce either
and the other is excluded.**  What is *not* claimed here is that (b) or (c) fails.
Both may perfectly well be theorems of the placement; `chart_not_both` says that
if they are, the chart is closed.  The point of the file is that (b) and (c) are
the only remaining inputs, and that (a) and (d) no longer are.

The finite support behind (b),(c) is the campaign's colour-2 contact and cell
cuts, which are not formalised in Lean.  The 139-clause S42 core is *not* one of
them: `verify.py` replays it (67 edge-domain clauses + 71 single-colour triangle
clauses + 1 five-spoke cap, 75 LRAT steps, 139 single-deletion controls) and the
refuted clause is the *negation* of the five spokes, i.e. that core certifies the
five spokes from the domains and triangles -- exactly what `S42.fiveSpokes`
formalises -- and says nothing about (b),(c).

No `sorry`, no `native_decide`, no project axiom.

## Reproduction

    # in this directory, with a build tree holding the K58 oleans
    export LEAN_PATH="$PWD/build:$LEAN_PATH"
    lean -j1 -o T0Transport.olean T0Transport.lean
-/
import K58.K14Final

set_option maxHeartbeats 1000000

namespace K58.S42K14

open K58

/-- The fifteen physical vertices of the red link of vertex `1` in the S42 chart:
`0`, the four points `16..19` of root cell 1, the five points `30..34` of root
cell 2 and the five points `44..48` of root cell 3.  This is field `A` of
`results/k58-t0-s42-five-spokes-2026-12-02/physical_case.json`. -/
def AFin : Finset (Fin 58) := {0, 16, 17, 18, 19, 30, 31, 32, 33, 34, 44, 45, 46, 47, 48}

theorem AFin_card : AFin.card = 15 := by decide

theorem one_notMem_AFin : (1 : Fin 58) ∉ AFin := by decide

/-- The five endpoints are vertices of the red link of `1`. -/
theorem endpoints_subset_AFin : ∀ e ∈ endpoints, e ∈ AFin := by decide

/-- The five endpoints are B-members of `K58.S42.Inputs`, hence red to `2`. -/
theorem endpoints_mem_bSupport : ∀ e ∈ endpoints, e ∈ K58.S42.bSupport := by decide

/-- `A = N_0(1)`: the red link of vertex `1` is exactly `AFin`. -/
def RedLinkOne (G : EdgeCol (Fin 58) 4) : Prop :=
  ∀ j : Fin 58, j ≠ 1 → (G.col 1 j = 0 ↔ j ∈ AFin)

/-- **The T0 chart of the S42 support, stated in the graph.**

* `inputs` is the whole pinned A/B/C data of `K58.S42.Inputs`: the 105 internal
  colours of the fifteen-point set `A`, the red memberships of `B` and `C`, the
  last root cell, and the two private colour-1 spokes `(1,49)`, `(1,50)`.
* `redLink1` is the A-red-link.
* `deg2` is the T0 branch profile at `51`: colour-2 degree 14. -/
structure T0Chart (G : EdgeCol (Fin 58) 4) : Prop where
  inputs : K58.S42.Inputs G.col
  redLink1 : RedLinkOne G
  deg2 : deg G 51 2 = 14

/-- **The A-red-link, derived.**  `S42K14Audit` assumes `G.col 1 e = 0` on the
five endpoints; here it follows from the chart. -/
theorem redA_of_chart (G : EdgeCol (Fin 58) 4) (hT : T0Chart G) :
    ∀ e ∈ endpoints, G.col 1 e = 0 := by
  intro e he
  have hmem : e ∈ AFin := endpoints_subset_AFin e he
  have hne : e ≠ 1 := fun h => one_notMem_AFin (h ▸ hmem)
  exact (hT.redLink1 e hne).mpr hmem

/-- The B-membership side, the input of `five_common_red`. -/
theorem redB_of_chart (G : EdgeCol (Fin 58) 4) (hT : T0Chart G) :
    ∀ e ∈ endpoints, G.col 2 e = 0 :=
  fun e he => hT.inputs.redB e (endpoints_mem_bSupport e he)

/-- **The fourteen-point colour-2 link of `51`, derived from the T0 profile.**
`nbr_card` is `rfl`, so this is the profile fact itself. -/
theorem card_nbr_two_of_chart (G : EdgeCol (Fin 58) 4) (hT : T0Chart G) :
    (nbr G 51 2).card = 14 := hT.deg2

/-- The five forced spokes, read out of `K58.S42.fiveSpokes_of_triangleFree`, the
kernel-checked replay of the 139-clause S42 projection core. -/
theorem spokes_of_chart (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (hT : T0Chart G) : ∀ e ∈ endpoints, G.col e 51 = 2 := by
  have h5 := K58.S42.fiveSpokes_of_triangleFree G hG hT.inputs
  obtain ⟨h17, h30, h34, h44, h45⟩ := h5
  intro e he
  simp only [endpoints, Finset.mem_insert, Finset.mem_singleton] at he
  rcases he with rfl | rfl | rfl | rfl | rfl
  exacts [h17, h30, h34, h44, h45]

/-- **The K14 violation carried by the chart.**  In a good colouring the S42 chart
gives five common red neighbours of `1` and `2` inside the fourteen-point colour-2
link of `51`.  The K14 bound forbids exactly this once `1` and `2` lie in that
link, which is why (b) and (c) cannot both survive: `chart_not_both`. -/
theorem five_common_red_of_chart (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (hT : T0Chart G) : 5 ≤ (commonNbr G (nbr G 51 2) 1 2 0).card :=
  five_common_red G (spokes_of_chart G hG hT) (redA_of_chart G hT) (redB_of_chart G hT)

/-- **The transport.**  `T0Chart` + triangle-freeness + the two centre spokes
contradict the K14 exclusion.  Compared with `excluded_of_inputs_three_core`, the
hypotheses `(nbr G 51 2).card = 14` and `∀ e ∈ endpoints, G.col 1 e = 0` are gone:
they are derived from the chart. -/
theorem chart_excluded (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (hT : T0Chart G) (h1 : G.col 1 51 = 2) (h2 : G.col 2 51 = 2) : False :=
  excluded_of_inputs_three_core G hG hT.inputs (card_nbr_two_of_chart G hT) h1 h2
    (redA_of_chart G hT)

/-- **The residual open link, stated exactly.**  From the chart and
triangle-freeness alone the two centre spokes cannot both hold, so the chart is
excluded as soon as the placement supplies both. -/
theorem chart_not_both (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (hT : T0Chart G) : ¬ (G.col 1 51 = 2 ∧ G.col 2 51 = 2) :=
  fun h => chart_excluded G hG hT h.1 h.2

/-- Chart plus the first centre spoke forces the second one off. -/
theorem chart_kills_second (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (hT : T0Chart G) (h1 : G.col 1 51 = 2) : G.col 2 51 ≠ 2 :=
  fun h2 => chart_excluded G hG hT h1 h2

/-- Chart plus the second centre spoke forces the first one off. -/
theorem chart_kills_first (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (hT : T0Chart G) (h2 : G.col 2 51 = 2) : G.col 1 51 ≠ 2 :=
  fun h1 => chart_excluded G hG hT h1 h2

#check @AFin
#check @RedLinkOne
#check @T0Chart
#check @redA_of_chart
#check @card_nbr_two_of_chart
#check @five_common_red_of_chart
#check @chart_excluded
#check @chart_not_both
#print axioms redA_of_chart
#print axioms card_nbr_two_of_chart
#print axioms spokes_of_chart
#print axioms five_common_red_of_chart
#print axioms chart_excluded
#print axioms chart_not_both
#print axioms chart_kills_second

end K58.S42K14
