/-
Single-sender residual consequences of the refined endpoint partition.
This file is independent of Theorem C and of every frozen-parent object.
-/
import K58.LemmaD

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- The refined endpoint part is contained in the partner's outside
neighbourhood.  The diagonal colour is irrelevant: all hypotheses used here
are off-diagonal neighbourhood memberships. -/
lemma cpart_subset_outside (G : EdgeCol V 4) {x p : V} (c : Fin 4)
    (hc : G.col x p ≠ c) :
    nbrs G x (G.col x p) ∩ nbrs G p c ⊆
      nbrs G p c \ nbrs G x c := by
  intro r hr
  have hr' := Finset.mem_inter.mp hr
  have hxd : G.col x r = G.col x p := (mem_nbrs.mp hr'.1).2
  refine Finset.mem_sdiff.mpr ⟨hr'.2, ?_⟩
  intro hrc
  exact hc (by rw [← hxd, (mem_nbrs.mp hrc).2])

/-- **Single-sender residual bound.**  Let `d = col(x,p) ≠ c`.  Outside
`c`-neighbours of `p` whose edge from `x` does not have colour `d` are an
additional penalty in the attachment bound, not slack.  In particular this
strictly strengthens the coarse inequality obtained by deleting the third
term on the left. -/
theorem degree_add_overlap_add_residual_le (G : EdgeCol V 4)
    (hG : TriangleFree G) {x p : V} (hxp : x ≠ p) (c : Fin 4)
    (hc : G.col x p ≠ c) :
    deg G x (G.col x p) + (nbrs G p c ∩ nbrs G x c).card +
        ((nbrs G p c \ nbrs G x c) \ nbrs G x (G.col x p)).card ≤
      11 + (nbrs G p c).card := by
  classical
  set C : Finset V := nbrs G x (G.col x p) ∩ nbrs G p c with hC
  set O : Finset V := nbrs G p c \ nbrs G x c with hO
  set R : Finset V := O \ nbrs G x (G.col x p) with hR
  have hCsub : C ⊆ O := by
    rw [hC, hO]
    exact cpart_subset_outside G c hc
  have hdiff : O \ C = R := by
    ext r
    simp only [hC, hO, hR, Finset.mem_sdiff, Finset.mem_inter]
    tauto
  have hsplit := Finset.card_sdiff_add_card_inter O C
  have hOC : O ∩ C = C := Finset.inter_eq_right.mpr hCsub
  rw [hOC, hdiff] at hsplit
  have hend := degree_le_eleven_add_cpart G hG hxp c hc
  have hpartner := Finset.card_sdiff_add_card_inter (nbrs G p c) (nbrs G x c)
  rw [← hC] at hend
  rw [← hO] at hpartner
  dsimp only [R] at hsplit ⊢
  omega

/-- The degree cap turns the residual bound into a nontruncating `27` bound.
The residual term makes this stronger than `degree + overlap ≤ 27`. -/
theorem degree_add_overlap_add_residual_le_twenty_seven (G : EdgeCol V 4)
    (hG : TriangleFree G) {x p : V} (hxp : x ≠ p) (c : Fin 4)
    (hc : G.col x p ≠ c) :
    deg G x (G.col x p) + (nbrs G p c ∩ nbrs G x c).card +
        ((nbrs G p c \ nbrs G x c) \ nbrs G x (G.col x p)).card ≤ 27 := by
  have h := degree_add_overlap_add_residual_le G hG hxp c hc
  have hp : (nbrs G p c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG p c
  omega

/-- At a critical central colour, common `c`-neighbours and residual outside
neighbours together number at most twelve. -/
theorem critical_overlap_add_residual_le_twelve (G : EdgeCol V 4)
    (hG : TriangleFree G) {x p : V} (hxp : x ≠ p) (c : Fin 4)
    (hc : G.col x p ≠ c) (hcrit : 15 ≤ deg G x (G.col x p)) :
    (nbrs G p c ∩ nbrs G x c).card +
        ((nbrs G p c \ nbrs G x c) \ nbrs G x (G.col x p)).card ≤ 12 := by
  have h := degree_add_overlap_add_residual_le_twenty_seven G hG hxp c hc
  omega

/-- At central degree sixteen, the corresponding overlap-plus-residual total
is at most eleven. -/
theorem degree_sixteen_overlap_add_residual_le_eleven (G : EdgeCol V 4)
    (hG : TriangleFree G) {x p : V} (hxp : x ≠ p) (c : Fin 4)
    (hc : G.col x p ≠ c) (hdeg : 16 ≤ deg G x (G.col x p)) :
    (nbrs G p c ∩ nbrs G x c).card +
        ((nbrs G p c \ nbrs G x c) \ nbrs G x (G.col x p)).card ≤ 11 := by
  have h := degree_add_overlap_add_residual_le_twenty_seven G hG hxp c hc
  omega

/-- **Tightness forces the colours of all outside points.**  Equality in the
coarse single-sender bound implies that every point of `Z_p \ Z_x` is joined
to `x` in the partner colour, so the whole outside set is exactly the refined
endpoint part. -/
theorem outside_eq_cpart_of_tight (G : EdgeCol V 4)
    (hG : TriangleFree G) {x p : V} (hxp : x ≠ p) (c : Fin 4)
    (hc : G.col x p ≠ c)
    (htight : deg G x (G.col x p) + (nbrs G p c ∩ nbrs G x c).card =
      11 + (nbrs G p c).card) :
    nbrs G p c \ nbrs G x c = nbrs G x (G.col x p) ∩ nbrs G p c := by
  classical
  set O : Finset V := nbrs G p c \ nbrs G x c with hO
  set C : Finset V := nbrs G x (G.col x p) ∩ nbrs G p c with hC
  set R : Finset V := O \ nbrs G x (G.col x p) with hR
  have h := degree_add_overlap_add_residual_le G hG hxp c hc
  have hRzero : R.card = 0 := by
    rw [← hR] at h
    omega
  have hout : O ⊆ nbrs G x (G.col x p) := by
    intro r hr
    by_contra hnr
    have hrR : r ∈ R := Finset.mem_sdiff.mpr ⟨hr, hnr⟩
    rw [Finset.card_eq_zero.mp hRzero] at hrR
    simp at hrR
  apply Finset.Subset.antisymm
  · intro r hr
    rw [hC]
    exact Finset.mem_inter.mpr ⟨hout hr, (Finset.mem_sdiff.mp hr).1⟩
  · rw [hC, hO]
    exact cpart_subset_outside G c hc

/-- On the numerical boundary `degree + overlap = 27`, the partner has
sixteen `c`-neighbours and every point outside the centre's neighbourhood is
in the refined endpoint part. -/
theorem partner_sixteen_and_outside_eq_cpart_of_boundary (G : EdgeCol V 4)
    (hG : TriangleFree G) {x p : V} (hxp : x ≠ p) (c : Fin 4)
    (hc : G.col x p ≠ c)
    (hboundary : deg G x (G.col x p) + (nbrs G p c ∩ nbrs G x c).card = 27) :
    (nbrs G p c).card = 16 ∧
      nbrs G p c \ nbrs G x c = nbrs G x (G.col x p) ∩ nbrs G p c := by
  have hp : (nbrs G p c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG p c
  have h := degree_add_overlap_add_residual_le G hG hxp c hc
  have htight : deg G x (G.col x p) + (nbrs G p c ∩ nbrs G x c).card =
      11 + (nbrs G p c).card := by
    omega
  have hp16 : (nbrs G p c).card = 16 := by omega
  exact ⟨hp16, outside_eq_cpart_of_tight G hG hxp c hc htight⟩

#print axioms K58.cpart_subset_outside
#print axioms K58.degree_add_overlap_add_residual_le
#print axioms K58.degree_add_overlap_add_residual_le_twenty_seven
#print axioms K58.critical_overlap_add_residual_le_twelve
#print axioms K58.degree_sixteen_overlap_add_residual_le_eleven
#print axioms K58.outside_eq_cpart_of_tight
#print axioms K58.partner_sixteen_and_outside_eq_cpart_of_boundary

end K58
