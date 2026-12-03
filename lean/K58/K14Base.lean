import K58.Mixture

/-!
Member m1 (swarm smx6oh1f4), direction d6: ambient structure of a colour link.

The K14 exclusion behind support S42 is a pure triangle-free three-colouring fact:
inside the fourteen-point colour-2 link `X = N_2(51)` the colour `2` does not occur,
the five forced spokes form a set `P` that is colour-0 independent, and the two
centres `1`, `2` are colour-0 adjacent to all of `P`.  Here we prove the rigid
structure that those hypotheses force: the remaining seven points split as
`2 + 2 + 3`, the first two classes are colour-0 cliques, and the third is
`d`-independent.  See `K14Link.md` for the sharp statement and the remaining gap.
-/

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-! ## Step 1: colour-degree cap in a triangle-free three-colouring -/

/-- In a triangle-free 3-colouring, the colour-`a` class at a vertex has at most
five points: six would induce a triangle-free two-colouring of a six-point set. -/
theorem deg3_le_five (G : EdgeCol V 3) (h : TriangleFree G) (v : V) (a : Fin 3) :
    deg G v a ≤ 5 := by
  by_contra hle
  simp only [not_le] at hle
  set S : Finset V := Finset.univ.filter (fun j : V => j ≠ v ∧ G.col v j = a) with hS
  have hScard : S.card = deg G v a := by rw [hS, deg]
  obtain ⟨T, hTS, hTcard⟩ := Finset.exists_subset_card_eq (show 6 ≤ S.card by omega)
  have hT6 : T.card = 6 := hTcard
  have hmem : ∀ x ∈ T, x ≠ v ∧ G.col v x = a := by
    intro x hx
    have hx' : x ∈ S := hTS hx
    simpa [hS] using hx'
  have hne : ∀ x ∈ T, ∀ y ∈ T, x ≠ y → G.col x y ≠ a := by
    intro x hx y hy hxy hc
    have hx' := hmem x hx
    have hy' := hmem y hy
    exact h v x y (Ne.symm hx'.1) hxy (Ne.symm hy'.1)
      ⟨by rw [hx'.2, hy'.2], by rw [hy'.2, hc]⟩
  let φ : {c : Fin 3 // c ≠ a} → Fin 2 := fun c => if c.1 = a + 1 then 0 else 1
  have hφ : Function.Injective φ := by
    rintro ⟨c, hc⟩ ⟨d, hd⟩ hcd
    simp only [φ] at hcd ⊢
    fin_cases a <;> fin_cases c <;> fin_cases d <;> simp_all
    all_goals first | exact absurd rfl hc | exact absurd rfl hd
  let G2 : EdgeCol ↥T 2 :=
    { col := fun p q =>
        if hpq : p = q then 0
        else φ ⟨G.col p.1 q.1, hne p.1 p.2 q.1 q.2 (fun hh => hpq (Subtype.ext hh))⟩
      symm := by
        intro p q
        by_cases hpq : p = q
        · subst hpq; simp
        · have hqp : q ≠ p := Ne.symm hpq
          rw [dif_neg hpq, dif_neg hqp]
          congr 1
          exact Subtype.ext (G.symm p.1 q.1) }
  have h2 : TriangleFree G2 := by
    intro p q r hpq hqr hpr hmono
    simp only [G2, dif_neg hpq, dif_neg hqr, dif_neg hpr] at hmono
    have e1 : G.col p.1 q.1 = G.col p.1 r.1 := by
      have hh := congrArg Subtype.val (hφ (by exact hmono.1))
      exact hh
    have e2 : G.col p.1 r.1 = G.col q.1 r.1 := by
      have hh := congrArg Subtype.val (hφ (by exact hmono.2))
      exact hh
    have hpq2 : p.1 ≠ q.1 := fun hh => hpq (Subtype.ext hh)
    have hqr2 : q.1 ≠ r.1 := fun hh => hqr (Subtype.ext hh)
    have hpr2 : p.1 ≠ r.1 := fun hh => hpr (Subtype.ext hh)
    exact h p.1 q.1 r.1 hpq2 hqr2 hpr2 ⟨e1, e2⟩
  exact two_colour_six G2 (by simp [Fintype.card_coe, hT6]) h2

/-- The colour-`a` neighbourhood of a point, for a three-colouring. -/
noncomputable def nb3 (G : EdgeCol V 3) (x : V) (a : Fin 3) : Finset V :=
  Finset.univ.filter (fun y => y ≠ x ∧ G.col x y = a)

theorem nb3_card (G : EdgeCol V 3) (x : V) (a : Fin 3) : (nb3 G x a).card = deg G x a := rfl

theorem mem_nb3 {G : EdgeCol V 3} {x y : V} {a : Fin 3} :
    y ∈ nb3 G x a ↔ y ≠ x ∧ G.col x y = a := by
  simp [nb3]

theorem nb3_le_five (G : EdgeCol V 3) (h : TriangleFree G) (x : V) (a : Fin 3) :
    (nb3 G x a).card ≤ 5 := by
  rw [nb3_card]; exact deg3_le_five G h x a

/-- A colour-`m` clique in a triangle-free colouring has at most two points. -/
theorem clique_le_two (G : EdgeCol V 3) (h : TriangleFree G) (A : Finset V) {m : Fin 3}
    (hA : ∀ a ∈ A, ∀ b ∈ A, a ≠ b → G.col a b = m) : A.card ≤ 2 := by
  by_contra hle
  simp only [not_le] at hle
  obtain ⟨x, hx⟩ := Finset.card_pos.mp (show 0 < A.card by omega)
  have h1 : 0 < (A.erase x).card := by rw [Finset.card_erase_of_mem hx]; omega
  obtain ⟨y, hy⟩ := Finset.card_pos.mp h1
  have h2 : 0 < ((A.erase x).erase y).card := by
    rw [Finset.card_erase_of_mem hy]
    rw [Finset.card_erase_of_mem hx] at *
    omega
  obtain ⟨z, hz⟩ := Finset.card_pos.mp h2
  have hz' : z ∈ (A.erase x).erase y := hz
  have hzy : z ≠ y := (Finset.mem_erase.mp hz').1
  have hzA : z ∈ A := Finset.mem_of_mem_erase (Finset.mem_of_mem_erase hz')
  have hyA : y ∈ A := Finset.mem_of_mem_erase hy
  have hyx : y ≠ x := (Finset.mem_erase.mp hy).1
  have hxy : x ≠ y := Ne.symm hyx
  have hzAx : z ∈ A.erase x := Finset.mem_of_mem_erase hz'
  have hxz : x ≠ z := Ne.symm (Finset.mem_erase.mp hzAx).1
  have hyz : y ≠ z := Ne.symm hzy
  have exy : G.col x y = m := hA x hx y hyA hxy
  have exz : G.col x z = m := hA x hx z hzA hxz
  have eyz : G.col y z = m := hA y hyA z hzA hyz
  exact h x y z hxy hyz hxz ⟨by rw [exy, exz], by rw [exz, eyz]⟩

/-- **K14 structure.**  In a triangle-free three-colouring of a fourteen-point set,
two distinct points `u`, `v` that are both colour-`0` adjacent to a five-point set
`P` force the remaining seven points to split into classes of sizes `2`, `2`, `3`;
the first two classes are colour-`0` cliques and the third is `d`-independent. -/
theorem k14_structure_core
    (G : EdgeCol V 3) (hG : TriangleFree G) (hV : Fintype.card V = 14)
    {u v : V} (huv : u ≠ v) {P : Finset V} (hP : P.card = 5)
    (huP : u ∉ P) (hvP : v ∉ P)
    (hu0 : ∀ p ∈ P, G.col u p = 0) (hv0 : ∀ p ∈ P, G.col v p = 0)
    {c d : Fin 3} (hc0 : c ≠ 0) (hd0 : d ≠ 0) (hcd : c ≠ d)
    (htri : ∀ x : Fin 3, x = 0 ∨ x = c ∨ x = d) (huvc : G.col u v = c) :
    ∃ A B1 B2 : Finset V,
      A.card = 2 ∧ B1.card = 2 ∧ B2.card = 3 ∧
      (∀ w, w ∈ A ↔ w ∈ Finset.univ \ (insert u (insert v P)) ∧ G.col u w = c) ∧
      (∀ w, w ∈ B1 ↔ w ∈ Finset.univ \ (insert u (insert v P)) ∧
        G.col u w = d ∧ G.col v w = c) ∧
      (∀ w, w ∈ B2 ↔ w ∈ Finset.univ \ (insert u (insert v P)) ∧
        G.col u w = d ∧ G.col v w = d) ∧
      (∀ a ∈ A, ∀ a' ∈ A, a ≠ a' → G.col a a' = 0) ∧
      (∀ b ∈ B1, ∀ b' ∈ B1, b ≠ b' → G.col b b' = 0) ∧
      (∀ y ∈ B2, ∀ y' ∈ B2, y ≠ y' → G.col y y' ≠ d) := by
  classical
  set W : Finset V := Finset.univ \ (insert u (insert v P)) with hW
  set A : Finset V := W.filter (fun w => G.col u w = c) with hA
  set B1 : Finset V := W.filter (fun w => G.col u w = d ∧ G.col v w = c) with hB1
  set B2 : Finset V := W.filter (fun w => G.col u w = d ∧ G.col v w = d) with hB2
  have hWmem : ∀ w ∈ W, w ≠ u ∧ w ≠ v ∧ w ∉ P := by
    intro w hw
    rw [hW, Finset.mem_sdiff, Finset.mem_insert, Finset.mem_insert] at hw
    obtain ⟨-, h⟩ := hw
    push_neg at h
    exact h
  have hclass_u : nb3 G u 0 = P := by
    have hsub : P ⊆ nb3 G u 0 := by
      intro p hp
      rw [mem_nb3]
      exact ⟨fun h => huP (h ▸ hp), hu0 p hp⟩
    exact (Finset.eq_of_subset_of_card_le hsub (by rw [hP]; exact deg3_le_five G hG u 0)).symm
  have hclass_v : nb3 G v 0 = P := by
    have hsub : P ⊆ nb3 G v 0 := by
      intro p hp
      rw [mem_nb3]
      exact ⟨fun h => hvP (h ▸ hp), hv0 p hp⟩
    exact (Finset.eq_of_subset_of_card_le hsub (by rw [hP]; exact deg3_le_five G hG v 0)).symm
  have hW0u : ∀ w ∈ W, G.col u w ≠ 0 := by
    intro w hw h0
    have hm : w ∈ nb3 G u 0 := by rw [mem_nb3]; exact ⟨(hWmem w hw).1, h0⟩
    rw [hclass_u] at hm
    exact (hWmem w hw).2.2 hm
  have hW0v : ∀ w ∈ W, G.col v w ≠ 0 := by
    intro w hw h0
    have hm : w ∈ nb3 G v 0 := by rw [mem_nb3]; exact ⟨(hWmem w hw).2.1, h0⟩
    rw [hclass_v] at hm
    exact (hWmem w hw).2.2 hm
  have hWcard : W.card = 7 := by
    have h1 : W.card + (insert u (insert v P)).card = Fintype.card V := by
      rw [hW]
      exact Finset.card_sdiff_add_card_eq_card (Finset.subset_univ _)
    have h2 : (insert u (insert v P)).card = 7 := by
      have h1' : u ∉ insert v P := by
        rw [Finset.mem_insert]
        push_neg
        exact ⟨huv, huP⟩
      rw [Finset.card_insert_of_notMem h1', Finset.card_insert_of_notMem hvP, hP]
    rw [h2, hV] at h1
    omega
  have mA : ∀ w, w ∈ A ↔ w ∈ W ∧ G.col u w = c := by
    intro w; rw [hA, Finset.mem_filter]
  have mB1 : ∀ w, w ∈ B1 ↔ w ∈ W ∧ G.col u w = d ∧ G.col v w = c := by
    intro w; rw [hB1, Finset.mem_filter]
  have mB2 : ∀ w, w ∈ B2 ↔ w ∈ W ∧ G.col u w = d ∧ G.col v w = d := by
    intro w; rw [hB2, Finset.mem_filter]
  have hunion : A ∪ B1 ∪ B2 = W := by
    ext w
    rw [Finset.mem_union, Finset.mem_union, mA, mB1, mB2]
    constructor
    · rintro ((⟨hw, -⟩ | ⟨hw, -, -⟩) | ⟨hw, -, -⟩) <;> exact hw
    · intro hw
      have hu0' := hW0u w hw
      have hv0' := hW0v w hw
      rcases htri (G.col u w) with h | h | h
      · exact absurd h hu0'
      · exact Or.inl (Or.inl ⟨hw, h⟩)
      · rcases htri (G.col v w) with h' | h' | h'
        · exact absurd h' hv0'
        · exact Or.inl (Or.inr ⟨hw, h, h'⟩)
        · exact Or.inr ⟨hw, h, h'⟩
  have hdA1 : Disjoint A B1 := by
    rw [Finset.disjoint_left]
    intro w hw hw'
    have h1 : G.col u w = c := ((mA w).mp hw).2
    have h2 : G.col u w = d := ((mB1 w).mp hw').2.1
    exact hcd (h1.symm.trans h2)
  have hdA2 : Disjoint A B2 := by
    rw [Finset.disjoint_left]
    intro w hw hw'
    have h1 : G.col u w = c := ((mA w).mp hw).2
    have h2 : G.col u w = d := ((mB2 w).mp hw').2.1
    exact hcd (h1.symm.trans h2)
  have hdB12 : Disjoint B1 B2 := by
    rw [Finset.disjoint_left]
    intro w hw hw'
    have h1 : G.col v w = c := ((mB1 w).mp hw).2.2
    have h2 : G.col v w = d := ((mB2 w).mp hw').2.2
    exact hcd (h1.symm.trans h2)
  have hcardsum : A.card + B1.card + B2.card = 7 := by
    have h1 := Finset.card_union_of_disjoint hdA1
    have hdU : Disjoint (A ∪ B1) B2 := Finset.disjoint_union_left.mpr ⟨hdA2, hdB12⟩
    have h2 := Finset.card_union_of_disjoint hdU
    rw [hunion, hWcard] at h2
    omega
  have hAcl : ∀ a ∈ A, ∀ a' ∈ A, a ≠ a' → G.col a a' = 0 := by
    intro a ha a' ha' hne
    have hwa : a ∈ W := ((mA a).mp ha).1
    have hwa' : a' ∈ W := ((mA a').mp ha').1
    obtain ⟨hau, hav, -⟩ := hWmem a hwa
    obtain ⟨ha'u, ha'v, -⟩ := hWmem a' hwa'
    have hca : G.col u a = c := ((mA a).mp ha).2
    have hca' : G.col u a' = c := ((mA a').mp ha').2
    have hva : G.col v a = d := by
      have hvc : G.col v a ≠ c := fun hh =>
        hG u v a huv (Ne.symm hav) (Ne.symm hau) ⟨by rw [huvc, hca], by rw [hca, hh]⟩
      rcases htri (G.col v a) with h | h | h
      · exact absurd h (hW0v a hwa)
      · exact absurd h hvc
      · exact h
    have hva' : G.col v a' = d := by
      have hvc : G.col v a' ≠ c := fun hh =>
        hG u v a' huv (Ne.symm ha'v) (Ne.symm ha'u) ⟨by rw [huvc, hca'], by rw [hca', hh]⟩
      rcases htri (G.col v a') with h | h | h
      · exact absurd h (hW0v a' hwa')
      · exact absurd h hvc
      · exact h
    have h1 : G.col a a' ≠ c := fun hh =>
      hG u a a' (Ne.symm hau) hne (Ne.symm ha'u) ⟨by rw [hca, hca'], by rw [hca', hh]⟩
    have h2 : G.col a a' ≠ d := fun hh =>
      hG v a a' (Ne.symm hav) hne (Ne.symm ha'v) ⟨by rw [hva, hva'], by rw [hva', hh]⟩
    rcases htri (G.col a a') with h | h | h
    · exact h
    · exact absurd h h1
    · exact absurd h h2
  have hB1cl : ∀ b ∈ B1, ∀ b' ∈ B1, b ≠ b' → G.col b b' = 0 := by
    intro b hb b' hb' hne
    have hwb : b ∈ W := ((mB1 b).mp hb).1
    have hwb' : b' ∈ W := ((mB1 b').mp hb').1
    obtain ⟨hbu, hbv, -⟩ := hWmem b hwb
    obtain ⟨hb'u, hb'v, -⟩ := hWmem b' hwb'
    have hdb : G.col u b = d := ((mB1 b).mp hb).2.1
    have hdb' : G.col u b' = d := ((mB1 b').mp hb').2.1
    have hcb : G.col v b = c := ((mB1 b).mp hb).2.2
    have hcb' : G.col v b' = c := ((mB1 b').mp hb').2.2
    have h1 : G.col b b' ≠ d := fun hh =>
      hG u b b' (Ne.symm hbu) hne (Ne.symm hb'u) ⟨by rw [hdb, hdb'], by rw [hdb', hh]⟩
    have h2 : G.col b b' ≠ c := fun hh =>
      hG v b b' (Ne.symm hbv) hne (Ne.symm hb'v) ⟨by rw [hcb, hcb'], by rw [hcb', hh]⟩
    rcases htri (G.col b b') with h | h | h
    · exact h
    · exact absurd h h2
    · exact absurd h h1
  have hB2ind : ∀ y ∈ B2, ∀ y' ∈ B2, y ≠ y' → G.col y y' ≠ d := by
    intro y hy y' hy' hne hh
    have hwy : y ∈ W := ((mB2 y).mp hy).1
    obtain ⟨hyu, -, -⟩ := hWmem y hwy
    obtain ⟨hy'u, -, -⟩ := hWmem y' (((mB2 y').mp hy').1)
    have hdy : G.col u y = d := ((mB2 y).mp hy).2.1
    have hdy' : G.col u y' = d := ((mB2 y').mp hy').2.1
    exact hG u y y' (Ne.symm hyu) hne (Ne.symm hy'u) ⟨by rw [hdy, hdy'], by rw [hdy', hh]⟩
  have hAB2 : A.card + B2.card ≤ 5 := by
    have hsub : A ∪ B2 ⊆ nb3 G v d := by
      intro w hw
      rcases Finset.mem_union.mp hw with hwA | hwB
      · have hwW : w ∈ W := ((mA w).mp hwA).1
        obtain ⟨hwu, hwv, -⟩ := hWmem w hwW
        have hcw : G.col u w = c := ((mA w).mp hwA).2
        have hvc : G.col v w ≠ c := fun hh =>
          hG u v w huv (Ne.symm hwv) (Ne.symm hwu) ⟨by rw [huvc, hcw], by rw [hcw, hh]⟩
        have hvd : G.col v w = d := by
          rcases htri (G.col v w) with h | h | h
          · exact absurd h (hW0v w hwW)
          · exact absurd h hvc
          · exact h
        rw [mem_nb3]; exact ⟨hwv, hvd⟩
      · have hwW : w ∈ W := ((mB2 w).mp hwB).1
        obtain ⟨-, hwv, -⟩ := hWmem w hwW
        have hvd : G.col v w = d := ((mB2 w).mp hwB).2.2
        rw [mem_nb3]; exact ⟨hwv, hvd⟩
    have hcard := Finset.card_le_card hsub
    have hun := Finset.card_union_of_disjoint hdA2
    have hle := deg3_le_five G hG v d
    rw [nb3_card] at hcard
    omega
  have hB1B2 : B1.card + B2.card ≤ 5 := by
    have hsub : B1 ∪ B2 ⊆ nb3 G u d := by
      intro w hw
      rcases Finset.mem_union.mp hw with hw1 | hw2
      · have hwW : w ∈ W := ((mB1 w).mp hw1).1
        obtain ⟨hwu, -, -⟩ := hWmem w hwW
        have hud : G.col u w = d := ((mB1 w).mp hw1).2.1
        rw [mem_nb3]; exact ⟨hwu, hud⟩
      · have hwW : w ∈ W := ((mB2 w).mp hw2).1
        obtain ⟨hwu, -, -⟩ := hWmem w hwW
        have hud : G.col u w = d := ((mB2 w).mp hw2).2.1
        rw [mem_nb3]; exact ⟨hwu, hud⟩
    have hcard := Finset.card_le_card hsub
    have hun := Finset.card_union_of_disjoint hdB12
    have hle := deg3_le_five G hG u d
    rw [nb3_card] at hcard
    omega
  have hA2 : A.card ≤ 2 := clique_le_two G hG A hAcl
  have hB1_2 : B1.card ≤ 2 := clique_le_two G hG B1 hB1cl
  rw [hW] at mA mB1 mB2
  exact ⟨A, B1, B2, by omega, by omega, by omega, mA, mB1, mB2, hAcl, hB1cl, hB2ind⟩

/-- **The five-point link is a pair of complementary five-cycles.**  In a
triangle-free three-colouring, a five-point set with no colour-`0` edge is
`c`-coloured and `d`-coloured exactly as two complementary five-cycles: every
point has exactly two neighbours of each of the two colours. -/
theorem five_set_cycle
    (G : EdgeCol V 3) (hG : TriangleFree G) {P : Finset V} (hP : P.card = 5)
    (hind : ∀ p ∈ P, ∀ q ∈ P, p ≠ q → G.col p q ≠ 0)
    {c d : Fin 3} (hcd : c ≠ d)
    (htri : ∀ x : Fin 3, x = 0 ∨ x = c ∨ x = d) :
    ∀ p ∈ P,
      (P.filter (fun q => q ≠ p ∧ G.col p q = c)).card = 2 ∧
      (P.filter (fun q => q ≠ p ∧ G.col p q = d)).card = 2 := by
  intro p hp
  set S : Finset V := P.erase p with hS
  have hScard : S.card = 4 := by rw [hS, Finset.card_erase_of_mem hp, hP]
  have hmem : ∀ q ∈ S, q ≠ p ∧ G.col p q ≠ 0 := by
    intro q hq
    rw [hS, Finset.mem_erase] at hq
    exact ⟨hq.1, hind p hp q hq.2 (Ne.symm hq.1)⟩
  have hsplit : (S.filter (fun q => G.col p q = c)).card +
      (S.filter (fun q => G.col p q = d)).card = S.card := by
    have h1 : S.filter (fun q => ¬ (G.col p q = c)) = S.filter (fun q => G.col p q = d) := by
      apply Finset.filter_congr
      intro q hq
      constructor
      · intro hq'
        rcases htri (G.col p q) with h | h | h
        · exact absurd h (hmem q hq).2
        · exact absurd h hq'
        · exact h
      · intro h hh
        exact hcd (hh.symm.trans h)
    have h2 := Finset.card_filter_add_card_filter_not (s := S) (fun q => G.col p q = c)
    rw [h1] at h2
    omega
  have hc2 : (S.filter (fun q => G.col p q = c)).card ≤ 2 := by
    apply clique_le_two G hG _ (m := d)
    intro q hq q' hq' hqq'
    have hq1 := Finset.mem_filter.mp hq
    have hq1' := Finset.mem_filter.mp hq'
    have h1 : G.col q q' ≠ 0 := by
      apply hind
      · rw [hS] at hq1; exact Finset.mem_of_mem_erase hq1.1
      · rw [hS] at hq1'; exact Finset.mem_of_mem_erase hq1'.1
      · exact hqq'
    have h2 : G.col q q' ≠ c := by
      intro hh
      refine hG p q q' (hmem q hq1.1).1.symm hqq' (hmem q' hq1'.1).1.symm ?_
      exact ⟨by rw [hq1.2, hq1'.2], by rw [hq1'.2, hh]⟩
    rcases htri (G.col q q') with h | h | h
    · exact absurd h h1
    · exact absurd h h2
    · exact h
  have hd2 : (S.filter (fun q => G.col p q = d)).card ≤ 2 := by
    apply clique_le_two G hG _ (m := c)
    intro q hq q' hq' hqq'
    have hq1 := Finset.mem_filter.mp hq
    have hq1' := Finset.mem_filter.mp hq'
    have h1 : G.col q q' ≠ 0 := by
      apply hind
      · rw [hS] at hq1; exact Finset.mem_of_mem_erase hq1.1
      · rw [hS] at hq1'; exact Finset.mem_of_mem_erase hq1'.1
      · exact hqq'
    have h2 : G.col q q' ≠ d := by
      intro hh
      refine hG p q q' (hmem q hq1.1).1.symm hqq' (hmem q' hq1'.1).1.symm ?_
      exact ⟨by rw [hq1.2, hq1'.2], by rw [hq1'.2, hh]⟩
    rcases htri (G.col q q') with h | h | h
    · exact absurd h h1
    · exact h
    · exact absurd h h2
  have e1 : (P.filter (fun q => q ≠ p ∧ G.col p q = c)).card
      = (S.filter (fun q => G.col p q = c)).card := by
    congr 1
    ext q
    simp only [hS, Finset.mem_filter, Finset.mem_erase]
    tauto
  have e2 : (P.filter (fun q => q ≠ p ∧ G.col p q = d)).card
      = (S.filter (fun q => G.col p q = d)).card := by
    congr 1
    ext q
    simp only [hS, Finset.mem_filter, Finset.mem_erase]
    tauto
  rw [e1, e2]
  omega

/-- **Density of the red link.**  Outside a five-point set `P` with no colour-`0`
edge, every point has a colour-`0` neighbour in `P`: at most two points of `P` can
carry each of the other two colours. -/
theorem exists_red_neighbour_in_five
    (G : EdgeCol V 3) (hG : TriangleFree G) {P : Finset V} (hP : P.card = 5)
    (hind : ∀ p ∈ P, ∀ q ∈ P, p ≠ q → G.col p q ≠ 0)
    {c d : Fin 3} (hcd : c ≠ d)
    (htri : ∀ x : Fin 3, x = 0 ∨ x = c ∨ x = d)
    {w : V} (hw : w ∉ P) : ∃ p ∈ P, G.col w p = 0 := by
  by_contra hcon
  simp only [not_exists, not_and] at hcon
  set Pc : Finset V := P.filter (fun q => G.col w q = c) with hPc
  set Pd : Finset V := P.filter (fun q => G.col w q = d) with hPd
  have hPc2 : Pc.card ≤ 2 := by
    apply clique_le_two G hG _ (m := d)
    intro q hq q' hq' hqq'
    have hq1 := Finset.mem_filter.mp hq
    have hq1' := Finset.mem_filter.mp hq'
    have h1 : G.col q q' ≠ 0 := hind q hq1.1 q' hq1'.1 hqq'
    have h2 : G.col q q' ≠ c := by
      intro hh
      exact hG w q q' (by intro h; exact hw (h ▸ hq1.1)) hqq'
        (by intro h; exact hw (h ▸ hq1'.1)) ⟨by rw [hq1.2, hq1'.2], by rw [hq1'.2, hh]⟩
    rcases htri (G.col q q') with h | h | h
    · exact absurd h h1
    · exact absurd h h2
    · exact h
  have hPd2 : Pd.card ≤ 2 := by
    apply clique_le_two G hG _ (m := c)
    intro q hq q' hq' hqq'
    have hq1 := Finset.mem_filter.mp hq
    have hq1' := Finset.mem_filter.mp hq'
    have h1 : G.col q q' ≠ 0 := hind q hq1.1 q' hq1'.1 hqq'
    have h2 : G.col q q' ≠ d := by
      intro hh
      exact hG w q q' (by intro h; exact hw (h ▸ hq1.1)) hqq'
        (by intro h; exact hw (h ▸ hq1'.1)) ⟨by rw [hq1.2, hq1'.2], by rw [hq1'.2, hh]⟩
    rcases htri (G.col q q') with h | h | h
    · exact absurd h h1
    · exact h
    · exact absurd h h2
  have hcover : P ⊆ Pc ∪ Pd := by
    intro q hq
    have hq0 : G.col w q ≠ 0 := by
      intro h0; exact hcon q hq h0
    rcases htri (G.col w q) with h | h | h
    · exact absurd h hq0
    · exact Finset.mem_union_left _ (Finset.mem_filter.mpr ⟨hq, h⟩)
    · exact Finset.mem_union_right _ (Finset.mem_filter.mpr ⟨hq, h⟩)
  have hun : (Pc ∪ Pd).card ≤ Pc.card + Pd.card := Finset.card_union_le _ _
  have hle := Finset.card_le_card hcover
  rw [hP] at hle
  omega

end K58

namespace K58

#print axioms K58.deg3_le_five
#print axioms K58.nb3_le_five
#print axioms K58.clique_le_two
#print axioms K58.k14_structure_core
#print axioms K58.five_set_cycle
#print axioms K58.exists_red_neighbour_in_five

end K58
