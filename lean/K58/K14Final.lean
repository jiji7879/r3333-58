/-
Integration of the finite kernel core `K14Core.core` (swarm smx6q0vta, m2) with the
structural lemmas compiled by swarm smx6q0vta (m1, m3) and the transport of m7.

Main results:
* `K58.S42K14.k14Exclusion : K58.S42K14.K14Exclusion`
* `K58.S42K14.k14ThreeColourBound_core : K58.S42K14.K14ThreeColourBound`
-/
import K58.K14Core
import K58.K14Residual
import K58.K14Reduction

set_option maxHeartbeats 2000000

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- From two `k`-coloured edges at `i`, the third edge of the triangle is not `k`. -/
theorem ne_col_of_two {G : EdgeCol V 3} (hG : TriangleFree G) {i j l : V}
    (hij : i ≠ j) (hjl : j ≠ l) (hil : i ≠ l) {k : Fin 3}
    (h1 : G.col i j = k) (h2 : G.col i l = k) : G.col j l ≠ k := by
  intro h3
  exact hG i j l hij hjl hil ⟨by rw [h1, h2], by rw [h2, h3]⟩

/-- A two-element finset is determined by two distinct elements and its cardinality. -/
theorem eq_pair_of_card {α : Type*} [DecidableEq α] {s : Finset α} {x y : α}
    (hx : x ∈ s) (hy : y ∈ s) (hxy : x ≠ y) (h : s.card = 2) : s = {x, y} := by
  have hsub : ({x, y} : Finset α) ⊆ s := by
    intro z hz
    rw [Finset.mem_insert, Finset.mem_singleton] at hz
    rcases hz with rfl | rfl
    exacts [hx, hy]
  have h2 : ({x, y} : Finset α).card = 2 := Finset.card_pair hxy
  exact (Finset.eq_of_subset_of_card_le hsub (by rw [h, h2])).symm

/-- Boolean form of "two column entries are not both `k`". -/
theorem bool_pair {a b k : Fin 3} (h : ¬ (a = k ∧ b = k)) :
    (!(a == k && b == k)) = true := by
  by_cases ha : a = k
  · have hb : b ≠ k := fun hb => h ⟨ha, hb⟩
    simp [beq_iff_eq, ha, hb]
  · simp [beq_iff_eq, ha]

/-- `K14Core.ccount` is the cardinality of the set of entries of a column carrying a colour. -/
theorem core_ccount_eq (col : K14Core.Col) (k : Fin 3) :
    K14Core.ccount col k = (Finset.univ.filter (fun x : Fin 7 => col x = k)).card := by
  have hvs : K14Core.vs = ([0, 1, 2, 3, 4, 5, 6] : List (Fin 7)) := rfl
  rw [K14Core.ccount, hvs, List.countP_eq_length_filter]
  have hnd : ([0, 1, 2, 3, 4, 5, 6] : List (Fin 7)).Nodup := by decide
  rw [← List.toFinset_card_of_nodup (hnd.filter _), List.toFinset_filter]
  have hun : ([0, 1, 2, 3, 4, 5, 6] : List (Fin 7)).toFinset = Finset.univ := by decide
  rw [hun]
  congr 1
  simp [beq_iff_eq]

end K58

namespace K58

/-- In a two-element finset, an element has a unique distinct partner. -/
theorem exists_second {α : Type*} [DecidableEq α] {s : Finset α} {x : α}
    (hx : x ∈ s) (h : s.card = 2) : ∃ y, y ≠ x ∧ s = {x, y} := by
  obtain ⟨y, hy⟩ := Finset.card_eq_one.mp
    (show (s.erase x).card = 1 by rw [Finset.card_erase_of_mem hx, h])
  have hyne : y ≠ x := by
    intro hh
    have hmem : y ∈ s.erase x := by rw [hy]; simp
    exact (Finset.mem_erase.mp hmem).1 hh
  exact ⟨y, hyne, by rw [← Finset.insert_erase hx, hy]⟩

/-- Any nonzero colour of `Fin 3` admits a "third" colour with the expected properties. -/
theorem colour_setup (c : Fin 3) (hc0 : c ≠ 0) :
    ∃ d : Fin 3, d ≠ 0 ∧ c ≠ d ∧ (∀ x : Fin 3, x = 0 ∨ x = c ∨ x = d) := by
  revert hc0
  fin_cases c
  · intro h; exact absurd rfl h
  · intro _
    exact ⟨2, by decide, by decide, fun x => by fin_cases x <;> decide⟩
  · intro _
    exact ⟨1, by decide, by decide, fun x => by fin_cases x <;> decide⟩

end K58

/-- Every colouring of the seven residual vertices is in the explicit list. -/
theorem mem_allCols (c : K14Core.Col) : c ∈ K14Core.allCols := by
  have hfs : ∀ x : Fin 3, x ∈ K14Core.fs3 := by
    intro x; fin_cases x <;> decide
  have hEq : K14Core.mkCol (c 0) (c 1) (c 2) (c 3) (c 4) (c 5) (c 6) = c := by
    funext i; fin_cases i <;> rfl
  simp only [K14Core.allCols, List.mem_flatMap, List.mem_map]
  exact ⟨_, hfs _, _, hfs _, _, hfs _, _, hfs _, _, hfs _, _, hfs _, _, hfs _, hEq⟩

/-- Every colouring of `Fin 3` by three named colours `0, c, d` is carried by a
permutation to `0, c, d ↦ 0, 2, 1`. -/
theorem exists_phi (c d : Fin 3) (hc0 : c ≠ 0) (hd0 : d ≠ 0) (hcd : c ≠ d) :
    ∃ φ : Fin 3 → Fin 3, Function.Injective φ ∧ (∀ x, φ x = 0 ↔ x = 0) ∧
      (∀ x, φ x = 2 ↔ x = c) ∧ (∀ x, φ x = 1 ↔ x = d) := by
  have hc12 : c = 1 ∨ c = 2 := by fin_cases c <;> simp_all
  rcases hc12 with hc | hc
  · have hd2 : d = 2 := by fin_cases d <;> simp_all
    refine ⟨fun x => if x = 1 then 2 else if x = 2 then 1 else 0, ?_, ?_, ?_, ?_⟩
    · intro x y h
      fin_cases x <;> fin_cases y <;> simp_all
    · intro x
      fin_cases x <;> simp [hc]
    · intro x
      fin_cases x <;> simp [hc]
    · intro x
      fin_cases x <;> simp [hc, hd2]
  · have hd1 : d = 1 := by fin_cases d <;> simp_all
    refine ⟨fun x => x, ?_, ?_, ?_, ?_⟩
    · intro x y h; exact h
    · intro x; exact ⟨fun h => h, fun h => h⟩
    · intro x; rw [hc]
    · intro x; rw [hd1]

namespace K58.S42K14

open K58

theorem k14Exclusion : K14Exclusion := by
  intro V _ _ G hG hV u v huv P hP huP hvP hu0 hv0 hindP
  classical
  -- the two colours on `u v`
  set c : Fin 3 := G.col u v with hcdef
  have hcuv : G.col u v = c := hcdef.symm
  have hc0 : c ≠ 0 := by
    rw [hcdef]
    intro h
    obtain ⟨p, hpP⟩ := Finset.card_pos.mp (by rw [hP]; norm_num)
    refine hG u v p huv ?_ ?_ ⟨?_, ?_⟩
    · rintro rfl; exact hvP hpP
    · rintro rfl; exact huP hpP
    · rw [h, hu0 p hpP]
    · rw [hu0 p hpP, hv0 p hpP]
  obtain ⟨d, hd0, hcd, htri⟩ := colour_setup c hc0
  -- the structure theorem
  obtain ⟨A, B1, B2, hAc, hB1c, hB2c, mA, mB1, mB2, hzu, hzv, hdu, hdv, hAcl, hB1cl, hB2ind,
    hAd, hBd, hPP, hPA, hPB⟩ :=
    k14_structure_C5 (c := c) (d := d) G hG hV huv hP huP hvP hu0 hv0 hc0 hd0 hcd htri hcuv hindP
  have hW : ∀ w : V, w ∈ Finset.univ \ (insert u (insert v P)) ↔ (w ≠ u ∧ w ≠ v ∧ w ∉ P) := by
    intro w
    simp only [Finset.mem_sdiff, Finset.mem_univ, true_and, Finset.mem_insert, not_or]
  have hAinfo : ∀ x ∈ A, x ≠ u ∧ x ≠ v ∧ x ∉ P ∧ G.col u x = c ∧ G.col v x = d := by
    intro x hx
    obtain ⟨hxW, h1, h2⟩ := (mA x).mp hx
    obtain ⟨hxu, hxv, hxP⟩ := (hW x).mp hxW
    exact ⟨hxu, hxv, hxP, h1, h2⟩
  have hB1info : ∀ x ∈ B1, x ≠ u ∧ x ≠ v ∧ x ∉ P ∧ G.col u x = d ∧ G.col v x = c := by
    intro x hx
    obtain ⟨hxW, h1, h2⟩ := (mB1 x).mp hx
    obtain ⟨hxu, hxv, hxP⟩ := (hW x).mp hxW
    exact ⟨hxu, hxv, hxP, h1, h2⟩
  have hB2info : ∀ x ∈ B2, x ≠ u ∧ x ≠ v ∧ x ∉ P ∧ G.col u x = d ∧ G.col v x = d := by
    intro x hx
    obtain ⟨hxW, h1, h2⟩ := (mB2 x).mp hx
    obtain ⟨hxu, hxv, hxP⟩ := (hW x).mp hxW
    exact ⟨hxu, hxv, hxP, h1, h2⟩
  have huA : u ∉ A := fun h => (hAinfo u h).1 rfl
  have huB1 : u ∉ B1 := fun h => (hB1info u h).1 rfl
  have huB2 : u ∉ B2 := fun h => (hB2info u h).1 rfl
  have hvA : v ∉ A := fun h => (hAinfo v h).2.1 rfl
  have hvB1 : v ∉ B1 := fun h => (hB1info v h).2.1 rfl
  have hvB2 : v ∉ B2 := fun h => (hB2info v h).2.1 rfl
  have hpA : ∀ p ∈ P, p ∉ A := fun p hp h => (hAinfo p h).2.2.1 hp
  have hpB1 : ∀ p ∈ P, p ∉ B1 := fun p hp h => (hB1info p h).2.2.1 hp
  have hpB2 : ∀ p ∈ P, p ∉ B2 := fun p hp h => (hB2info p h).2.2.1 hp
  have hAB1 : ∀ x ∈ A, ∀ y ∈ B1, x ≠ y := by
    intro x hx y hy h
    have h1 : G.col u x = c := (hAinfo x hx).2.2.2.1
    have h2 : G.col u y = d := (hB1info y hy).2.2.2.1
    rw [h] at h1
    exact hcd (h1.symm.trans h2)
  have hAB2 : ∀ x ∈ A, ∀ y ∈ B2, x ≠ y := by
    intro x hx y hy h
    have h1 : G.col u x = c := (hAinfo x hx).2.2.2.1
    have h2 : G.col u y = d := (hB2info y hy).2.2.2.1
    rw [h] at h1
    exact hcd (h1.symm.trans h2)
  have hB1B2 : ∀ x ∈ B1, ∀ y ∈ B2, x ≠ y := by
    intro x hx y hy h
    have h1 : G.col v x = c := (hB1info x hx).2.2.2.2
    have h2 : G.col v y = d := (hB2info y hy).2.2.2.2
    rw [h] at h1
    exact hcd (h1.symm.trans h2)
  -- enumerate the three classes
  obtain ⟨a1, a2, ha12, hAeq⟩ := Finset.card_eq_two.mp hAc
  obtain ⟨b0, b0', hb0ne, hB1eq⟩ := Finset.card_eq_two.mp hB1c
  obtain ⟨z1, z2, z3, hz12, hz13, hz23, hB2eq⟩ := Finset.card_eq_three.mp hB2c
  have hmemA : ∀ z, z ∈ A ↔ z = a1 ∨ z = a2 := by
    intro z; rw [hAeq]; simp
  have hmemB1 : ∀ z, z ∈ B1 ↔ z = b0 ∨ z = b0' := by
    intro z; rw [hB1eq]; simp
  have hmemB2 : ∀ z, z ∈ B2 ↔ z = z1 ∨ z = z2 ∨ z = z3 := by
    intro z; rw [hB2eq]; simp
  have ha1A : a1 ∈ A := (hmemA a1).mpr (Or.inl rfl)
  have ha2A : a2 ∈ A := (hmemA a2).mpr (Or.inr rfl)
  have ha1a2 : G.col a1 a2 = 0 := hAcl a1 ha1A a2 ha2A ha12
  -- the colour-`0` neighbourhood of `a1` inside `A ∪ B2`
  have ha1mem : a1 ∈ A ∪ B2 := Finset.mem_union_left _ ha1A
  have ha2mem : a2 ∈ A ∪ B2 := Finset.mem_union_left _ ha2A
  have hcardF1 : ((A ∪ B2).filter (fun q => q ≠ a1 ∧ G.col a1 q = 0)).card = 2 :=
    (hPA a1 ha1mem).1
  have hmem_a2F1 : a2 ∈ (A ∪ B2).filter (fun q => q ≠ a1 ∧ G.col a1 q = 0) :=
    Finset.mem_filter.mpr ⟨ha2mem, ha12.symm, ha1a2⟩
  obtain ⟨y3, hy3ne, hF1⟩ := exists_second hmem_a2F1 hcardF1
  have hy3F1 : y3 ∈ (A ∪ B2).filter (fun q => q ≠ a1 ∧ G.col a1 q = 0) := by
    rw [hF1]; simp
  have hy3ne_a1 : y3 ≠ a1 := (Finset.mem_filter.mp hy3F1).2.1
  have ha1y3 : G.col a1 y3 = 0 := (Finset.mem_filter.mp hy3F1).2.2
  have hy3AUB2 : y3 ∈ A ∪ B2 := (Finset.mem_filter.mp hy3F1).1
  have hy3B2 : y3 ∈ B2 := by
    rcases Finset.mem_union.mp hy3AUB2 with h | h
    · rcases (hmemA y3).mp h with h' | h'
      · exact absurd h' hy3ne_a1
      · exact absurd h' hy3ne
    · exact h
  -- the colour-`0` neighbourhood of `a2` inside `A ∪ B2`
  have hcardF2 : ((A ∪ B2).filter (fun q => q ≠ a2 ∧ G.col a2 q = 0)).card = 2 :=
    (hPA a2 ha2mem).1
  have hmem_a1F2 : a1 ∈ (A ∪ B2).filter (fun q => q ≠ a2 ∧ G.col a2 q = 0) :=
    Finset.mem_filter.mpr ⟨ha1mem, ha12, G.symm a1 a2 ▸ ha1a2⟩
  obtain ⟨y1, hy1ne, hF2⟩ := exists_second hmem_a1F2 hcardF2
  have hy1F2 : y1 ∈ (A ∪ B2).filter (fun q => q ≠ a2 ∧ G.col a2 q = 0) := by
    rw [hF2]; simp
  have hy1ne_a2 : y1 ≠ a2 := (Finset.mem_filter.mp hy1F2).2.1
  have ha2y1 : G.col a2 y1 = 0 := (Finset.mem_filter.mp hy1F2).2.2
  have hy1AUB2 : y1 ∈ A ∪ B2 := (Finset.mem_filter.mp hy1F2).1
  have hy1B2 : y1 ∈ B2 := by
    rcases Finset.mem_union.mp hy1AUB2 with h | h
    · rcases (hmemA y1).mp h with h' | h'
      · exact absurd h' hy1ne
      · exact absurd h' hy1ne_a2
    · exact h
  -- characterisations of the colour-`0` neighbours
  have ha1zero : ∀ q ∈ A ∪ B2, q ≠ a1 → G.col a1 q = 0 → q = a2 ∨ q = y3 := by
    intro q hq hqne hq0
    have hmemq : q ∈ (A ∪ B2).filter (fun q => q ≠ a1 ∧ G.col a1 q = 0) :=
      Finset.mem_filter.mpr ⟨hq, hqne, hq0⟩
    rw [hF1] at hmemq
    rcases Finset.mem_insert.mp hmemq with h | h
    · exact Or.inl h
    · exact Or.inr (Finset.mem_singleton.mp h)
  have ha2zero : ∀ q ∈ A ∪ B2, q ≠ a2 → G.col a2 q = 0 → q = a1 ∨ q = y1 := by
    intro q hq hqne hq0
    have hmemq : q ∈ (A ∪ B2).filter (fun q => q ≠ a2 ∧ G.col a2 q = 0) :=
      Finset.mem_filter.mpr ⟨hq, hqne, hq0⟩
    rw [hF2] at hmemq
    rcases Finset.mem_insert.mp hmemq with h | h
    · exact Or.inl h
    · exact Or.inr (Finset.mem_singleton.mp h)
  -- `y1 ≠ y3`
  have hy1ne3 : y1 ≠ y3 := by
    intro h
    have hy : G.col a1 y1 = 0 := by rw [h]; exact ha1y3
    exact ne_col_of_two (G := G) hG (i := a1) (j := a2) (l := y1) (k := 0) ha12
      hy1ne_a2.symm (hAB2 a1 ha1A y1 hy1B2) ha1a2 hy ha2y1
  -- the third point of `B2`
  have hcard_y2 : (B2.filter (fun q => q ≠ y1 ∧ q ≠ y3)).card = 1 := by
    have e1 : (B2.erase y1).erase y3 = B2.filter (fun q => q ≠ y1 ∧ q ≠ y3) := by
      rw [← Finset.filter_ne' (s := B2.erase y1) (b := y3),
        ← Finset.filter_ne' (s := B2) (b := y1), Finset.filter_filter]
    rw [← e1, Finset.card_erase_of_mem (Finset.mem_erase.mpr ⟨hy1ne3.symm, hy3B2⟩),
      Finset.card_erase_of_mem hy1B2, hB2c]
  obtain ⟨y2, hy2eq⟩ := Finset.card_eq_one.mp hcard_y2
  have hy2props : y2 ∈ B2.filter (fun q => q ≠ y1 ∧ q ≠ y3) := by rw [hy2eq]; simp
  have hy2B2 : y2 ∈ B2 := (Finset.mem_filter.mp hy2props).1
  have hy2ne1 : y2 ≠ y1 := (Finset.mem_filter.mp hy2props).2.1
  have hy2ne3 : y2 ≠ y3 := (Finset.mem_filter.mp hy2props).2.2
  have hy1ne2 : y1 ≠ y2 := fun h => hy2ne1 h.symm
  have hy3ne2 : y3 ≠ y2 := fun h => hy2ne3 h.symm
  have hB2eq' : B2 = {y1, y2, y3} := by
    have hsub : ({y1, y2, y3} : Finset V) ⊆ B2 := by
      intro z hz
      rw [Finset.mem_insert, Finset.mem_insert, Finset.mem_singleton] at hz
      rcases hz with rfl | rfl | rfl
      exacts [hy1B2, hy2B2, hy3B2]
    have hcard3 : ({y1, y2, y3} : Finset V).card = 3 := by
      rw [Finset.card_insert_of_notMem (s := ({y2, y3} : Finset V)) (by
            simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
            exact ⟨hy1ne2, hy1ne3⟩),
          Finset.card_insert_of_notMem (s := ({y3} : Finset V)) (by
            simp only [Finset.mem_singleton]; exact hy2ne3),
          Finset.card_singleton]
    exact (Finset.eq_of_subset_of_card_le hsub (by rw [hB2c, hcard3])).symm
  have hmemAUB2 : ∀ z, z ∈ A ∪ B2 ↔ (z = a1 ∨ z = a2 ∨ z = y1 ∨ z = y2 ∨ z = y3) := by
    intro z
    rw [Finset.mem_union, hmemA z, hB2eq']
    simp only [Finset.mem_insert, Finset.mem_singleton]
    tauto
  have hy1mem : y1 ∈ A ∪ B2 := Finset.mem_union_right _ hy1B2
  have hy2mem : y2 ∈ A ∪ B2 := Finset.mem_union_right _ hy2B2
  have hy3mem : y3 ∈ A ∪ B2 := Finset.mem_union_right _ hy3B2
  have hne_ab2 : ∀ x ∈ A, ∀ y ∈ B2, y ≠ x :=
    fun x hx y hy h => hAB2 x hx y hy h.symm
  have hne_b12 : ∀ x ∈ B1, ∀ y ∈ B2, y ≠ x :=
    fun x hx y hy h => hB1B2 x hx y hy h.symm
  -- `y2` is not colour-`0` adjacent to `a1` or `a2`
  have ha1y2ne : G.col a1 y2 ≠ 0 := by
    intro h0
    rcases ha1zero y2 hy2mem (hne_ab2 a1 ha1A y2 hy2B2) h0 with h' | h'
    · exact (hAB2 a2 ha2A y2 hy2B2) h'.symm
    · exact hy2ne3 h'
  have ha2y2ne : G.col a2 y2 ≠ 0 := by
    intro h0
    rcases ha2zero y2 hy2mem (hne_ab2 a2 ha2A y2 hy2B2) h0 with h' | h'
    · exact (hAB2 a1 ha1A y2 hy2B2) h'.symm
    · exact hy1ne2 h'.symm
  -- the colour-`0` neighbours of `y2` inside `A ∪ B2` are `y1` and `y3`
  have hFy2 : (A ∪ B2).filter (fun q => q ≠ y2 ∧ G.col y2 q = 0) = {y1, y3} := by
    have hsub : (A ∪ B2).filter (fun q => q ≠ y2 ∧ G.col y2 q = 0) ⊆ {y1, y3} := by
      intro q hq
      obtain ⟨hqAU, hqne, hq0⟩ := Finset.mem_filter.mp hq
      have hne1 : q ≠ a1 := by
        intro hh
        rw [hh] at hq0
        exact ha1y2ne (by rw [G.symm a1 y2]; exact hq0)
      have hne2 : q ≠ a2 := by
        intro hh
        rw [hh] at hq0
        exact ha2y2ne (by rw [G.symm a2 y2]; exact hq0)
      rcases (hmemAUB2 q).mp hqAU with h | h | h | h | h
      · exact absurd h hne1
      · exact absurd h hne2
      · rw [h]; simp
      · exact absurd h hqne
      · rw [h]; simp
    exact Finset.eq_of_subset_of_card_le hsub
      (by rw [(hPA y2 hy2mem).1, Finset.card_pair hy1ne3])
  have hy1y2 : G.col y1 y2 = 0 := by
    have h : y1 ∈ (A ∪ B2).filter (fun q => q ≠ y2 ∧ G.col y2 q = 0) := by rw [hFy2]; simp
    rw [G.symm y1 y2]; exact (Finset.mem_filter.mp h).2.2
  have hy2y3 : G.col y2 y3 = 0 := by
    have h : y3 ∈ (A ∪ B2).filter (fun q => q ≠ y2 ∧ G.col y2 q = 0) := by
      rw [hFy2]; simp
    exact (Finset.mem_filter.mp h).2.2
  have hy1y3 : G.col y1 y3 = c := by
    have hne0 : G.col y1 y3 ≠ 0 :=
      ne_col_of_two (G := G) hG (i := y2) (j := y1) (l := y3) (k := 0)
        hy2ne1 hy1ne3 hy2ne3 (by rw [G.symm y2 y1]; exact hy1y2) hy2y3
    rcases htri (G.col y1 y3) with h | h | h
    · exact absurd h hne0
    · exact h
    · exact absurd h (hAd y1 hy1mem y3 hy3mem hy1ne3)
  -- a general "not black, not third colour, hence `c`" helper for `A ∪ B2`
  have hc_of : ∀ x ∈ A ∪ B2, ∀ y ∈ A ∪ B2, x ≠ y → G.col x y ≠ 0 → G.col x y = c := by
    intro x hx y hy hxy h0
    rcases htri (G.col x y) with h | h | h
    · exact absurd h h0
    · exact h
    · exact absurd h (hAd x hx y hy hxy)
  have ha1y1 : G.col a1 y1 = c := by
    refine hc_of a1 ha1mem y1 hy1mem (hAB2 a1 ha1A y1 hy1B2) ?_
    intro h0
    rcases ha1zero y1 hy1mem (hne_ab2 a1 ha1A y1 hy1B2) h0 with h' | h'
    · exact (hAB2 a2 ha2A y1 hy1B2) h'.symm
    · exact hy1ne3 h'
  have ha1y2 : G.col a1 y2 = c := by
    refine hc_of a1 ha1mem y2 hy2mem (hAB2 a1 ha1A y2 hy2B2) ?_
    exact ha1y2ne
  have ha2y2 : G.col a2 y2 = c := by
    refine hc_of a2 ha2mem y2 hy2mem (hAB2 a2 ha2A y2 hy2B2) ?_
    exact ha2y2ne
  have ha2y3 : G.col a2 y3 = c := by
    refine hc_of a2 ha2mem y3 hy3mem (hAB2 a2 ha2A y3 hy3B2) ?_
    intro h0
    rcases ha2zero y3 hy3mem (hne_ab2 a2 ha2A y3 hy3B2) h0 with h' | h'
    · exact (hAB2 a1 ha1A y3 hy3B2) h'.symm
    · exact hy1ne3 h'.symm
  -- `y2` is colour-`c` adjacent to every point of `B1`
  have hy2B1c : ∀ x ∈ B1, G.col y2 x = c := by
    intro x hx
    have hy2BB : y2 ∈ B1 ∪ B2 := Finset.mem_union_right _ hy2B2
    have hcard : ((B1 ∪ B2).filter (fun q => q ≠ y2 ∧ G.col y2 q = 0)).card = 2 :=
      (hPB y2 hy2BB).1
    have hy1in : y1 ∈ (B1 ∪ B2).filter (fun q => q ≠ y2 ∧ G.col y2 q = 0) :=
      Finset.mem_filter.mpr ⟨Finset.mem_union_right _ hy1B2, hy1ne2,
        by rw [G.symm y2 y1]; exact hy1y2⟩
    have hy3in : y3 ∈ (B1 ∪ B2).filter (fun q => q ≠ y2 ∧ G.col y2 q = 0) :=
      Finset.mem_filter.mpr ⟨Finset.mem_union_right _ hy3B2, hy3ne2, hy2y3⟩
    have hF : (B1 ∪ B2).filter (fun q => q ≠ y2 ∧ G.col y2 q = 0) = {y1, y3} :=
      eq_pair_of_card hy1in hy3in hy1ne3 hcard
    have h0 : G.col y2 x ≠ 0 := by
      intro h0
      have hm : x ∈ (B1 ∪ B2).filter (fun q => q ≠ y2 ∧ G.col y2 q = 0) :=
        Finset.mem_filter.mpr ⟨Finset.mem_union_left _ hx, hB1B2 x hx y2 hy2B2, h0⟩
      rw [hF] at hm
      rcases Finset.mem_insert.mp hm with h | h
      · exact hB1B2 x hx y1 hy1B2 h
      · exact hB1B2 x hx y3 hy3B2 (Finset.mem_singleton.mp h)
    rcases htri (G.col y2 x) with h | h | h
    · exact absurd h h0
    · exact h
    · exact absurd h (hBd y2 (Finset.mem_union_right _ hy2B2) x (Finset.mem_union_left _ hx)
        (fun hh => hB1B2 x hx y2 hy2B2 hh.symm))
  -- each point of `B1` has a unique colour-`0` partner in `B2`, which is `y1` or `y3`
  have hpartner : ∀ x ∈ B1, ∃ z : V, z ∈ B2 ∧ G.col x z = 0 ∧ (z = y1 ∨ z = y3) ∧
      ∀ w ∈ B2, G.col x w = 0 → w = z := by
    intro x hx
    have hxBB : x ∈ B1 ∪ B2 := Finset.mem_union_left _ hx
    have hcard : ((B1 ∪ B2).filter (fun q => q ≠ x ∧ G.col x q = 0)).card = 2 :=
      (hPB x hxBB).1
    -- the other point of `B1`
    obtain ⟨x', hx'B1, hxx'⟩ : ∃ x' ∈ B1, x ≠ x' := by
      rcases (hmemB1 x).mp hx with h | h
      · exact ⟨b0', (hmemB1 b0').mpr (Or.inr rfl), by rw [h]; exact hb0ne⟩
      · exact ⟨b0, (hmemB1 b0).mpr (Or.inl rfl), by rw [h]; exact hb0ne.symm⟩
    have hx'BB : x' ∈ B1 ∪ B2 := Finset.mem_union_left _ hx'B1
    have hxx'0 : G.col x x' = 0 := hB1cl x hx x' hx'B1 hxx'
    have hx'in : x' ∈ (B1 ∪ B2).filter (fun q => q ≠ x ∧ G.col x q = 0) :=
      Finset.mem_filter.mpr ⟨hx'BB, fun h => hxx' h.symm, hxx'0⟩
    obtain ⟨z, hzx', hF⟩ := exists_second hx'in hcard
    have hzF : z ∈ (B1 ∪ B2).filter (fun q => q ≠ x ∧ G.col x q = 0) := by
      rw [hF]; simp
    obtain ⟨hzBB, hzx, hxz0⟩ := Finset.mem_filter.mp hzF
    have hzB2 : z ∈ B2 := by
      rcases Finset.mem_union.mp hzBB with h | h
      · exfalso
        have hB1pair : B1 = {x, x'} := eq_pair_of_card hx hx'B1 hxx' hB1c
        have hz : z ∈ ({x, x'} : Finset V) := by rw [← hB1pair]; exact h
        rw [Finset.mem_insert, Finset.mem_singleton] at hz
        rcases hz with h' | h'
        · exact hzx h'
        · exact hzx' h'
      · exact h
    have hz0 : G.col x z = 0 := hxz0
    have hzin : z = y1 ∨ z = y3 := by
      have hzy2 : z ≠ y2 := by
        intro hh
        have h1 : G.col y2 x = c := hy2B1c x hx
        rw [hh, G.symm x y2] at hz0
        rw [h1] at hz0
        exact hc0 hz0
      rw [hB2eq'] at hzB2
      rw [Finset.mem_insert, Finset.mem_insert, Finset.mem_singleton] at hzB2
      rcases hzB2 with h | h | h
      · exact Or.inl h
      · exact absurd h hzy2
      · exact Or.inr h
    refine ⟨z, hzB2, hz0, hzin, ?_⟩
    intro w hwB2 hw0
    have hwin : w ∈ (B1 ∪ B2).filter (fun q => q ≠ x ∧ G.col x q = 0) :=
      Finset.mem_filter.mpr ⟨Finset.mem_union_right _ hwB2, fun hh => hB1B2 x hx w hwB2 hh.symm, hw0⟩
    rw [hF] at hwin
    rcases Finset.mem_insert.mp hwin with h' | h'
    · exact absurd h'.symm (hB1B2 x' hx'B1 w hwB2)
    · exact Finset.mem_singleton.mp h'
  -- pair up the points of `B1` by their colour-`0` partners in `B2`
  have hb0B1 : b0 ∈ B1 := (hmemB1 b0).mpr (Or.inl rfl)
  have hb0'B1 : b0' ∈ B1 := (hmemB1 b0').mpr (Or.inr rfl)
  have hc_of' : ∀ x ∈ B1 ∪ B2, ∀ y ∈ B1 ∪ B2, x ≠ y → G.col x y ≠ 0 → G.col x y = c := by
    intro x hx y hy hxy h0
    rcases htri (G.col x y) with h | h | h
    · exact absurd h h0
    · exact h
    · exact absurd h (hBd x hx y hy hxy)
  have hy3ne1 : y3 ≠ y1 := fun h => hy1ne3 h.symm
  have hAB1' : ∀ x ∈ A, ∀ y ∈ B1, y ≠ x := fun x hx y hy h => hAB1 x hx y hy h.symm
  have hAB2' : ∀ x ∈ A, ∀ y ∈ B2, y ≠ x := fun x hx y hy h => hAB2 x hx y hy h.symm
  have hB1B2' : ∀ x ∈ B1, ∀ y ∈ B2, y ≠ x := fun x hx y hy h => hB1B2 x hx y hy h.symm
  have hb0'ne : b0' ≠ b0 := fun hh => hb0ne hh.symm
  have hb0b0' : G.col b0' b0 = 0 := hB1cl b0' hb0'B1 b0 hb0B1 hb0'ne
  have hb0b0'' : G.col b0 b0' = 0 := hB1cl b0 hb0B1 b0' hb0'B1 hb0ne
  have hB1pack : ∃ b1 b2 : V, B1 = {b1, b2} ∧ b1 ≠ b2 ∧ G.col b1 b2 = 0 ∧
      G.col b1 y3 = 0 ∧ G.col b2 y1 = 0 ∧ G.col b1 y1 = c ∧ G.col b1 y2 = c ∧
      G.col b2 y2 = c ∧ G.col b2 y3 = c := by
    obtain ⟨p1, hp1B2, hp1zero, hp1in, hp1uniq⟩ := hpartner b0 hb0B1
    obtain ⟨p2, hp2B2, hp2zero, hp2in, hp2uniq⟩ := hpartner b0' hb0'B1
    have hp12 : p1 ≠ p2 := by
      intro h
      have h1 : G.col b0 p1 = 0 := hp1zero
      have h2 : G.col b0' p1 = 0 := by rw [h]; exact hp2zero
      have h3 : G.col b0 b0' = 0 := hb0b0''
      exact ne_col_of_two (G := G) hG (i := b0) (j := b0') (l := p1) (k := 0) hb0ne
        (hB1B2 b0' hb0'B1 p1 hp1B2) (hB1B2 b0 hb0B1 p1 hp1B2) h3 h1 h2
    have hcolc : ∀ (x : V) (hx : x ∈ B1) (z : V) (hz : z ∈ B2)
        (huniq : ∀ w ∈ B2, G.col x w = 0 → w = z) (y : V) (hy : y ∈ B2) (hyz : y ≠ z),
        G.col x y = c := by
      intro x hx z hz huniq y hy hyz
      refine hc_of' x (Finset.mem_union_left _ hx) y (Finset.mem_union_right _ hy)
        (fun hh => hB1B2 x hx y hy hh) ?_
      intro h0
      exact hyz (huniq y hy h0)
    rcases hp1in with hp1 | hp1
    · have hp2 : p2 = y3 := by
        rcases hp2in with h | h
        · exact absurd (h.trans hp1.symm) (fun hh => hp12 hh.symm)
        · exact h
      refine ⟨b0', b0, ?_, hb0'ne, hb0b0', ?_, ?_, ?_, ?_, ?_, ?_⟩
      · rw [hB1eq]; simp [Finset.pair_comm]
      · rw [← hp2]; exact hp2zero
      · rw [← hp1]; exact hp1zero
      · exact hcolc b0' hb0'B1 p2 hp2B2 hp2uniq y1 hy1B2 (by rw [hp2]; exact hy1ne3)
      · exact hcolc b0' hb0'B1 p2 hp2B2 hp2uniq y2 hy2B2 (by rw [hp2]; exact hy2ne3)
      · exact hcolc b0 hb0B1 p1 hp1B2 hp1uniq y2 hy2B2 (by rw [hp1]; exact hy2ne1)
      · exact hcolc b0 hb0B1 p1 hp1B2 hp1uniq y3 hy3B2 (by rw [hp1]; exact hy3ne1)
    · have hp2 : p2 = y1 := by
        rcases hp2in with h | h
        · exact h
        · exact absurd (h.trans hp1.symm) (fun hh => hp12 hh.symm)
      refine ⟨b0, b0', hB1eq, hb0ne, hb0b0'', ?_, ?_, ?_, ?_, ?_, ?_⟩
      · rw [← hp1]; exact hp1zero
      · rw [← hp2]; exact hp2zero
      · exact hcolc b0 hb0B1 p1 hp1B2 hp1uniq y1 hy1B2 (by rw [hp1]; exact hy1ne3)
      · exact hcolc b0 hb0B1 p1 hp1B2 hp1uniq y2 hy2B2 (by rw [hp1]; exact hy2ne3)
      · exact hcolc b0' hb0'B1 p2 hp2B2 hp2uniq y2 hy2B2 (by rw [hp2]; exact hy2ne1)
      · exact hcolc b0' hb0'B1 p2 hp2B2 hp2uniq y3 hy3B2 (by rw [hp2]; exact hy3ne1)
  obtain ⟨b1, b2, hB1eq', hb12, hb1b2, hb1y3, hb2y1, hb1y1, hb1y2, hb2y2, hb2y3⟩ := hB1pack
  have hb1B1 : b1 ∈ B1 := by rw [hB1eq']; simp
  have hb2B1 : b2 ∈ B1 := by rw [hB1eq']; simp
  -- symmetry helpers for the triangle-free applications
  have htri0 : ∀ x y z : V, x ≠ y → y ≠ z → x ≠ z → G.col x y = 0 → G.col x z = 0 →
      G.col y z ≠ 0 := fun x y z hxy hyz hxz h1 h2 =>
    ne_col_of_two (G := G) hG hxy hyz hxz h1 h2
  have htriC : ∀ x y z : V, x ≠ y → y ≠ z → x ≠ z → G.col x y = c → G.col x z = c →
      G.col y z ≠ c := fun x y z hxy hyz hxz h1 h2 =>
    ne_col_of_two (G := G) hG hxy hyz hxz h1 h2
  have hz0 : ∀ x y : V, G.col x y = 0 → G.col y x = 0 := fun x y h => by rw [G.symm y x]; exact h
  have hzc : ∀ x y : V, G.col x y = c → G.col y x = c := fun x y h => by rw [G.symm y x]; exact h
  -- the four edges between `A` and `B1`
  have ha1b1_0 : G.col a1 b1 ≠ 0 :=
    htri0 y3 a1 b1 hy3ne_a1 (hAB1 a1 ha1A b1 hb1B1) (hB1B2' b1 hb1B1 y3 hy3B2)
      (hz0 a1 y3 ha1y3) (hz0 b1 y3 hb1y3)
  have ha1b1_c : G.col a1 b1 ≠ c :=
    htriC y1 a1 b1 (hAB2' a1 ha1A y1 hy1B2) (hAB1 a1 ha1A b1 hb1B1) (hB1B2' b1 hb1B1 y1 hy1B2)
      (hzc a1 y1 ha1y1) (hzc b1 y1 hb1y1)
  have ha1b1 : G.col a1 b1 = d := by
    rcases htri (G.col a1 b1) with h | h | h
    · exact absurd h ha1b1_0
    · exact absurd h ha1b1_c
    · exact h
  have ha2b2_0 : G.col a2 b2 ≠ 0 :=
    htri0 y1 a2 b2 (hAB2' a2 ha2A y1 hy1B2) (hAB1 a2 ha2A b2 hb2B1) (hB1B2' b2 hb2B1 y1 hy1B2)
      (hz0 a2 y1 ha2y1) (hz0 b2 y1 hb2y1)
  have ha2b2_c : G.col a2 b2 ≠ c :=
    htriC y2 a2 b2 (hAB2' a2 ha2A y2 hy2B2) (hAB1 a2 ha2A b2 hb2B1) (hB1B2' b2 hb2B1 y2 hy2B2)
      (hzc a2 y2 ha2y2) (hzc b2 y2 hb2y2)
  have ha2b2 : G.col a2 b2 = d := by
    rcases htri (G.col a2 b2) with h | h | h
    · exact absurd h ha2b2_0
    · exact absurd h ha2b2_c
    · exact h
  have ha1b2_c : G.col a1 b2 ≠ c :=
    htriC y2 a1 b2 (hAB2' a1 ha1A y2 hy2B2) (hAB1 a1 ha1A b2 hb2B1) (hB1B2' b2 hb2B1 y2 hy2B2)
      (hzc a1 y2 ha1y2) (hzc b2 y2 hb2y2)
  have ha1b2 : G.col a1 b2 = 0 ∨ G.col a1 b2 = d := by
    rcases htri (G.col a1 b2) with h | h | h
    · exact Or.inl h
    · exact absurd h ha1b2_c
    · exact Or.inr h
  have ha2b1_c : G.col a2 b1 ≠ c :=
    htriC y2 a2 b1 (hAB2' a2 ha2A y2 hy2B2) (hAB1 a2 ha2A b1 hb1B1) (hB1B2' b1 hb1B1 y2 hy2B2)
      (hzc a2 y2 ha2y2) (hzc b1 y2 hb1y2)
  have ha2b1 : G.col a2 b1 = 0 ∨ G.col a2 b1 = d := by
    rcases htri (G.col a2 b1) with h | h | h
    · exact Or.inl h
    · exact absurd h ha2b1_c
    · exact Or.inr h
  -- ## Phase P: label `P` along its colour-`c` five-cycle
  obtain ⟨p0, hp0P⟩ := Finset.card_pos.mp (by rw [hP]; norm_num : 0 < P.card)
  obtain ⟨p1, p4, hp14, hF0⟩ := Finset.card_eq_two.mp (hPP p0 hp0P).1
  have hp1F0 : p1 ∈ P.filter (fun q => q ≠ p0 ∧ G.col p0 q = c) := by rw [hF0]; simp
  have hp4F0 : p4 ∈ P.filter (fun q => q ≠ p0 ∧ G.col p0 q = c) := by rw [hF0]; simp
  obtain ⟨hp1P, hp1ne0, hp0p1c⟩ := Finset.mem_filter.mp hp1F0
  obtain ⟨hp4P, hp4ne0, hp0p4c⟩ := Finset.mem_filter.mp hp4F0
  have hp0ne1 : p0 ≠ p1 := fun h => hp1ne0 h.symm
  have hp0ne4 : p0 ≠ p4 := fun h => hp4ne0 h.symm
  have hzc' : ∀ x y : V, G.col x y = c → G.col y x = c := fun x y h => by
    rw [G.symm y x]; exact h
  have hp0F1 : p0 ∈ P.filter (fun q => q ≠ p1 ∧ G.col p1 q = c) :=
    Finset.mem_filter.mpr ⟨hp0P, hp0ne1, hzc' p0 p1 hp0p1c⟩
  obtain ⟨p2, hp2ne0, hF1⟩ := exists_second hp0F1 (hPP p1 hp1P).1
  have hp2F1 : p2 ∈ P.filter (fun q => q ≠ p1 ∧ G.col p1 q = c) := by rw [hF1]; simp
  obtain ⟨hp2P, hp2ne1, hp1p2c⟩ := Finset.mem_filter.mp hp2F1
  have hp0F4 : p0 ∈ P.filter (fun q => q ≠ p4 ∧ G.col p4 q = c) :=
    Finset.mem_filter.mpr ⟨hp0P, hp0ne4, hzc' p0 p4 hp0p4c⟩
  obtain ⟨p3, hp3ne0, hF4⟩ := exists_second hp0F4 (hPP p4 hp4P).1
  have hp3F4 : p3 ∈ P.filter (fun q => q ≠ p4 ∧ G.col p4 q = c) := by rw [hF4]; simp
  obtain ⟨hp3P, hp3ne4, hp4p3c⟩ := Finset.mem_filter.mp hp3F4
  have hp4ne3 : p4 ≠ p3 := fun h => hp3ne4 h.symm
  have hp1ne2 : p1 ≠ p2 := fun h => hp2ne1 h.symm
  have hp1p4ne : G.col p1 p4 ≠ c :=
    ne_col_of_two (G := G) hG (i := p0) (j := p1) (l := p4) (k := c) hp0ne1 hp14 hp0ne4
      hp0p1c hp0p4c
  have hp3ne1 : p3 ≠ p1 := by
    intro h
    exact hp1p4ne (by rw [G.symm p1 p4]; rw [h] at hp4p3c; exact hp4p3c)
  have hp0ne2 : p0 ≠ p2 := fun h => hp2ne0 h.symm
  have hp2ne4 : p2 ≠ p4 := by
    intro h
    exact hp1p4ne (by rw [← h]; exact hp1p2c)
  have hp4ne2 : p4 ≠ p2 := fun h => hp2ne4 h.symm
  -- `p2 ≠ p3`: otherwise a four-cycle would leave the fifth point without colour-`c` neighbours
  have hp2ne3 : p2 ≠ p3 := by
    intro h23
    have hp4p2c : G.col p4 p2 = c := by rw [h23]; exact hp4p3c
    have hp2p4c : G.col p2 p4 = c := hzc' p4 p2 hp4p2c
    have hn0 : p0 ∉ ({p1, p4, p2} : Finset V) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨hp0ne1, hp0ne4, hp0ne2⟩
    have hn1 : p1 ∉ ({p4, p2} : Finset V) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨hp14, hp1ne2⟩
    have hn4 : p4 ∉ ({p2} : Finset V) := by
      simp only [Finset.mem_singleton]
      exact hp4ne2
    have h4 : ({p0, p1, p4, p2} : Finset V).card = 4 := by
      rw [Finset.card_insert_of_notMem hn0, Finset.card_insert_of_notMem hn1,
        Finset.card_insert_of_notMem hn4, Finset.card_singleton]
    have hsub4 : ({p0, p1, p4, p2} : Finset V) ⊆ P := by
      intro y hy
      simp only [Finset.mem_insert, Finset.mem_singleton] at hy
      rcases hy with rfl | rfl | rfl | rfl
      exacts [hp0P, hp1P, hp4P, hp2P]
    have hcardw : (P \ ({p0, p1, p4, p2} : Finset V)).card = 1 := by
      rw [Finset.card_sdiff_of_subset hsub4, hP, h4]
    obtain ⟨w, hw⟩ := Finset.card_eq_one.mp hcardw
    have hwP : w ∈ P := by
      have hh : w ∈ P \ ({p0, p1, p4, p2} : Finset V) := by rw [hw]; simp
      exact (Finset.mem_sdiff.mp hh).1
    have hwS : w ∉ ({p0, p1, p4, p2} : Finset V) := by
      have hh : w ∈ P \ ({p0, p1, p4, p2} : Finset V) := by rw [hw]; simp
      exact (Finset.mem_sdiff.mp hh).2
    have hwS' : ¬ (w = p0 ∨ w = p1 ∨ w = p4 ∨ w = p2) := by
      rintro (h | h | h | h)
      · exact hwS (by rw [h]; simp)
      · exact hwS (by rw [h]; simp)
      · exact hwS (by rw [h]; simp)
      · exact hwS (by rw [h]; simp)
    have hcardW : (P.filter (fun q => q ≠ w ∧ G.col w q = c)).card = 2 := (hPP w hwP).1
    obtain ⟨q, hqF⟩ := Finset.card_pos.mp (by rw [hcardW]; norm_num)
    obtain ⟨hqP, hqne, hqw⟩ := Finset.mem_filter.mp hqF
    have hqcases : q = p0 ∨ q = p1 ∨ q = p4 ∨ q = p2 := by
      by_contra hcon
      push_neg at hcon
      have hh : q ∈ P \ ({p0, p1, p4, p2} : Finset V) :=
        Finset.mem_sdiff.mpr ⟨hqP, by
          simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
          exact ⟨hcon.1, hcon.2.1, hcon.2.2.1, hcon.2.2.2⟩⟩
      rw [hw] at hh
      exact hqne (Finset.mem_singleton.mp hh)
    -- each possibility puts `w` among the four
    have hwmem : w ∈ ({p0, p1, p4, p2} : Finset V) := by
      rcases hqcases with h | h | h | h
      · have hw0 : G.col p0 w = c := hzc' w p0 (by rw [← h]; exact hqw)
        have hm : w ∈ P.filter (fun q => q ≠ p0 ∧ G.col p0 q = c) :=
          Finset.mem_filter.mpr ⟨hwP, by rintro rfl; exact hwS' (Or.inl rfl), hw0⟩
        rw [hF0] at hm
        rcases Finset.mem_insert.mp hm with h' | h'
        · rw [h']; simp
        · rw [Finset.mem_singleton.mp h']; simp
      · have hw1 : G.col p1 w = c := hzc' w p1 (by rw [← h]; exact hqw)
        have hm : w ∈ P.filter (fun q => q ≠ p1 ∧ G.col p1 q = c) :=
          Finset.mem_filter.mpr ⟨hwP, by rintro rfl; exact hwS' (Or.inr (Or.inl rfl)), hw1⟩
        rw [hF1] at hm
        rcases Finset.mem_insert.mp hm with h' | h'
        · rw [h']; simp
        · rw [Finset.mem_singleton.mp h']; simp
      · have hw4 : G.col p4 w = c := hzc' w p4 (by rw [← h]; exact hqw)
        have hm : w ∈ P.filter (fun q => q ≠ p4 ∧ G.col p4 q = c) :=
          Finset.mem_filter.mpr ⟨hwP, by rintro rfl; exact hwS' (Or.inr (Or.inr (Or.inl rfl))), hw4⟩
        rw [hF4] at hm
        rcases Finset.mem_insert.mp hm with h' | h'
        · rw [h']; simp
        · rw [Finset.mem_singleton.mp h', ← h23]; simp
      · have hw2 : G.col p2 w = c := hzc' w p2 (by rw [← h]; exact hqw)
        have hF2 : P.filter (fun q => q ≠ p2 ∧ G.col p2 q = c) = {p1, p4} :=
          eq_pair_of_card
            (Finset.mem_filter.mpr ⟨hp1P, hp1ne2, hzc' p1 p2 hp1p2c⟩)
            (Finset.mem_filter.mpr ⟨hp4P, hp4ne2, hp2p4c⟩) hp14 (hPP p2 hp2P).1
        have hm : w ∈ P.filter (fun q => q ≠ p2 ∧ G.col p2 q = c) :=
          Finset.mem_filter.mpr ⟨hwP, by rintro rfl; exact hwS' (Or.inr (Or.inr (Or.inr rfl))), hw2⟩
        rw [hF2] at hm
        rcases Finset.mem_insert.mp hm with h' | h'
        · rw [h']; simp
        · rw [Finset.mem_singleton.mp h']; simp
    exact hwS hwmem
  have hp3ne2 : p3 ≠ p2 := fun h => hp2ne3 h.symm
  have hp0p2nc : G.col p0 p2 ≠ c := by
    intro h
    have hm : p2 ∈ P.filter (fun q => q ≠ p0 ∧ G.col p0 q = c) :=
      Finset.mem_filter.mpr ⟨hp2P, hp2ne0, h⟩
    rw [hF0] at hm
    simp only [Finset.mem_insert, Finset.mem_singleton] at hm
    rcases hm with h' | h'
    · exact hp2ne1 h'
    · exact hp2ne4 h'
  have hp4p2nc : G.col p4 p2 ≠ c := by
    intro h
    have hm : p2 ∈ P.filter (fun q => q ≠ p4 ∧ G.col p4 q = c) :=
      Finset.mem_filter.mpr ⟨hp2P, hp2ne4, h⟩
    rw [hF4] at hm
    simp only [Finset.mem_insert, Finset.mem_singleton] at hm
    rcases hm with h' | h'
    · exact hp2ne0 h'
    · exact hp2ne3 h'
  have hp0ne3 : p0 ≠ p3 := fun h => hp3ne0 h.symm
  have hp1ne3 : p1 ≠ p3 := fun h => hp3ne1 h.symm
  -- `P` is the five labelled points
  have hP5 : P = {p0, p1, p2, p3, p4} := by
    have hsub : ({p0, p1, p2, p3, p4} : Finset V) ⊆ P := by
      intro y hy
      simp only [Finset.mem_insert, Finset.mem_singleton] at hy
      rcases hy with rfl | rfl | rfl | rfl | rfl
      exacts [hp0P, hp1P, hp2P, hp3P, hp4P]
    have hm0 : p0 ∉ ({p1, p2, p3, p4} : Finset V) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨hp0ne1, hp0ne2, hp0ne3, hp0ne4⟩
    have hm1 : p1 ∉ ({p2, p3, p4} : Finset V) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨hp1ne2, hp1ne3, hp14⟩
    have hm2 : p2 ∉ ({p3, p4} : Finset V) := by
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or]
      exact ⟨hp2ne3, hp2ne4⟩
    have hm4 : p3 ∉ ({p4} : Finset V) := by
      simp only [Finset.mem_singleton]
      exact hp3ne4
    have hcard5 : ({p0, p1, p2, p3, p4} : Finset V).card = 5 := by
      rw [Finset.card_insert_of_notMem hm0, Finset.card_insert_of_notMem hm1,
        Finset.card_insert_of_notMem hm2, Finset.card_insert_of_notMem hm4,
        Finset.card_singleton]
    exact (Finset.eq_of_subset_of_card_le hsub (by rw [hP, hcard5])).symm
  have hmemP : ∀ x : V, x ∈ P ↔ (x = p0 ∨ x = p1 ∨ x = p2 ∨ x = p3 ∨ x = p4) := by
    intro x
    rw [hP5]
    simp only [Finset.mem_insert, Finset.mem_singleton]
  -- the two remaining colour-`c` adjacencies
  have hF2 : P.filter (fun q => q ≠ p2 ∧ G.col p2 q = c) = {p1, p3} := by
    have hcard : (P.filter (fun q => q ≠ p2 ∧ G.col p2 q = c)).card = 2 := (hPP p2 hp2P).1
    have hsub : P.filter (fun q => q ≠ p2 ∧ G.col p2 q = c) ⊆ {p1, p3} := by
      intro x hx
      obtain ⟨hxP, hxne, hx0⟩ := Finset.mem_filter.mp hx
      have hxne0 : x ≠ p0 := by
        intro h
        rw [h] at hx0
        exact hp0p2nc (hzc' p2 p0 hx0)
      have hxne4 : x ≠ p4 := by
        intro h
        rw [h] at hx0
        exact hp4p2nc (hzc' p2 p4 hx0)
      rcases (hmemP x).mp hxP with h | h | h | h | h
      · exact absurd h hxne0
      · rw [h]; simp
      · exact absurd h hxne
      · rw [h]; simp
      · exact absurd h hxne4
    exact Finset.eq_of_subset_of_card_le hsub (by rw [hcard, Finset.card_pair hp1ne3])
  have hp2p3c : G.col p2 p3 = c := by
    have h : p3 ∈ P.filter (fun q => q ≠ p2 ∧ G.col p2 q = c) := by rw [hF2]; simp
    exact (Finset.mem_filter.mp h).2.2
  -- ## Phase B: the label maps and the colour transfer
  -- the colour-`d` facts on `P` (the complement of the `c`-cycle)
  have hp0p3nc : G.col p0 p3 ≠ c := by
    intro h
    have hm : p3 ∈ P.filter (fun q => q ≠ p0 ∧ G.col p0 q = c) :=
      Finset.mem_filter.mpr ⟨hp3P, hp3ne0, h⟩
    rw [hF0] at hm
    rcases Finset.mem_insert.mp hm with h' | h'
    · exact hp3ne1 h'
    · exact hp3ne4 (Finset.mem_singleton.mp h')
  have hp1p3nc : G.col p1 p3 ≠ c := by
    intro h
    have hm : p3 ∈ P.filter (fun q => q ≠ p1 ∧ G.col p1 q = c) :=
      Finset.mem_filter.mpr ⟨hp3P, hp3ne1, h⟩
    rw [hF1] at hm
    rcases Finset.mem_insert.mp hm with h' | h'
    · exact hp3ne0 h'
    · exact hp3ne2 (Finset.mem_singleton.mp h')
  have hp2p4nc : G.col p2 p4 ≠ c := fun h => hp4p2nc (hzc' p2 p4 h)
  have hd_of : ∀ x y : V, x ∈ P → y ∈ P → x ≠ y → G.col x y ≠ c → G.col x y = d := by
    intro x y hx hy hxy hnc
    rcases htri (G.col x y) with h | h | h
    · exact absurd h (hindP x hx y hy hxy)
    · exact absurd h hnc
    · exact h
  have t01 : G.col p0 p1 = c := hp0p1c
  have t10 : G.col p1 p0 = c := hzc' p0 p1 hp0p1c
  have t12 : G.col p1 p2 = c := hp1p2c
  have t21 : G.col p2 p1 = c := hzc' p1 p2 hp1p2c
  have t23 : G.col p2 p3 = c := hp2p3c
  have t32 : G.col p3 p2 = c := hzc' p2 p3 hp2p3c
  have t34 : G.col p3 p4 = c := hzc' p4 p3 hp4p3c
  have t43 : G.col p4 p3 = c := hp4p3c
  have t04 : G.col p0 p4 = c := hp0p4c
  have t40 : G.col p4 p0 = c := hzc' p0 p4 hp0p4c
  have t02 : G.col p0 p2 = d := hd_of p0 p2 hp0P hp2P hp0ne2 hp0p2nc
  have t20 : G.col p2 p0 = d := by rw [G.symm p2 p0]; exact t02
  have t03 : G.col p0 p3 = d := hd_of p0 p3 hp0P hp3P hp0ne3 hp0p3nc
  have t30 : G.col p3 p0 = d := by rw [G.symm p3 p0]; exact t03
  have t13 : G.col p1 p3 = d := hd_of p1 p3 hp1P hp3P hp1ne3 hp1p3nc
  have t31 : G.col p3 p1 = d := by rw [G.symm p3 p1]; exact t13
  have t14 : G.col p1 p4 = d := hd_of p1 p4 hp1P hp4P hp14 hp1p4ne
  have t41 : G.col p4 p1 = d := by rw [G.symm p4 p1]; exact t14
  have t24 : G.col p2 p4 = d := hd_of p2 p4 hp2P hp4P hp2ne4 hp2p4nc
  have t42 : G.col p4 p2 = d := by rw [G.symm p4 p2]; exact t24
  let pp : Fin 5 → V := ![p0, p1, p2, p3, p4]
  have hppmem : ∀ i : Fin 5, pp i ∈ P := by
    intro i
    fin_cases i
    exacts [hp0P, hp1P, hp2P, hp3P, hp4P]
  have hppinj : Function.Injective pp := by
    intro i j h
    fin_cases i <;> fin_cases j <;> first
      | rfl
      | exact absurd h hp0ne1
      | exact absurd h.symm hp0ne1
      | exact absurd h hp0ne2
      | exact absurd h.symm hp0ne2
      | exact absurd h hp0ne3
      | exact absurd h.symm hp0ne3
      | exact absurd h hp0ne4
      | exact absurd h.symm hp0ne4
      | exact absurd h hp1ne2
      | exact absurd h.symm hp1ne2
      | exact absurd h hp1ne3
      | exact absurd h.symm hp1ne3
      | exact absurd h hp14
      | exact absurd h.symm hp14
      | exact absurd h hp2ne3
      | exact absurd h.symm hp2ne3
      | exact absurd h hp2ne4
      | exact absurd h.symm hp2ne4
      | exact absurd h hp3ne4
      | exact absurd h.symm hp3ne4
  -- the colour relabelling `0 ↦ 0`, `c ↦ 2`, `d ↦ 1`
  obtain ⟨φ, hφinj, hφ0, hφ2, hφ1⟩ := exists_phi c d hc0 hd0 hcd
  -- the seven residual points
  let X : Fin 7 → V := ![a1, a2, b1, b2, y1, y2, y3]
  -- bare distinctness of the seven points
  have n1 : a1 ≠ a2 := ha12
  have n2 : b1 ≠ b2 := hb12
  have n3 : y1 ≠ y2 := hy1ne2
  have n4 : y1 ≠ y3 := hy1ne3
  have n5 : y2 ≠ y3 := hy2ne3
  have n6 : a1 ≠ b1 := hAB1 a1 ha1A b1 hb1B1
  have n7 : a1 ≠ b2 := hAB1 a1 ha1A b2 hb2B1
  have n8 : a2 ≠ b1 := hAB1 a2 ha2A b1 hb1B1
  have n9 : a2 ≠ b2 := hAB1 a2 ha2A b2 hb2B1
  have n10 : a1 ≠ y1 := hAB2 a1 ha1A y1 hy1B2
  have n11 : a1 ≠ y2 := hAB2 a1 ha1A y2 hy2B2
  have n12 : a1 ≠ y3 := hAB2 a1 ha1A y3 hy3B2
  have n13 : a2 ≠ y1 := hAB2 a2 ha2A y1 hy1B2
  have n14 : a2 ≠ y2 := hAB2 a2 ha2A y2 hy2B2
  have n15 : a2 ≠ y3 := hAB2 a2 ha2A y3 hy3B2
  have n16 : b1 ≠ y1 := hB1B2 b1 hb1B1 y1 hy1B2
  have n17 : b1 ≠ y2 := hB1B2 b1 hb1B1 y2 hy2B2
  have n18 : b1 ≠ y3 := hB1B2 b1 hb1B1 y3 hy3B2
  have n19 : b2 ≠ y1 := hB1B2 b2 hb2B1 y1 hy1B2
  have n20 : b2 ≠ y2 := hB1B2 b2 hb2B1 y2 hy2B2
  have n21 : b2 ≠ y3 := hB1B2 b2 hb2B1 y3 hy3B2
  have hXinj : Function.Injective X := by
    intro x y h
    fin_cases x <;> fin_cases y <;> first
      | rfl
      | exact absurd h n1
      | exact absurd h.symm n1
      | exact absurd h n2
      | exact absurd h.symm n2
      | exact absurd h n3
      | exact absurd h.symm n3
      | exact absurd h n4
      | exact absurd h.symm n4
      | exact absurd h n5
      | exact absurd h.symm n5
      | exact absurd h n6
      | exact absurd h.symm n6
      | exact absurd h n7
      | exact absurd h.symm n7
      | exact absurd h n8
      | exact absurd h.symm n8
      | exact absurd h n9
      | exact absurd h.symm n9
      | exact absurd h n10
      | exact absurd h.symm n10
      | exact absurd h n11
      | exact absurd h.symm n11
      | exact absurd h n12
      | exact absurd h.symm n12
      | exact absurd h n13
      | exact absurd h.symm n13
      | exact absurd h n14
      | exact absurd h.symm n14
      | exact absurd h n15
      | exact absurd h.symm n15
      | exact absurd h n16
      | exact absurd h.symm n16
      | exact absurd h n17
      | exact absurd h.symm n17
      | exact absurd h n18
      | exact absurd h.symm n18
      | exact absurd h n19
      | exact absurd h.symm n19
      | exact absurd h n20
      | exact absurd h.symm n20
      | exact absurd h n21
      | exact absurd h.symm n21
  have hXu : ∀ x : Fin 7, X x ≠ u := by
    intro x
    fin_cases x
    exacts [fun h => (hAinfo a1 ha1A).1 h, fun h => (hAinfo a2 ha2A).1 h,
      fun h => (hB1info b1 hb1B1).1 h, fun h => (hB1info b2 hb2B1).1 h,
      fun h => (hB2info y1 hy1B2).1 h, fun h => (hB2info y2 hy2B2).1 h,
      fun h => (hB2info y3 hy3B2).1 h]
  have hXv : ∀ x : Fin 7, X x ≠ v := by
    intro x
    fin_cases x
    exacts [fun h => (hAinfo a1 ha1A).2.1 h, fun h => (hAinfo a2 ha2A).2.1 h,
      fun h => (hB1info b1 hb1B1).2.1 h, fun h => (hB1info b2 hb2B1).2.1 h,
      fun h => (hB2info y1 hy1B2).2.1 h, fun h => (hB2info y2 hy2B2).2.1 h,
      fun h => (hB2info y3 hy3B2).2.1 h]
  have hXW : ∀ x : Fin 7, X x ∉ P := by
    intro x
    fin_cases x
    exacts [fun h => (hAinfo a1 ha1A).2.2.1 h, fun h => (hAinfo a2 ha2A).2.2.1 h,
      fun h => (hB1info b1 hb1B1).2.2.1 h, fun h => (hB1info b2 hb2B1).2.2.1 h,
      fun h => (hB2info y1 hy1B2).2.2.1 h, fun h => (hB2info y2 hy2B2).2.2.1 h,
      fun h => (hB2info y3 hy3B2).2.2.1 h]
  have hXne : ∀ (x : Fin 7) (i : Fin 5), X x ≠ pp i := by
    intro x i h
    exact hXW x (h ▸ hppmem i)
  have hne_aP : ∀ x ∈ A, ∀ p ∈ P, x ≠ p :=
    fun x hx p hp h => (hAinfo x hx).2.2.1 (h ▸ hp)
  have hne_bP : ∀ x ∈ B1, ∀ p ∈ P, x ≠ p :=
    fun x hx p hp h => (hB1info x hx).2.2.1 (h ▸ hp)
  -- the two free colours
  let e0 : Fin 3 := φ (G.col a1 b2)
  let e1 : Fin 3 := φ (G.col a2 b1)
  have he0 : e0 = 0 ∨ e0 = 1 := by
    rcases ha1b2 with h | h
    · exact Or.inl ((hφ0 (G.col a1 b2)).mpr h)
    · exact Or.inr ((hφ1 (G.col a1 b2)).mpr h)
  have he1 : e1 = 0 ∨ e1 = 1 := by
    rcases ha2b1 with h | h
    · exact Or.inl ((hφ0 (G.col a2 b1)).mpr h)
    · exact Or.inr ((hφ1 (G.col a2 b1)).mpr h)
  -- the attachment matrix
  let C : Fin 5 → K14Core.Col := fun i x => φ (G.col (X x) (pp i))
  -- symm'd zero- and c-facts on the residual points
  have z_a1y3 : G.col y3 a1 = 0 := hz0 a1 y3 ha1y3
  have z_b1y3 : G.col y3 b1 = 0 := hz0 b1 y3 hb1y3
  have c_y1a1 : G.col y1 a1 = c := hzc' a1 y1 ha1y1
  have c_y2a1 : G.col y2 a1 = c := hzc' a1 y2 ha1y2
  have c_y2a2 : G.col y2 a2 = c := hzc' a2 y2 ha2y2
  have c_y3a2 : G.col y3 a2 = c := hzc' a2 y3 ha2y3
  -- the colour table on `P`
  have hpptable : ∀ i j : Fin 5, i ≠ j → K14Core.cAdj i j = true → G.col (pp i) (pp j) = c := by
    intro i j hij h
    revert h
    fin_cases i <;> fin_cases j <;> intro h <;> first
      | exact absurd rfl hij
      | exact absurd h (by decide)
      | exact t01 | exact t10 | exact t12 | exact t21 | exact t23 | exact t32
      | exact t34 | exact t43 | exact t04 | exact t40
  have hpptb : ∀ i j : Fin 5, i ≠ j → K14Core.dAdj i j = true → G.col (pp i) (pp j) = d := by
    intro i j hij h
    revert h
    fin_cases i <;> fin_cases j <;> intro h <;> first
      | exact absurd rfl hij
      | exact absurd h (by decide)
      | exact t02 | exact t20 | exact t03 | exact t30 | exact t13 | exact t31
      | exact t14 | exact t41 | exact t24 | exact t42
  -- ## Phase C: the column conditions and the finite core
  have h012' : ∀ x : Fin 3, x = 0 ∨ x = 1 ∨ x = 2 := by
    intro x; fin_cases x <;> simp
  have hcount : ∀ (i : Fin 5) (k : Fin 3), K14Core.ccount (C i) k ≤ 3 := by
    intro i k
    rw [core_ccount_eq]
    have key : ∀ k' : Fin 3, φ k' = k →
        (Finset.univ.filter (fun x : Fin 7 => C i x = k)).card ≤ 3 := by
      intro k' hk'
      set S := Finset.univ.filter (fun x : Fin 7 => C i x = k) with hS
      set T := S.image X with hT
      have hTcard : T.card = S.card := Finset.card_image_of_injective _ hXinj
      have hTsub : T ⊆ nb3 G (pp i) k' := by
        intro y hy
        obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp hy
        have hx' : C i x = k := (Finset.mem_filter.mp hx).2
        have hx'' : φ (G.col (X x) (pp i)) = k := hx'
        have hcol : G.col (X x) (pp i) = k' := hφinj (by rw [hx'', hk'])
        rw [mem_nb3]
        exact ⟨hXne x i, by rw [G.symm (pp i) (X x)]; exact hcol⟩
      have hTle : T.card + 2 ≤ deg G (pp i) k' := by
        have hu_nb3 : u ∈ nb3 G (pp i) 0 := by
          rw [mem_nb3]
          exact ⟨fun h => huP (h ▸ hppmem i),
            by rw [G.symm (pp i) u]; exact hu0 (pp i) (hppmem i)⟩
        have hv_nb3 : v ∈ nb3 G (pp i) 0 := by
          rw [mem_nb3]
          exact ⟨fun h => hvP (h ▸ hppmem i),
            by rw [G.symm (pp i) v]; exact hv0 (pp i) (hppmem i)⟩
        have hex : ∃ E : Finset V, E.card = 2 ∧ Disjoint E T ∧ E ⊆ nb3 G (pp i) k' := by
          rcases htri k' with h0 | h0 | h0
          · refine ⟨{u, v}, ?_, ?_, ?_⟩
            · rw [Finset.card_pair huv]
            · rw [Finset.disjoint_left]
              intro z hz hzT
              obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp hzT
              have hxW : X x ∈ Finset.univ \ (insert u (insert v P)) :=
                (hW (X x)).mpr ⟨hXu x, hXv x, hXW x⟩
              have hin := (hW (X x)).mp hxW
              rcases Finset.mem_insert.mp hz with hzu | hzv
              · exact hin.1 hzu
              · exact hin.2.1 (Finset.mem_singleton.mp hzv)
            · intro z hz
              rcases Finset.mem_insert.mp hz with hzu | hzv
              · rw [hzu, h0]; exact hu_nb3
              · rw [Finset.mem_singleton.mp hzv, h0]; exact hv_nb3
          · refine ⟨P.filter (fun q => q ≠ pp i ∧ G.col (pp i) q = c), (hPP (pp i) (hppmem i)).1, ?_, ?_⟩
            · rw [Finset.disjoint_left]
              intro z hzE hzT
              have hzP : z ∈ P := (Finset.mem_filter.mp hzE).1
              obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp hzT
              exact hXW x hzP
            · intro z hzE
              obtain ⟨hzP, hzne, hzc⟩ := Finset.mem_filter.mp hzE
              rw [h0, mem_nb3]
              exact ⟨hzne, hzc⟩
          · refine ⟨P.filter (fun q => q ≠ pp i ∧ G.col (pp i) q = d), (hPP (pp i) (hppmem i)).2, ?_, ?_⟩
            · rw [Finset.disjoint_left]
              intro z hzE hzT
              have hzP : z ∈ P := (Finset.mem_filter.mp hzE).1
              obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp hzT
              exact hXW x hzP
            · intro z hzE
              obtain ⟨hzP, hzne, hzc⟩ := Finset.mem_filter.mp hzE
              rw [h0, mem_nb3]
              exact ⟨hzne, hzc⟩
        obtain ⟨E, hEcard, hEdisj, hEsub⟩ := hex
        have hunion : E ∪ T ⊆ nb3 G (pp i) k' := Finset.union_subset hEsub hTsub
        have hcard : (E ∪ T).card = 2 + T.card := by
          rw [Finset.card_union_of_disjoint hEdisj, hEcard]
        have hle := Finset.card_le_card hunion
        rw [nb3_card] at hle
        omega
      have hdeg := deg3_le_five G hG (pp i) k'
      omega
    rcases h012' k with hk | hk | hk
    · exact key 0 (by rw [hk]; exact (hφ0 0).mpr rfl)
    · exact key d (by rw [hk]; exact (hφ1 d).mpr rfl)
    · exact key c (by rw [hk]; exact (hφ2 c).mpr rfl)
  have hcolOK : ∀ i : Fin 5, K14Core.colOK e0 e1 (C i) = true := by
    intro i
    have hpP : pp i ∈ P := hppmem i
    have e0t : ∀ (x y : Fin 7), x ≠ y → G.col (X x) (X y) = 0 →
        ¬ (C i x = 0 ∧ C i y = 0) := by
      intro x y hxy h0 h
      have h1 : G.col (X x) (pp i) = 0 := (hφ0 _).mp h.1
      have h2 : G.col (X y) (pp i) = 0 := (hφ0 _).mp h.2
      exact (ne_col_of_two (G := G) hG (i := X x) (j := X y) (l := pp i) (k := 0)
        (hXinj.ne hxy) (hXne y i) (hXne x i) h0 h1) h2
    have e2t : ∀ (x y : Fin 7), x ≠ y → G.col (X x) (X y) = c →
        ¬ (C i x = 2 ∧ C i y = 2) := by
      intro x y hxy h0 h
      have h1 : G.col (X x) (pp i) = c := (hφ2 _).mp h.1
      have h2 : G.col (X y) (pp i) = c := (hφ2 _).mp h.2
      exact (ne_col_of_two (G := G) hG (i := X x) (j := X y) (l := pp i) (k := c)
        (hXinj.ne hxy) (hXne y i) (hXne x i) h0 h1) h2
    have e1t : ∀ (x y : Fin 7), x ≠ y → G.col (X x) (X y) = d →
        ¬ (C i x = 1 ∧ C i y = 1) := by
      intro x y hxy h0 h
      have h1 : G.col (X x) (pp i) = d := (hφ1 _).mp h.1
      have h2 : G.col (X y) (pp i) = d := (hφ1 _).mp h.2
      exact (ne_col_of_two (G := G) hG (i := X x) (j := X y) (l := pp i) (k := d)
        (hXinj.ne hxy) (hXne y i) (hXne x i) h0 h1) h2
    have c1 : K14Core.lall K14Core.e0s (fun p => !(C i p.1 == 0 && C i p.2 == 0)) = true := by
      rw [K14Core.lall_eq_true]
      intro q hq
      simp only [K14Core.e0s, List.mem_cons, List.mem_nil_iff, or_false] at hq
      rcases hq with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
      all_goals first
        | exact bool_pair (e0t _ _ (by decide) ha1a2)
        | exact bool_pair (e0t _ _ (by decide) hb1b2)
        | exact bool_pair (e0t _ _ (by decide) hy1y2)
        | exact bool_pair (e0t _ _ (by decide) hy2y3)
        | exact bool_pair (e0t _ _ (by decide) ha2y1)
        | exact bool_pair (e0t _ _ (by decide) z_a1y3)
        | exact bool_pair (e0t _ _ (by decide) hb2y1)
        | exact bool_pair (e0t _ _ (by decide) z_b1y3)
    have c2 : K14Core.lall K14Core.e2s (fun p => !(C i p.1 == 2 && C i p.2 == 2)) = true := by
      rw [K14Core.lall_eq_true]
      intro q hq
      simp only [K14Core.e2s, List.mem_cons, List.mem_nil_iff, or_false] at hq
      rcases hq with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
      all_goals first
        | exact bool_pair (e2t _ _ (by decide) hy1y3)
        | exact bool_pair (e2t _ _ (by decide) c_y1a1)
        | exact bool_pair (e2t _ _ (by decide) c_y2a1)
        | exact bool_pair (e2t _ _ (by decide) c_y2a2)
        | exact bool_pair (e2t _ _ (by decide) c_y3a2)
        | exact bool_pair (e2t _ _ (by decide) hb1y1)
        | exact bool_pair (e2t _ _ (by decide) hb1y2)
        | exact bool_pair (e2t _ _ (by decide) hb2y2)
        | exact bool_pair (e2t _ _ (by decide) hb2y3)
    have c3 : K14Core.lall K14Core.e1s (fun p => !(C i p.1 == 1 && C i p.2 == 1)) = true := by
      rw [K14Core.lall_eq_true]
      intro q hq
      simp only [K14Core.e1s, List.mem_cons, List.mem_nil_iff, or_false] at hq
      rcases hq with rfl | rfl
      · exact bool_pair (e1t _ _ (by decide) ha1b1)
      · exact bool_pair (e1t _ _ (by decide) ha2b2)
    have c4 : (!(C i 0 == e0 && C i 3 == e0)) = true := by
      refine bool_pair (fun ⟨h1, h2⟩ => ?_)
      have h1' : G.col a1 (pp i) = G.col a1 b2 := hφinj h1
      have h2' : G.col b2 (pp i) = G.col a1 b2 := hφinj h2
      exact (ne_col_of_two (G := G) hG (i := a1) (j := b2) (l := pp i) (k := G.col a1 b2)
        (hAB1 a1 ha1A b2 hb2B1) (hne_bP b2 hb2B1 (pp i) hpP)
        (hne_aP a1 ha1A (pp i) hpP) rfl h1') h2'
    have c5 : (!(C i 1 == e1 && C i 2 == e1)) = true := by
      refine bool_pair (fun ⟨h1, h2⟩ => ?_)
      have h1' : G.col a2 (pp i) = G.col a2 b1 := hφinj h1
      have h2' : G.col b1 (pp i) = G.col a2 b1 := hφinj h2
      exact (ne_col_of_two (G := G) hG (i := a2) (j := b1) (l := pp i) (k := G.col a2 b1)
        (hAB1 a2 ha2A b1 hb1B1) (hne_bP b1 hb1B1 (pp i) hpP)
        (hne_aP a2 ha2A (pp i) hpP) rfl h1') h2'
    simp only [K14Core.colOK, K14Core.ue0, K14Core.ue1]
    rw [c1, c2, c3, c4, c5]
    simp [hcount i 0, hcount i 1, hcount i 2]
  have hcompat : ∀ i j : Fin 5, i ≠ j → K14Core.compat i j (C i) (C j) = true := by
    intro i j hij
    have hpij : pp i ≠ pp j := fun h => hij (hppinj h)
    simp only [K14Core.compat, Bool.and_eq_true]
    refine ⟨?_, ?_⟩
    · by_cases hc : K14Core.cAdj i j = true
      · rw [hc]
        simp only [Bool.not_true, Bool.false_or, K14Core.lall_eq_true]
        intro x _
        refine bool_pair (fun ⟨e1, e2⟩ => ?_)
        have h1 : G.col (X x) (pp i) = c := (hφ2 _).mp e1
        have h2 : G.col (X x) (pp j) = c := (hφ2 _).mp e2
        have hc' : G.col (pp i) (pp j) = c := hpptable i j hij hc
        exact (ne_col_of_two (G := G) hG (i := pp i) (j := pp j) (l := X x) (k := c)
          hpij (fun h => hXne x j h.symm) (fun h => hXne x i h.symm) hc'
          (by rw [G.symm (pp i) (X x)]; exact h1))
          (by rw [G.symm (pp j) (X x)]; exact h2)
      · have hcf : K14Core.cAdj i j = false := by simpa using hc
        rw [hcf]; simp
    · by_cases hd : K14Core.dAdj i j = true
      · rw [hd]
        simp only [Bool.not_true, Bool.false_or, K14Core.lall_eq_true]
        intro x _
        refine bool_pair (fun ⟨e1, e2⟩ => ?_)
        have h1 : G.col (X x) (pp i) = d := (hφ1 _).mp e1
        have h2 : G.col (X x) (pp j) = d := (hφ1 _).mp e2
        have hd' : G.col (pp i) (pp j) = d := hpptb i j hij hd
        exact (ne_col_of_two (G := G) hG (i := pp i) (j := pp j) (l := X x) (k := d)
          hpij (fun h => hXne x j h.symm) (fun h => hXne x i h.symm) hd'
          (by rw [G.symm (pp i) (X x)]; exact h1))
          (by rw [G.symm (pp j) (X x)]; exact h2)
      · have hdf : K14Core.dAdj i j = false := by simpa using hd
        rw [hdf]; simp
  have hmemall : ∀ i : Fin 5, C i ∈ K14Core.allowed e0 e1 := by
    intro i
    rw [K14Core.allowed, List.mem_filter]
    exact ⟨mem_allCols (C i), hcolOK i⟩
  exact (K14Core.core e0 e1 he0 he1) ⟨C, hmemall, hcompat⟩

/-- **The K14 three-colour bound**, obtained from the finite kernel core. -/
theorem k14ThreeColourBound_core : K14ThreeColourBound :=
  k14ThreeColourBound_of_exclusion k14Exclusion

/-- The S42 exclusion from the three-colour K14 bound (transport of swarm `smx6oh1f4`, m8). -/
theorem excluded_of_inputs_three_core (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (dd : K58.S42.Inputs G.col)
    (hcard : (nbr G 51 2).card = 14)
    (h1 : G.col 1 51 = 2) (h2 : G.col 2 51 = 2)
    (hredA : ∀ e ∈ endpoints, G.col 1 e = 0) :
    False :=
  excluded_of_inputs_three k14ThreeColourBound_core G hG dd hcard h1 h2 hredA

#check @k14Exclusion
#check @excluded_of_inputs_three_core
#print axioms excluded_of_inputs_three_core
#check @k14ThreeColourBound_core
#print axioms k14Exclusion
#print axioms k14ThreeColourBound_core

end K58.S42K14
