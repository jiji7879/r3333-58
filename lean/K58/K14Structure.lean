import K58.K14Base

/-!
Member m3, swarm smx6q0vta: strengthened K14 link structure.

Builds on `K14Base` (= m1's `K14Link.lean`, swarm smx6oh1f4) and derives the
facts that the residual finite analysis needs:

* `nb3_zero_eq_of_five`      : a point colour-0 adjacent to all of a five-point
                               `P` has exactly `P` as its colour-0 class.
* `nb3_d_subset`             : B1 ∪ B2 is exactly the colour-`d` class of `u`,
                               A ∪ B2 exactly the colour-`d` class of `v`.
* `k14_structure_full`       : the full two-colour description of the residual
                               seven points A, B1, B2, the equality of the
                               colour-classes, and the `d`-independence of
                               A ∪ B2 and B1 ∪ B2.

No `sorry`, no `native_decide`, no new axiom.
-/

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- A point `u` colour-`0` adjacent to all five points of a set `P` (with `u ∉ P`)
has colour-`0` degree exactly `P`: the degree cap `≤ 5` is attained. -/
theorem nb3_zero_eq_of_five (G : EdgeCol V 3) (hG : TriangleFree G) {u : V} {P : Finset V}
    (hP : P.card = 5) (huP : u ∉ P) (hu0 : ∀ p ∈ P, G.col u p = 0) :
    nb3 G u 0 = P := by
  have hsub : P ⊆ nb3 G u 0 := by
    intro p hp
    rw [mem_nb3]
    exact ⟨fun h => huP (h ▸ hp), hu0 p hp⟩
  exact (Finset.eq_of_subset_of_card_le hsub (by rw [hP]; exact deg3_le_five G hG u 0)).symm

/-- **Full K14 structure.**  In a triangle-free three-colouring of a fourteen-point
set, two distinct points `u`, `v` that are both colour-`0` adjacent to a five-point
set `P` (with `u, v ∉ P`) force:

* the remaining seven points split into classes `A`, `B1`, `B2` of sizes `2, 2, 3`;
* membership is decided by the two colours on `u` and `v` (both colours are pinned);
* the colour-`d` class of `u` is exactly `B1 ∪ B2`, that of `v` exactly `A ∪ B2`;
* `A` and `B1` are colour-`0` cliques, `B2` has no colour-`d` edge, and the whole of
  `A ∪ B2` and of `B1 ∪ B2` is colour-`d` independent. -/
theorem k14_structure_full
    (G : EdgeCol V 3) (hG : TriangleFree G) (hV : Fintype.card V = 14)
    {u v : V} (huv : u ≠ v) {P : Finset V} (hP : P.card = 5)
    (huP : u ∉ P) (hvP : v ∉ P)
    (hu0 : ∀ p ∈ P, G.col u p = 0) (hv0 : ∀ p ∈ P, G.col v p = 0)
    {c d : Fin 3} (hc0 : c ≠ 0) (hd0 : d ≠ 0) (hcd : c ≠ d)
    (htri : ∀ x : Fin 3, x = 0 ∨ x = c ∨ x = d) (huvc : G.col u v = c) :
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
      (∀ w ∈ B1 ∪ B2, ∀ w' ∈ B1 ∪ B2, w ≠ w' → G.col w w' ≠ d) := by
  classical
  obtain ⟨A, B1, B2, hAcard, hB1card, hB2card, mA, mB1, mB2, hAcl, hB1cl, hB2ind⟩ :=
    k14_structure_core G hG hV huv hP huP hvP hu0 hv0 hc0 hd0 hcd htri huvc
  set W : Finset V := Finset.univ \ (insert u (insert v P)) with hW
  have hWmem : ∀ w ∈ W, w ≠ u ∧ w ≠ v ∧ w ∉ P := by
    intro w hw
    rw [hW, Finset.mem_sdiff, Finset.mem_insert, Finset.mem_insert] at hw
    obtain ⟨-, h⟩ := hw
    push_neg at h
    exact h
  have hzu : nb3 G u 0 = P := nb3_zero_eq_of_five G hG hP huP hu0
  have hzv : nb3 G v 0 = P := nb3_zero_eq_of_five G hG hP hvP hv0
  have hW0u : ∀ w ∈ W, G.col u w ≠ 0 := by
    intro w hw h0
    have hm : w ∈ nb3 G u 0 := by rw [mem_nb3]; exact ⟨(hWmem w hw).1, h0⟩
    rw [hzu] at hm
    exact (hWmem w hw).2.2 hm
  have hW0v : ∀ w ∈ W, G.col v w ≠ 0 := by
    intro w hw h0
    have hm : w ∈ nb3 G v 0 := by rw [mem_nb3]; exact ⟨(hWmem w hw).2.1, h0⟩
    rw [hzv] at hm
    exact (hWmem w hw).2.2 hm
  -- strengthen the membership descriptions with the second colour
  have mA' : ∀ w, w ∈ A ↔ w ∈ W ∧ G.col u w = c ∧ G.col v w = d := by
    intro w
    constructor
    · intro hw
      have h1 := (mA w).mp hw
      refine ⟨h1.1, h1.2, ?_⟩
      have hwW := h1.1
      obtain ⟨hwu, hwv, -⟩ := hWmem w hwW
      have hvc : G.col v w ≠ c := by
        intro hh
        exact hG v u w (Ne.symm huv) (Ne.symm hwu) (Ne.symm hwv)
          ⟨by rw [G.symm v u, huvc, hh], by rw [hh, h1.2]⟩
      rcases htri (G.col v w) with h | h | h
      · exact absurd h (hW0v w hwW)
      · exact absurd h hvc
      · exact h
    · rintro ⟨hwW, h1, -⟩
      exact (mA w).mpr ⟨hwW, h1⟩
  have mB1' : ∀ w, w ∈ B1 ↔ w ∈ W ∧ G.col u w = d ∧ G.col v w = c := by
    intro w; rw [mB1, hW]
  have mB2' : ∀ w, w ∈ B2 ↔ w ∈ W ∧ G.col u w = d ∧ G.col v w = d := by
    intro w; rw [mB2, hW]
  -- disjointness
  have hdAB1 : Disjoint A B1 := by
    rw [Finset.disjoint_left]
    intro w hw hw'
    exact hcd (((mA' w).mp hw).2.1.symm.trans ((mB1' w).mp hw').2.1)
  have hdAB2 : Disjoint A B2 := by
    rw [Finset.disjoint_left]
    intro w hw hw'
    exact hcd (((mA' w).mp hw).2.1.symm.trans ((mB2' w).mp hw').2.1)
  have hdB12 : Disjoint B1 B2 := by
    rw [Finset.disjoint_left]
    intro w hw hw'
    exact hcd (((mB1' w).mp hw).2.2.symm.trans ((mB2' w).mp hw').2.2)
  -- the colour-d classes
  have hsubU : B1 ∪ B2 ⊆ nb3 G u d := by
    intro w hw
    rcases Finset.mem_union.mp hw with h | h
    · obtain ⟨hwW, h1, -⟩ := (mB1' w).mp h
      rw [mem_nb3]; exact ⟨(hWmem w hwW).1, h1⟩
    · obtain ⟨hwW, h1, -⟩ := (mB2' w).mp h
      rw [mem_nb3]; exact ⟨(hWmem w hwW).1, h1⟩
  have hdu : nb3 G u d = B1 ∪ B2 := by
    have hcard : (B1 ∪ B2).card = 5 := by
      rw [Finset.card_union_of_disjoint hdB12, hB1card, hB2card]
    exact (Finset.eq_of_subset_of_card_le hsubU (by rw [hcard]; exact deg3_le_five G hG u d)).symm
  have hsubV : A ∪ B2 ⊆ nb3 G v d := by
    intro w hw
    rcases Finset.mem_union.mp hw with h | h
    · obtain ⟨hwW, -, h2⟩ := (mA' w).mp h
      rw [mem_nb3]; exact ⟨(hWmem w hwW).2.1, h2⟩
    · obtain ⟨hwW, -, h2⟩ := (mB2' w).mp h
      rw [mem_nb3]; exact ⟨(hWmem w hwW).2.1, h2⟩
  have hdv : nb3 G v d = A ∪ B2 := by
    have hcard : (A ∪ B2).card = 5 := by
      rw [Finset.card_union_of_disjoint hdAB2, hAcard, hB2card]
    exact (Finset.eq_of_subset_of_card_le hsubV (by rw [hcard]; exact deg3_le_five G hG v d)).symm
  -- d-independence of the two five-point sets
  have hAd : ∀ w ∈ A ∪ B2, ∀ w' ∈ A ∪ B2, w ≠ w' → G.col w w' ≠ d := by
    intro w hw w' hw' hne hc
    have h1 : G.col v w = d := (mem_nb3.mp (hsubV hw)).2
    have h2 : G.col v w' = d := (mem_nb3.mp (hsubV hw')).2
    exact hG v w w' (Ne.symm (mem_nb3.mp (hsubV hw)).1) hne (Ne.symm (mem_nb3.mp (hsubV hw')).1)
      ⟨by rw [h1, h2], by rw [h2, hc]⟩
  have hBd : ∀ w ∈ B1 ∪ B2, ∀ w' ∈ B1 ∪ B2, w ≠ w' → G.col w w' ≠ d := by
    intro w hw w' hw' hne hc
    have h1 : G.col u w = d := (mem_nb3.mp (hsubU hw)).2
    have h2 : G.col u w' = d := (mem_nb3.mp (hsubU hw')).2
    exact hG u w w' (Ne.symm (mem_nb3.mp (hsubU hw)).1) hne (Ne.symm (mem_nb3.mp (hsubU hw')).1)
      ⟨by rw [h1, h2], by rw [h2, hc]⟩
  exact ⟨A, B1, B2, hAcard, hB1card, hB2card, mA', mB1', mB2', hzu, hzv, hdu, hdv,
    hAcl, hB1cl, hB2ind, hAd, hBd⟩

end K58

#print axioms K58.nb3_zero_eq_of_five
#print axioms K58.k14_structure_full
