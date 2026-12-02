import K58.LemmaDSingleSender
import K58.RefinedRainbow
import K58.Mixture

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- The exact degree profile induced by the attached pb58 encoder. -/
def AttachedDegrees (G : EdgeCol V 4) : Prop :=
  ∀ x, deg G x 0 = 15 ∧ ∀ c : Fin 4, c ≠ 0 → deg G x c = 14

/-- One colour per edge and the attached upper caps force exact degrees. -/
theorem attachedDegrees_of_caps (G : EdgeCol V 4) (hV : Fintype.card V = 58)
    (hred : ∀ x, deg G x 0 ≤ 15)
    (hother : ∀ x c, c ≠ 0 → deg G x c ≤ 14) : AttachedDegrees G := by
  intro x
  have hs := sum_deg G x
  rw [Fin.sum_univ_four, hV] at hs
  have h1 := hother x 1 (by decide)
  have h2 := hother x 2 (by decide)
  have h3 := hother x 3 (by decide)
  have h0 := hred x
  have hd0 : deg G x 0 = 15 := by omega
  refine ⟨hd0, ?_⟩
  intro c hc
  have hcases : c = 1 ∨ c = 2 ∨ c = 3 := by
    fin_cases c <;> simp_all
  rcases hcases with rfl | rfl | rfl <;> omega

/-- Refined endpoint lower bound, with its numerical attached-profile form. -/
theorem cpart_lower_attached (G : EdgeCol V 4) (hG : TriangleFree G)
    (hP : AttachedDegrees G) {x p : V} (hxp : x ≠ p) (c : Fin 4)
    (hc : G.col x p ≠ c) :
    (if G.col x p = 0 then 4 else 3) ≤
      (nbrs G x (G.col x p) ∩ nbrs G p c).card := by
  have h := degree_le_eleven_add_cpart G hG hxp c hc
  by_cases hd : G.col x p = 0
  · have hdeg : deg G x (G.col x p) = 15 := by rw [hd]; exact (hP x).1
    simp [hd] at h hdeg ⊢
    omega
  · have hdeg : deg G x (G.col x p) = 14 := (hP x).2 _ hd
    simp [hd] at h hdeg ⊢
    omega

/-- The same endpoint part is the intersection of two distinct colour classes. -/
theorem cpart_upper_attached (G : EdgeCol V 4) (hG : TriangleFree G)
    {x p : V} (c : Fin 4) (hc : G.col x p ≠ c) :
    (nbrs G x (G.col x p) ∩ nbrs G p c).card ≤ 5 := by
  simpa [nbr, nbrs] using mixture G hG x p (G.col x p) c hc

/-- Nontruncating common-codegree bound for an edge of colour different from c. -/
theorem common_codegree_bound (G : EdgeCol V 4) (hG : TriangleFree G)
    {x p : V} (hxp : x ≠ p) (c : Fin 4) (hc : G.col x p ≠ c) :
    (nbrs G x c ∩ nbrs G p c).card + deg G x (G.col x p) ≤
      11 + deg G p c := by
  rw [deg_eq_card_nbrs G p c, Finset.inter_comm]
  have h := degree_add_overlap_add_residual_le G hG hxp c hc
  omega

/-- A red edge has at most ten common neighbours in each non-red colour. -/
theorem red_edge_nonred_codegree_le_ten (G : EdgeCol V 4) (hG : TriangleFree G)
    (hP : AttachedDegrees G) {x p : V} (hxp : x ≠ p) (c : Fin 4)
    (hc0 : c ≠ 0) (hxp0 : G.col x p = 0) :
    (nbrs G x c ∩ nbrs G p c).card ≤ 10 := by
  have hc : G.col x p ≠ c := by rw [hxp0]; exact Ne.symm hc0
  have h := common_codegree_bound G hG hxp c hc
  have hd : deg G x (G.col x p) = 15 := by rw [hxp0]; exact (hP x).1
  have hp : deg G p c = 14 := (hP p).2 c hc0
  omega

/-- Every non-red edge has red codegree at most twelve. -/
theorem nonred_edge_red_codegree_le_twelve (G : EdgeCol V 4) (hG : TriangleFree G)
    (hP : AttachedDegrees G) {x p : V} (hxp : x ≠ p)
    (hxp0 : G.col x p ≠ 0) :
    (nbrs G x 0 ∩ nbrs G p 0).card ≤ 12 := by
  have h := common_codegree_bound G hG hxp 0 hxp0
  have hd : deg G x (G.col x p) = 14 := (hP x).2 _ hxp0
  have hp : deg G p 0 = 15 := (hP p).1
  omega

/-- Between distinct non-red colours, every edge has codegree at most eleven. -/
theorem nonred_edge_nonred_codegree_le_eleven (G : EdgeCol V 4)
    (hG : TriangleFree G) (hP : AttachedDegrees G) {x p : V} (hxp : x ≠ p)
    (c : Fin 4) (hc0 : c ≠ 0) (hxp0 : G.col x p ≠ 0)
    (hc : G.col x p ≠ c) :
    (nbrs G x c ∩ nbrs G p c).card ≤ 11 := by
  have h := common_codegree_bound G hG hxp c hc
  have hd : deg G x (G.col x p) = 14 := (hP x).2 _ hxp0
  have hp : deg G p c = 14 := (hP p).2 c hc0
  omega

/-- The old codegree-14 exclusion is subsumed by the sharper bound above. -/
theorem nonred_edge_red_codegree_ne_fourteen (G : EdgeCol (Fin 58) 4)
    (hG : TriangleFree G) (hP : AttachedDegrees G) {x p : Fin 58}
    (hxp : x ≠ p) (hxp0 : G.col x p ≠ 0) :
    (nbrs G x 0 ∩ nbrs G p 0).card ≠ 14 := by
  have h := nonred_edge_red_codegree_le_twelve G hG hP hxp hxp0
  omega

/-- Every rainbow partner pair adds at least six points outside the base link. -/
theorem pair_outside_ge_six_attached (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (hP : AttachedDegrees G)
    (x p q : V) (c d e f : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e) :
    6 ≤ ((nbrs G p c \ nbrs G x c) ∪ (nbrs G q c \ nbrs G x c)).card := by
  have h := lemmaD_refined_pair_slack_58 G hG hV x p q c d e f
    hxp hxq hxpc hxqc hdc hec hde hfc hfd hfe
  by_cases hc0 : c = 0
  · subst c
    have hz : (nbrs G x 0).card = 15 := by rw [← deg_eq_card_nbrs]; exact (hP x).1
    have hf : deg G x f = 14 := (hP x).2 f hfc
    omega
  · have hz : (nbrs G x c).card = 14 := by
      rw [← deg_eq_card_nbrs]; exact (hP x).2 c hc0
    by_cases hf0 : f = 0
    · subst f
      have hf : deg G x 0 = 15 := (hP x).1
      omega
    · have hf : deg G x f = 14 := (hP x).2 f hf0
      omega

/-- With non-red base and passive colours, the pair adds at least seven points. -/
theorem pair_outside_ge_seven_of_two_nonred (G : EdgeCol V 4)
    (hG : TriangleFree G) (hV : Fintype.card V = 58) (hP : AttachedDegrees G)
    (x p q : V) (c d e f : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e)
    (hc0 : c ≠ 0) (hf0 : f ≠ 0) :
    7 ≤ ((nbrs G p c \ nbrs G x c) ∪ (nbrs G q c \ nbrs G x c)).card := by
  have h := lemmaD_refined_pair_slack_58 G hG hV x p q c d e f
    hxp hxq hxpc hxqc hdc hec hde hfc hfd hfe
  have hz : (nbrs G x c).card = 14 := by
    rw [← deg_eq_card_nbrs]; exact (hP x).2 c hc0
  have hf : deg G x f = 14 := (hP x).2 f hf0
  omega

#print axioms K58.attachedDegrees_of_caps
#print axioms K58.cpart_lower_attached
#print axioms K58.cpart_upper_attached
#print axioms K58.common_codegree_bound
#print axioms K58.red_edge_nonred_codegree_le_ten
#print axioms K58.nonred_edge_red_codegree_le_twelve
#print axioms K58.nonred_edge_nonred_codegree_le_eleven
#print axioms K58.nonred_edge_red_codegree_ne_fourteen
#print axioms K58.pair_outside_ge_six_attached
#print axioms K58.pair_outside_ge_seven_of_two_nonred

end K58
