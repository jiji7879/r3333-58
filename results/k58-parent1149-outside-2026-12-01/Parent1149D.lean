/-
Exact outside-union corollaries used for the row-00457 parent-1149 encoding.
This file contains no parent ledger or frozen-cover assertion.
-/
import K58.LemmaD

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- At K58, any three distinct pairwise non-`c`-joined vertices have at
least three points in the union of the two outer differences from the
centre's `c`-neighbourhood.  This is the contrapositive numerical form of
`no_two_near_copy`; no colour distinctness or base-cardinality hypothesis is
needed. -/
theorem triple_outside_three
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x y z : V) (c : Fin 4)
    (hxy : x ≠ y) (hyz : y ≠ z) (hxz : x ≠ z)
    (hxyc : G.col x y ≠ c) (hyzc : G.col y z ≠ c)
    (hxzc : G.col x z ≠ c) :
    3 ≤ ((nbrs G y c \ nbrs G x c) ∪
      (nbrs G z c \ nbrs G x c)).card := by
  by_contra h
  have hle : ((nbrs G y c \ nbrs G x c) ∪
      (nbrs G z c \ nbrs G x c)).card ≤ 2 := by omega
  exact no_two_near_copy G hG hV x y z c hxy hyz hxz
    hxyc hyzc hxzc hle

/-- Restricted form of `triple_outside_three`.  If the two partner
neighbourhoods are contained in `Z_x ∪ U`, the same three points can be
found after restriction to `U`.  `U` need not be disjoint from `Z_x`. -/
theorem triple_restricted_outside_three
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x y z : V) (c : Fin 4)
    (hxy : x ≠ y) (hyz : y ≠ z) (hxz : x ≠ z)
    (hxyc : G.col x y ≠ c) (hyzc : G.col y z ≠ c)
    (hxzc : G.col x z ≠ c) (U : Finset V)
    (hy : nbrs G y c ⊆ nbrs G x c ∪ U)
    (hz : nbrs G z c ⊆ nbrs G x c ∪ U) :
    3 ≤ ((nbrs G y c ∩ U) ∪ (nbrs G z c ∩ U)).card := by
  classical
  have hthree := triple_outside_three G hG hV x y z c
    hxy hyz hxz hxyc hyzc hxzc
  have hsub : (nbrs G y c \ nbrs G x c) ∪
      (nbrs G z c \ nbrs G x c) ⊆
      (nbrs G y c ∩ U) ∪ (nbrs G z c ∩ U) := by
    intro r hr
    rw [Finset.mem_union] at hr ⊢
    rcases hr with hry | hrz
    · left
      have hry' := Finset.mem_sdiff.mp hry
      have hru : r ∈ U :=
        (Finset.mem_union.mp (hy hry'.1)).resolve_left hry'.2
      exact Finset.mem_inter.mpr ⟨hry'.1, hru⟩
    · right
      have hrz' := Finset.mem_sdiff.mp hrz
      have hru : r ∈ U :=
        (Finset.mem_union.mp (hz hrz'.1)).resolve_left hrz'.2
      exact Finset.mem_inter.mpr ⟨hrz'.1, hru⟩
  have hc := Finset.card_le_card hsub
  omega

/-- With a sixteen-point centre neighbourhood, three rainbow partners have
at least eight points in their outside-difference union at K58. -/
theorem lemmaD_three_outside_eight
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x : V) (c : Fin 4)
    (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 3) (hxcard : (nbrs G x c).card = 16) :
    8 ≤ (D.biUnion (fun d => nbrs G (p d) c \ nbrs G x c)).card := by
  have hlow := lemmaD_three_58 G hG hV x c D p hD hDcard
  have hupper := card_union_partner_family_le (nbrs G x c) D
    (fun d => nbrs G (p d) c)
  omega

/-- Candidate-set restriction of the rainbow-triple eight-point outside
bound.  This is the exact structural form behind the guarded D3 CNF
constraints; active colours, off-diagonal partners and the size-three
hypothesis are retained explicitly. -/
theorem lemmaD_three_restricted_outside_eight
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x : V) (c : Fin 4)
    (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 3) (hxcard : (nbrs G x c).card = 16)
    (U : Finset V)
    (hsub : ∀ d ∈ D, nbrs G (p d) c ⊆ nbrs G x c ∪ U) :
    8 ≤ (D.biUnion (fun d => nbrs G (p d) c ∩ U)).card := by
  classical
  have hlow := lemmaD_three_58 G hG hV x c D p hD hDcard
  have hcover : nbrs G x c ∪ D.biUnion (fun d => nbrs G (p d) c) ⊆
      nbrs G x c ∪ D.biUnion (fun d => nbrs G (p d) c ∩ U) := by
    intro r hr
    rw [Finset.mem_union] at hr ⊢
    rcases hr with hrx | hrD
    · exact Or.inl hrx
    · rw [Finset.mem_biUnion] at hrD
      obtain ⟨d, hd, hrp⟩ := hrD
      by_cases hrx : r ∈ nbrs G x c
      · exact Or.inl hrx
      · have hru : r ∈ U :=
          (Finset.mem_union.mp (hsub d hd hrp)).resolve_left hrx
        right
        rw [Finset.mem_biUnion]
        exact ⟨d, hd, Finset.mem_inter.mpr ⟨hrp, hru⟩⟩
  have hc := Finset.card_le_card hcover
  have hu := Finset.card_union_le (nbrs G x c)
    (D.biUnion (fun d => nbrs G (p d) c ∩ U))
  omega

/-- Thirteen finite sets whose pairwise unions have at least three points
have total size at least twenty-five.  If no small set exists the total is
at least 26; a singleton forces the other twelve sizes to be at least two;
an empty set forces them to be at least three.  The singleton case is sharp. -/
theorem sum_cards_twenty_five_of_pairwise_union_three
    {ι W : Type*} [DecidableEq ι] [DecidableEq W]
    (S : Finset ι) (O : ι → Finset W) (hS : S.card = 13)
    (hpair : ∀ i ∈ S, ∀ j ∈ S, i ≠ j →
      3 ≤ ((O i) ∪ (O j)).card) :
    25 ≤ ∑ i ∈ S, (O i).card := by
  classical
  by_cases hall : ∀ i ∈ S, 2 ≤ (O i).card
  · have hsum : 26 ≤ ∑ i ∈ S, (O i).card := by
      calc
        26 = 2 * S.card := by omega
        _ = ∑ _i ∈ S, (2 : ℕ) := by simp [Nat.mul_comm]
        _ ≤ ∑ i ∈ S, (O i).card := Finset.sum_le_sum hall
    omega
  · push_neg at hall
    obtain ⟨i, hi, hsmall⟩ := hall
    have hile : (O i).card ≤ 1 := by omega
    have herase : (S.erase i).card = 12 := by
      rw [Finset.card_erase_of_mem hi, hS]
    by_cases hzero : (O i).card = 0
    · have hlarge : ∀ j ∈ S.erase i, 3 ≤ (O j).card := by
        intro j hj
        have hjS := Finset.mem_of_mem_erase hj
        have hji : j ≠ i := (Finset.mem_erase.mp hj).1
        have h := hpair i hi j hjS (Ne.symm hji)
        have hu := Finset.card_union_le (O i) (O j)
        omega
      have hothers : 36 ≤ ∑ j ∈ S.erase i, (O j).card := by
        calc
          36 = 3 * (S.erase i).card := by omega
          _ = ∑ _j ∈ S.erase i, (3 : ℕ) := by simp [Nat.mul_comm]
          _ ≤ ∑ j ∈ S.erase i, (O j).card := Finset.sum_le_sum hlarge
      have hsplit : (∑ j ∈ S.erase i, (O j).card) + (O i).card =
        ∑ j ∈ S, (O j).card := Finset.sum_erase_add _ _ hi
      omega
    · have hone : (O i).card = 1 := by omega
      have hlarge : ∀ j ∈ S.erase i, 2 ≤ (O j).card := by
        intro j hj
        have hjS := Finset.mem_of_mem_erase hj
        have hji : j ≠ i := (Finset.mem_erase.mp hj).1
        have h := hpair i hi j hjS (Ne.symm hji)
        have hu := Finset.card_union_le (O i) (O j)
        omega
      have hothers : 24 ≤ ∑ j ∈ S.erase i, (O j).card := by
        calc
          24 = 2 * (S.erase i).card := by omega
          _ = ∑ _j ∈ S.erase i, (2 : ℕ) := by simp [Nat.mul_comm]
          _ ≤ ∑ j ∈ S.erase i, (O j).card := Finset.sum_le_sum hlarge
      have hsplit : (∑ j ∈ S.erase i, (O j).card) + (O i).card =
        ∑ j ∈ S, (O j).card := Finset.sum_erase_add _ _ hi
      omega

/-- Aggregate incidence form for thirteen Lemma-D partners.  The hypotheses
are exactly those needed to apply `triple_restricted_outside_three` to every
pair.  In the parent-1149 constellation this gives at least 25 incidences
between the thirteen partners and their restricted outside neighbourhoods. -/
theorem outside_sender_family_incidence_twenty_five
    {ι : Type*} [DecidableEq ι]
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (S : Finset ι) (sender : ι → V)
    (hS : S.card = 13) (x : V) (c : Fin 4) (U : Finset V)
    (hx : ∀ i ∈ S, x ≠ sender i)
    (hsep : ∀ i ∈ S, ∀ j ∈ S, i ≠ j → sender i ≠ sender j)
    (hxc : ∀ i ∈ S, G.col x (sender i) ≠ c)
    (hpairc : ∀ i ∈ S, ∀ j ∈ S, i ≠ j →
      G.col (sender i) (sender j) ≠ c)
    (hsub : ∀ i ∈ S, nbrs G (sender i) c ⊆ nbrs G x c ∪ U) :
    25 ≤ ∑ i ∈ S, (nbrs G (sender i) c ∩ U).card := by
  apply sum_cards_twenty_five_of_pairwise_union_three S
    (fun i => nbrs G (sender i) c ∩ U) hS
  intro i hi j hj hij
  exact triple_restricted_outside_three G hG hV x (sender i) (sender j) c
    (hx i hi) (hsep i hi j hj hij) (hx j hj)
    (hxc i hi) (hpairc i hi j hj hij) (hxc j hj) U
    (hsub i hi) (hsub j hj)

#print axioms triple_outside_three
#print axioms triple_restricted_outside_three
#print axioms lemmaD_three_outside_eight
#print axioms lemmaD_three_restricted_outside_eight
#print axioms sum_cards_twenty_five_of_pairwise_union_three
#print axioms outside_sender_family_incidence_twenty_five

end K58
