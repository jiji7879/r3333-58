import Mathlib
import K58.K14Cyc

/-!
The five-point `C5 + C5` consequences for the K14 link, and the exact residual
finite statement.
-/

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- **K14 structure with the five-cycle structure of all three link sets.**
In addition to `k14_structure_full`: the five-point sets `A ∪ B2` (colour-`d`
independent) and `B1 ∪ B2` (colour-`d` independent) are pairs of complementary
five-cycles in colours `0` and `c`, and `P` is a pair of complementary
five-cycles in colours `c` and `d`. -/
theorem k14_structure_C5
    (G : EdgeCol V 3) (hG : TriangleFree G) (hV : Fintype.card V = 14)
    {u v : V} (huv : u ≠ v) {P : Finset V} (hP : P.card = 5)
    (huP : u ∉ P) (hvP : v ∉ P)
    (hu0 : ∀ p ∈ P, G.col u p = 0) (hv0 : ∀ p ∈ P, G.col v p = 0)
    {c d : Fin 3} (hc0 : c ≠ 0) (hd0 : d ≠ 0) (hcd : c ≠ d)
    (htri : ∀ x : Fin 3, x = 0 ∨ x = c ∨ x = d) (huvc : G.col u v = c)
    (hindP : ∀ p ∈ P, ∀ q ∈ P, p ≠ q → G.col p q ≠ 0) :
    ∃ A B1 B2 : Finset V,
      A.card = 2 ∧ B1.card = 2 ∧ B2.card = 3 ∧
      (∀ w, w ∈ A ↔ w ∈ Finset.univ \ (insert u (insert v P)) ∧ G.col u w = c ∧ G.col v w = d) ∧
      (∀ w, w ∈ B1 ↔ w ∈ Finset.univ \ (insert u (insert v P)) ∧ G.col u w = d ∧ G.col v w = c) ∧
      (∀ w, w ∈ B2 ↔ w ∈ Finset.univ \ (insert u (insert v P)) ∧ G.col u w = d ∧ G.col v w = d) ∧
      nb3 G u 0 = P ∧ nb3 G v 0 = P ∧ nb3 G u d = B1 ∪ B2 ∧ nb3 G v d = A ∪ B2 ∧
      (∀ a ∈ A, ∀ a' ∈ A, a ≠ a' → G.col a a' = 0) ∧
      (∀ b ∈ B1, ∀ b' ∈ B1, b ≠ b' → G.col b b' = 0) ∧
      (∀ y ∈ B2, ∀ y' ∈ B2, y ≠ y' → G.col y y' ≠ d) ∧
      (∀ w ∈ A ∪ B2, ∀ w' ∈ A ∪ B2, w ≠ w' → G.col w w' ≠ d) ∧
      (∀ w ∈ B1 ∪ B2, ∀ w' ∈ B1 ∪ B2, w ≠ w' → G.col w w' ≠ d) ∧
      (∀ p ∈ P,
        (P.filter (fun q => q ≠ p ∧ G.col p q = c)).card = 2 ∧
        (P.filter (fun q => q ≠ p ∧ G.col p q = d)).card = 2) ∧
      (∀ p ∈ A ∪ B2,
        ((A ∪ B2).filter (fun q => q ≠ p ∧ G.col p q = 0)).card = 2 ∧
        ((A ∪ B2).filter (fun q => q ≠ p ∧ G.col p q = c)).card = 2) ∧
      (∀ p ∈ B1 ∪ B2,
        ((B1 ∪ B2).filter (fun q => q ≠ p ∧ G.col p q = 0)).card = 2 ∧
        ((B1 ∪ B2).filter (fun q => q ≠ p ∧ G.col p q = c)).card = 2) := by
  obtain ⟨A, B1, B2, h1, h2, h3, mA, mB1, mB2, hzu, hzv, hdu, hdv, hAcl, hB1cl, hB2ind,
    hAd, hBd⟩ := k14_structure_full G hG hV huv hP huP hvP hu0 hv0 hc0 hd0 hcd htri huvc
  have hcardA : (A ∪ B2).card = 5 := by
    have hd : Disjoint A B2 := by
      rw [Finset.disjoint_left]
      intro w hw hw'
      exact hcd (((mA w).mp hw).2.1.symm.trans ((mB2 w).mp hw').2.1)
    rw [Finset.card_union_of_disjoint hd, h1, h3]
  have hcardB : (B1 ∪ B2).card = 5 := by
    have hd : Disjoint B1 B2 := by
      rw [Finset.disjoint_left]
      intro w hw hw'
      exact hcd (((mB1 w).mp hw).2.2.symm.trans ((mB2 w).mp hw').2.2)
    rw [Finset.card_union_of_disjoint hd, h2, h3]
  have hPA : ∀ p ∈ A ∪ B2,
      ((A ∪ B2).filter (fun q => q ≠ p ∧ G.col p q = 0)).card = 2 ∧
      ((A ∪ B2).filter (fun q => q ≠ p ∧ G.col p q = c)).card = 2 :=
    five_set_cycle_at G hG hcardA hc0 hd0 hcd htri hAd
  have hPB : ∀ p ∈ B1 ∪ B2,
      ((B1 ∪ B2).filter (fun q => q ≠ p ∧ G.col p q = 0)).card = 2 ∧
      ((B1 ∪ B2).filter (fun q => q ≠ p ∧ G.col p q = c)).card = 2 :=
    five_set_cycle_at G hG hcardB hc0 hd0 hcd htri hBd
  have hPP : ∀ p ∈ P,
      (P.filter (fun q => q ≠ p ∧ G.col p q = c)).card = 2 ∧
      (P.filter (fun q => q ≠ p ∧ G.col p q = d)).card = 2 :=
    five_set_cycle G hG hP hindP hcd htri
  exact ⟨A, B1, B2, h1, h2, h3, mA, mB1, mB2, hzu, hzv, hdu, hdv, hAcl, hB1cl, hB2ind,
    hAd, hBd, hPP, hPA, hPB⟩

end K58

#print axioms K58.k14_structure_C5
