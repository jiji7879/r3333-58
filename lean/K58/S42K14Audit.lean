/-
K58 T0 cube 442 support S42 (swarm smx6oh1f4, member m8): the K14 step, isolated.

The swarm's goal is the second milestone: exclude the S42 placement from the actual
T0 both-red graph assumptions.  The three open steps in
`results/k58-t0-s42-five-spokes-2026-12-02/README.md` are

  1. instantiate every field of `K58.S42.Inputs` from the actual T0 placement,
  2. derive `G.col 1 51 = 2` and `G.col 2 51 = 2`,
  3. the K14 common-neighbour exclusion.

This file does step 3 *modulo one combinatorial statement*, and it isolates that
statement exactly.  Everything else here is unconditional and compiled.

The statement (`K14CommonBound`) is: in a triangle-free colouring of the complete
graph on a 14-element set `S` whose internal edges avoid one colour `d`, any two
distinct vertices of `S` have at most four common neighbours of any one colour
inside `S`.  Equivalently, since the edges inside `S` use at most three colours,
`S` carries a triangle-free 3-colouring of `K_14`, and in such a colouring a pair
shares at most four neighbours of a fixed colour.

That statement is *true and sharp*; it was verified independently by the SAT
search in `../search/k14common.py` (cadical):

  n = 14, 5 common neighbours  UNSAT      n = 14, 4 common neighbours  SAT
  n = 13, 5 common neighbours  SAT        n = 15, 5 common neighbours  UNSAT
  n = 12, 5 common neighbours  SAT        n = 16, 5 common neighbours  UNSAT

so 14 is exactly the threshold, matching `|N_2(51)| = 14`.  What is missing here
is a Lean proof of `K14CommonBound`; the SAT search shows the statement is not
vacuous, and the n = 13 model shows that no short double count proves it (it
satisfies every consequence of the hypotheses that a counting argument gives).

What this file does prove:

* `nbr_two_avoid`: the colour-2 neighbourhood of `51` carries no colour-2 edge,
  so it is the 14-point 3-coloured set the K14 statement speaks about;
* `five_common_red`: under the five forced spokes and the red placement edges,
  vertices `1` and `2` have at least five common red neighbours inside
  `nbr G 51 2`, which is one more than the K14 bound allows;
* `excluded_of_K14`: steps 1-3 assembled, with `K14CommonBound` as the only
  unproved hypothesis;
* `excluded_of_inputs`: the same, with the five spokes taken from the compiled
  `K58.S42.fiveSpokes_of_triangleFree`, so the only facts supplied by hand are
  `|N_2(51)| = 14`, the two centre spokes, the A-red-link field, and
  `K14CommonBound`.

Note on the A-red-link field: `K58.S42.Inputs` pins the internal template of A
(all 105 edges of the 15-set), the red memberships of B and C, the last cell and
the two colour-1 spokes (1,49), (1,50).  It does *not* contain `G.col 1 e = 0`
for `e` in A.  That is the placement statement "A is the red link of vertex 1",
it is what makes vertices 1 and 2 share the five endpoints as red neighbours,
and it is the one T0 fact this file has to assume (`ha` below).  Whether the T0
both-red child really pins it is a question for the transport step; it is not
derivable from `Inputs`, `TriangleFree` and the five spokes, and the bundle's
prose is the only place that asserts vertex 1 rather than vertex 2 is red to
the five endpoints.
-/
import K58.Mixture
import K58.MatchingSpokes
import K58.S42Bridge

namespace K58.S42K14

open K58

/-- The five endpoints of the S42 placement that the local certificate forces to
be colour 2 away from vertex 51. -/
def endpoints : Finset (Fin 58) := {17, 30, 34, 44, 45}

/-- The common-neighbour filter: the vertices of `S` other than `u`, `v` that are
joined to both of them in colour `c`. -/
def commonNbr (G : EdgeCol (Fin 58) 4) (S : Finset (Fin 58)) (u v : Fin 58) (c : Fin 4) :
    Finset (Fin 58) :=
  S.filter (fun z => z ≠ u ∧ z ≠ v ∧ G.col u z = c ∧ G.col v z = c)

/-- **The K14 common-neighbour bound**, as an explicit hypothesis.

For a triangle-free colouring, a 14-element set `S` whose internal edges avoid a
single colour `d` carries a triangle-free 3-colouring of `K_14`; in it any two
distinct vertices have at most four common neighbours of one colour. -/
def K14CommonBound (G : EdgeCol (Fin 58) 4) : Prop :=
  ∀ (S : Finset (Fin 58)) (d c : Fin 4), S.card = 14 →
    (∀ x ∈ S, ∀ y ∈ S, x ≠ y → G.col x y ≠ d) →
    ∀ u ∈ S, ∀ v ∈ S, u ≠ v → (commonNbr G S u v c).card ≤ 4

/-- The colour-`s` neighbourhood of `v` carries no edge of colour `s`. -/
theorem nbr_two_avoid (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G) (v : Fin 58) (s : Fin 4) :
    ∀ x ∈ nbr G v s, ∀ y ∈ nbr G v s, x ≠ y → G.col x y ≠ s :=
  fun x hx y hy hxy => nbr_indep G hG v s x hx y hy hxy

/-- The five endpoints are distinct, so their number is five. -/
theorem endpoints_card : endpoints.card = 5 := by
  decide

/-- **Vertices 1 and 2 have five common red neighbours inside `N_2(51)`.**

The five endpoints lie in `N_2(51)` (the forced spokes), and both centres are
joined to all of them in red: vertex 2 by the B-membership of the placement,
vertex 1 by the A-red-link field. -/
theorem five_common_red (G : EdgeCol (Fin 58) 4)
    (hspoke : ∀ e ∈ endpoints, G.col e 51 = 2)
    (hredA : ∀ e ∈ endpoints, G.col 1 e = 0)
    (hredB : ∀ e ∈ endpoints, G.col 2 e = 0) :
    5 ≤ (commonNbr G (nbr G 51 2) 1 2 0).card := by
  classical
  have hne : ∀ e ∈ endpoints, e ≠ 51 ∧ e ≠ 1 ∧ e ≠ 2 := by
    intro e he
    simp only [endpoints, Finset.mem_insert, Finset.mem_singleton] at he
    rcases he with rfl | rfl | rfl | rfl | rfl <;> decide
  have hsub : endpoints ⊆ commonNbr G (nbr G 51 2) 1 2 0 := by
    intro e he
    have hmem : e ∈ nbr G 51 2 := by
      simp only [nbr, Finset.mem_filter, Finset.mem_univ, true_and]
      exact ⟨(hne e he).1, by rw [G.symm]; exact hspoke e he⟩
    simp only [commonNbr, Finset.mem_filter]
    exact ⟨hmem, (hne e he).2.1, (hne e he).2.2, hredA e he, hredB e he⟩
  calc 5 = endpoints.card := endpoints_card.symm
    _ ≤ (commonNbr G (nbr G 51 2) 1 2 0).card := Finset.card_le_card hsub

/-- **The S42 exclusion follows from the K14 common-neighbour bound.**

The hypotheses are exactly the documented local facts of the placement after the
two open steps: the size of the colour-2 link at 51, the two centre spokes, the
five forced spokes, and the red placement edges from round 1 and 2 to the five
endpoints. -/
theorem excluded_of_K14 (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (hk14 : K14CommonBound G)
    (hcard : (nbr G 51 2).card = 14)
    (h1 : G.col 1 51 = 2) (h2 : G.col 2 51 = 2)
    (hspoke : ∀ e ∈ endpoints, G.col e 51 = 2)
    (hredA : ∀ e ∈ endpoints, G.col 1 e = 0)
    (hredB : ∀ e ∈ endpoints, G.col 2 e = 0) :
    False := by
  classical
  have hfive := five_common_red G hspoke hredA hredB
  have hmem1 : (1 : Fin 58) ∈ nbr G 51 2 := by
    simp only [nbr, Finset.mem_filter, Finset.mem_univ, true_and]
    exact ⟨by decide, (G.symm 51 1).trans h1⟩
  have hmem2 : (2 : Fin 58) ∈ nbr G 51 2 := by
    simp only [nbr, Finset.mem_filter, Finset.mem_univ, true_and]
    exact ⟨by decide, (G.symm 51 2).trans h2⟩
  have hfour := hk14 (nbr G 51 2) 2 0 hcard (nbr_two_avoid G hG 51 2)
    1 hmem1 2 hmem2 (by decide)
  omega

/-- **The S42 exclusion from the compiled local certificate plus the K14 bound.**

The five spokes come from `K58.S42.fiveSpokes_of_triangleFree` and the red
B-membership from `K58.S42.Inputs.redB`.  The only hypotheses beyond the compiled
local certificate are `hcard` (the size of the colour-2 link at 51), the two
centre spokes `h1`, `h2` (open step 2), the A-red-link field `hredA`, and the
K14 bound. -/
theorem excluded_of_inputs (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (hk14 : K14CommonBound G)
    (d : K58.S42.Inputs G.col)
    (hcard : (nbr G 51 2).card = 14)
    (h1 : G.col 1 51 = 2) (h2 : G.col 2 51 = 2)
    (hredA : ∀ e ∈ endpoints, G.col 1 e = 0) :
    False := by
  classical
  obtain ⟨s17, s30, s34, s44, s45⟩ := K58.S42.fiveSpokes_of_triangleFree G hG d
  have hspoke : ∀ e ∈ endpoints, G.col e 51 = 2 := by
    intro e he
    simp only [endpoints, Finset.mem_insert, Finset.mem_singleton] at he
    rcases he with rfl | rfl | rfl | rfl | rfl
    · exact s17
    · exact s30
    · exact s34
    · exact s44
    · exact s45
  have hredB : ∀ e ∈ endpoints, G.col 2 e = 0 := by
    intro e he
    refine d.redB e ?_
    simp only [endpoints, Finset.mem_insert, Finset.mem_singleton] at he
    rcases he with rfl | rfl | rfl | rfl | rfl <;> decide
  exact excluded_of_K14 G hG hk14 hcard h1 h2 hspoke hredA hredB

#print axioms K58.S42K14.nbr_two_avoid
#print axioms K58.S42K14.five_common_red
#print axioms K58.S42K14.excluded_of_K14
#print axioms K58.S42K14.excluded_of_inputs

end K58.S42K14
