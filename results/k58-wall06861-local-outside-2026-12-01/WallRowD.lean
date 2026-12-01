/-
Standalone structural corollaries used by the exact row-06861 CNF strengthening.
No parent or ledger statement is imported or asserted.
-/
import K58.LemmaD

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- Restricted outside-union form of the pairwise Lemma-D triple bound.
If the centre has exactly fifteen `c`-neighbours and both partners' `c`-
neighbourhoods lie in `Z_x ∪ U`, then their parts in `U` have union at least
four.  Pairwise non-`c` hypotheses are explicit; `U` need not be disjoint
from the centre neighbourhood. -/
theorem triple_restricted_outside_four
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x y z : V) (c : Fin 4)
    (hxy : x ≠ y) (hyz : y ≠ z) (hxz : x ≠ z)
    (hxyc : G.col x y ≠ c) (hyzc : G.col y z ≠ c) (hxzc : G.col x z ≠ c)
    (hxcard : (nbrs G x c).card = 15) (U : Finset V)
    (hy : nbrs G y c ⊆ nbrs G x c ∪ U)
    (hz : nbrs G z c ⊆ nbrs G x c ∪ U) :
    4 ≤ ((nbrs G y c ∩ U) ∪ (nbrs G z c ∩ U)).card := by
  classical
  let T := (nbrs G y c ∩ U) ∪ (nbrs G z c ∩ U)
  have hlow := triple_union_bound_58 G hG hV x y z c hxy hyz hxz hxyc hyzc hxzc
  rw [Finset.union_assoc] at hlow
  have hcover : nbrs G x c ∪ (nbrs G y c ∪ nbrs G z c) ⊆
      nbrs G x c ∪ T := by
    intro r hr
    simp only [Finset.mem_union] at hr ⊢
    rcases hr with hrx | (hry | hrz)
    · exact Or.inl hrx
    · by_cases hrx : r ∈ nbrs G x c
      · exact Or.inl hrx
      · have hru : r ∈ U := (Finset.mem_union.mp (hy hry)).resolve_left hrx
        apply Or.inr
        exact Finset.mem_union_left _ (Finset.mem_inter.mpr ⟨hry, hru⟩)
    · by_cases hrx : r ∈ nbrs G x c
      · exact Or.inl hrx
      · have hru : r ∈ U := (Finset.mem_union.mp (hz hrz)).resolve_left hrx
        apply Or.inr
        exact Finset.mem_union_right _ (Finset.mem_inter.mpr ⟨hrz, hru⟩)
  have hcard := Finset.card_le_card hcover
  have hu := Finset.card_union_le (nbrs G x c) T
  change 4 ≤ T.card
  omega

/-- The nontruncating outside-set form of `D₃` with a fifteen-point base.
The union over an arbitrary indexing type is the same biUnion used in the
CNF's global sender constraint. -/
theorem lemmaD_three_outside_nine
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x : V) (c : Fin 4)
    (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 3) (hxcard : (nbrs G x c).card = 15) :
    9 ≤ (D.biUnion (fun d => nbrs G (p d) c \ nbrs G x c)).card := by
  have hlow := lemmaD_three_58 G hG hV x c D p hD hDcard
  have hupper := card_union_partner_family_le (nbrs G x c) D
    (fun d => nbrs G (p d) c)
  omega

/-- Exact family form used by the row's global OR indicators.  Three
rainbow representatives are contained in an arbitrary sender family; after
enlarging to that family and restricting every neighbourhood to `U`, the
outside union still has at least nine points. -/
theorem lemmaD_three_family_restricted_nine
    {ι : Type*} [DecidableEq ι]
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x : V) (c : Fin 4)
    (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 3) (hxcard : (nbrs G x c).card = 15)
    (s : Finset ι) (sender : ι → V) (U : Finset V)
    (hrep : ∀ d ∈ D, ∃ i ∈ s, p d = sender i)
    (hsub : ∀ i ∈ s, nbrs G (sender i) c ⊆ nbrs G x c ∪ U) :
    9 ≤ (s.biUnion (fun i => nbrs G (sender i) c ∩ U)).card := by
  classical
  let T := s.biUnion (fun i => nbrs G (sender i) c ∩ U)
  have hlow := lemmaD_three_58 G hG hV x c D p hD hDcard
  have hcover : nbrs G x c ∪ D.biUnion (fun d => nbrs G (p d) c) ⊆
      nbrs G x c ∪ T := by
    intro r hr
    rw [Finset.mem_union] at hr ⊢
    rcases hr with hrx | hrD
    · exact Or.inl hrx
    · rw [Finset.mem_biUnion] at hrD
      obtain ⟨d, hd, hrp⟩ := hrD
      obtain ⟨i, hi, hpi⟩ := hrep d hd
      rw [hpi] at hrp
      by_cases hrx : r ∈ nbrs G x c
      · exact Or.inl hrx
      · have hru : r ∈ U :=
          (Finset.mem_union.mp (hsub i hi hrp)).resolve_left hrx
        apply Or.inr
        rw [Finset.mem_biUnion]
        exact ⟨i, hi, Finset.mem_inter.mpr ⟨hrp, hru⟩⟩
  have hcard := Finset.card_le_card hcover
  have hu := Finset.card_union_le (nbrs G x c) T
  change 9 ≤ T.card
  omega

#print axioms triple_restricted_outside_four
#print axioms lemmaD_three_outside_nine
#print axioms lemmaD_three_family_restricted_nine

end K58
