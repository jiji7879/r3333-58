import K58.Marking
import K58.RefinedRainbow

namespace K58.ForcedCore

open K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- At a two-colour centre, a 20-point triple union leaves a critical passive
colour.  The union may have any smaller size; the same proof then gives an
even stronger lower bound. -/
theorem fifteen_of_union_twenty
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p q : V) (c d e f : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e)
    (hU : ((nbrs G x c ∪ nbrs G p c) ∪ nbrs G q c).card ≤ 20) :
    15 ≤ deg G x f := by
  classical
  let X := nbrs G x c
  let P := nbrs G p c
  let Q := nbrs G q c
  let O := (P \ X) ∪ (Q \ X)
  have hslack := lemmaD_refined_pair_slack_58 G hG hV x p q c d e f
    hxp hxq hxpc hxqc hdc hec hde hfc hfd hfe
  have hXO : X ∪ O = (X ∪ P) ∪ Q := by
    ext v
    simp only [X, O, P, Q, Finset.mem_union, Finset.mem_sdiff]
    tauto
  have hdisj : Disjoint X O := by
    rw [Finset.disjoint_left]
    intro v hvX hvO
    rcases Finset.mem_union.mp hvO with hv | hv
    · exact (Finset.mem_sdiff.mp hv).2 hvX
    · exact (Finset.mem_sdiff.mp hv).2 hvX
  have hcard := Finset.card_union_of_disjoint hdisj
  rw [hXO] at hcard
  change ((X ∪ P) ∪ Q).card ≤ 20 at hU
  change 35 ≤ X.card + deg G x f + O.card at hslack
  omega

/-- The forced critical passive arm has one of the two named catalogue shapes,
with literal host colours (no outstanding colour permutation). -/
theorem pinnedArm_of_union_twenty
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p q : V) (c d e f : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e)
    (hU : ((nbrs G x c ∪ nbrs G p c) ∪ nbrs G q c).card ≤ 20) :
    ∃ t : Bool, PinnedArm G x f (deg G x f) t := by
  have h15 := fifteen_of_union_twenty G hG hV x p q c d e f
    hxp hxq hxpc hxqc hdc hec hde hfc hfd hfe hU
  have h16 := deg_le_sixteen G hG x f
  exact critical_arm_pinned G hG x f (by omega)

private theorem sum_four_colours (c d e f : Fin 4)
    (hcd : c ≠ d) (hce : c ≠ e) (hcf : c ≠ f)
    (hde : d ≠ e) (hdf : d ≠ f) (hef : e ≠ f) (F : Fin 4 → ℕ) :
    ∑ a : Fin 4, F a = F c + F d + F e + F f := by
  classical
  have huniv : ({c,d,e,f} : Finset (Fin 4)) = Finset.univ := by
    apply Finset.eq_univ_of_card
    simp [Finset.card_insert_of_notMem, hcd, hce, hcf, hde, hdf, hef]
  rw [← huniv]
  simp [hcd, hce, hcf, hde, hdf, hef, add_left_comm, add_comm]

/-- At the equal-colour centre, a two-point outside neighbourhood of either
sender is enough to cap that colour by 13.  Among the other two colours at
least one is critical; this is the fixed-centre alternative to rotating the
rainbow centre. -/
theorem critical_disjunction_of_equal_colours
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p : V) (c d e f : Fin 4)
    (hxp : x ≠ p)
    (hxpc : G.col x p = d) (hdc : d ≠ c)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e)
    (hec : e ≠ c) (hed : e ≠ d)
    (hZ : deg G x c = 15)
    (houtside : (nbrs G p c \ nbrs G x c).card ≤ 2) :
    15 ≤ deg G x e ∨ 15 ≤ deg G x f := by
  classical
  have hD : ∀ a ∈ ({d} : Finset (Fin 4)),
      a ≠ c ∧ x ≠ (fun _ : Fin 4 => p) a ∧ G.col x ((fun _ : Fin 4 => p) a) = a := by
    intro a ha
    rw [Finset.mem_singleton] at ha
    subst a
    exact ⟨hdc, hxp, hxpc⟩
  have hb := lemmaD_refined_outside G hG x c {d} (fun _ => p) hD
  have hbound : deg G x d ≤ 13 := by
    simp only [Finset.sum_singleton, Finset.singleton_biUnion,
      Finset.card_singleton, Nat.mul_one] at hb
    omega
  have hsum := sum_deg G x
  rw [sum_four_colours c d e f (Ne.symm hdc) (Ne.symm hec) (Ne.symm hfc)
    (Ne.symm hed) (Ne.symm hfd) (Ne.symm hfe) (fun a => deg G x a), hV] at hsum
  omega

/-- The critical colour in the preceding disjunction is a named catalogue arm. -/
theorem pinnedArm_disjunction_of_equal_colours
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p : V) (c d e f : Fin 4)
    (hxp : x ≠ p)
    (hxpc : G.col x p = d) (hdc : d ≠ c)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e)
    (hec : e ≠ c) (hed : e ≠ d)
    (hZ : deg G x c = 15)
    (houtside : (nbrs G p c \ nbrs G x c).card ≤ 2) :
    (∃ t : Bool, PinnedArm G x e (deg G x e) t) ∨
      (∃ t : Bool, PinnedArm G x f (deg G x f) t) := by
  have hcrit := critical_disjunction_of_equal_colours G hG hV x p c d e f
    hxp hxpc hdc hfc hfd hfe hec hed hZ houtside
  have he16 := deg_le_sixteen G hG x e
  have hf16 := deg_le_sixteen G hG x f
  rcases hcrit with he | hf
  · exact Or.inl (critical_arm_pinned G hG x e (by omega))
  · exact Or.inr (critical_arm_pinned G hG x f (by omega))

#print axioms K58.ForcedCore.fifteen_of_union_twenty
#print axioms K58.ForcedCore.pinnedArm_of_union_twenty
#print axioms K58.ForcedCore.critical_disjunction_of_equal_colours
#print axioms K58.ForcedCore.pinnedArm_disjunction_of_equal_colours

end K58.ForcedCore
