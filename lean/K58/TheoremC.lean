/-
Theorem C for K58.  This file is self-contained apart from the existing
axiom-clean K58 attachment and degree-cap lemmas.
-/
import K58.Attachment

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- If two of three non-`c` colour degrees are at most 12, they cannot be
distinct: the third non-`c` degree is at most 16, while the three degrees sum
to at least 41. -/
lemma colour_eq_of_two_small (f : Fin 4 → ℕ) (hf : ∑ e, f e = 57)
    (hmax : ∀ e, f e ≤ 16) (c a b : Fin 4)
    (hac : a ≠ c) (hbc : b ≠ c) (hc : 15 ≤ f c)
    (ha : f a ≤ 12) (hb : f b ≤ 12) : a = b := by
  by_contra hab
  fin_cases c <;> fin_cases a <;> fin_cases b <;>
    simp_all only [Fin.sum_univ_four, Fin.isValue, Fin.reduceFinMk,
      ne_eq, not_true, not_false_eq_true] <;>
    (have h0 := hmax 0; have h1 := hmax 1; have h2 := hmax 2; have h3 := hmax 3; omega)

/-- Three pairwise-distinct non-`c` degrees bounded by 12, 13 and 13 sum to at
most 38, again contradicting the lower bound 41. -/
lemma colour_eq_of_three_small (f : Fin 4 → ℕ) (hf : ∑ e, f e = 57)
    (hmax : ∀ e, f e ≤ 16) (c d a b : Fin 4)
    (hdc : d ≠ c) (hac : a ≠ c) (hbc : b ≠ c)
    (had : a ≠ d) (hbd : b ≠ d) (hc : 15 ≤ f c)
    (hd : f d ≤ 12) (ha : f a ≤ 13) (hb : f b ≤ 13) : a = b := by
  by_contra hab
  fin_cases c <;> fin_cases d <;> fin_cases a <;> fin_cases b <;>
    simp_all only [Fin.sum_univ_four, Fin.isValue, Fin.reduceFinMk,
      ne_eq, not_true, not_false_eq_true] <;>
    (have h0 := hmax 0; have h1 := hmax 1; have h2 := hmax 2; have h3 := hmax 3; omega)

lemma card_sdiff_le_of_card_le_inter {n k : ℕ} (A B : Finset V)
    (hA : A.card ≤ n) (hinter : k ≤ (A ∩ B).card) : (A \ B).card ≤ n - k := by
  have h := Finset.card_sdiff_add_card_inter A B
  omega

/-- The supplied class bound, with the orientation written explicitly. -/
lemma partner_degree_le (G : EdgeCol V 4) (hG : TriangleFree G)
    {q p : V} (hqp : q ≠ p) (c : Fin 4) (hc : G.col q p ≠ c) :
    deg G q (G.col q p) ≤ 11 + (nbrs G p c \ nbrs G q c).card := by
  have ha := attachment_bound G hG hqp c (fun h => hc h.symm)
  rw [Finset.inter_comm (nbrs G q c) (nbrs G p c)] at ha
  have hc := Finset.card_sdiff_add_card_inter (nbrs G p c) (nbrs G q c)
  have hp := deg_eq_card_nbrs G p c
  omega

/-- Two sets meeting a 16-point set in at least 15 points meet each other in at
least 14 points. -/
lemma inter_card_ge_fourteen (A B C : Finset V) (hC : C.card ≤ 16)
    (hAC : 15 ≤ (A ∩ C).card) (hBC : 15 ≤ (B ∩ C).card) :
    14 ≤ (A ∩ B).card := by
  have hsub : (A ∩ C) ∪ (B ∩ C) ⊆ C :=
    Finset.union_subset Finset.inter_subset_right Finset.inter_subset_right
  have hu : ((A ∩ C) ∪ (B ∩ C)).card ≤ 16 :=
    (Finset.card_le_card hsub).trans hC
  have h := Finset.card_union_add_card_inter (A ∩ C) (B ∩ C)
  have ht : 14 ≤ ((A ∩ C) ∩ (B ∩ C)).card := by omega
  apply ht.trans
  apply Finset.card_le_card
  intro x hx
  simp only [Finset.mem_inter] at hx ⊢
  exact ⟨hx.1.1, hx.2.1⟩

/-- **Theorem C.**  No four vertices with the stated almost-equal critical
`c`-neighbourhoods can occur in a triangle-free 4-colouring of `K58`.
The six explicit distinctness hypotheses are the graph meaning of "pairwise
not joined"; the diagonal colour in `EdgeCol` is only a dummy value. -/
theorem theoremC (G : EdgeCol V 4) (hG : TriangleFree G) (hV : Fintype.card V = 58)
    (c : Fin 4) (x0 x1 x2 x3 : V)
    (h01 : x0 ≠ x1) (h02 : x0 ≠ x2) (h03 : x0 ≠ x3)
    (h12 : x1 ≠ x2) (h13 : x1 ≠ x3) (h23 : x2 ≠ x3)
    (hc01 : G.col x0 x1 ≠ c) (hc02 : G.col x0 x2 ≠ c)
    (hc03 : G.col x0 x3 ≠ c) (hc12 : G.col x1 x2 ≠ c)
    (hc13 : G.col x1 x3 ≠ c) (hc23 : G.col x2 x3 ≠ c)
    (hm0 : deg G x0 c = 15 ∨ deg G x0 c = 16)
    (hm1 : deg G x1 c = 15 ∨ deg G x1 c = 16)
    (hm2 : deg G x2 c = 15 ∨ deg G x2 c = 16)
    (hm3 : deg G x3 c = 15 ∨ deg G x3 c = 16)
    (hI10 : 15 ≤ (nbrs G x1 c ∩ nbrs G x0 c).card)
    (hI20 : 15 ≤ (nbrs G x2 c ∩ nbrs G x0 c).card)
    (hI30 : 15 ≤ (nbrs G x3 c ∩ nbrs G x0 c).card) : False := by
  have hm0' : 15 ≤ deg G x0 c := by rcases hm0 with h | h <;> omega
  have hm1' : 15 ≤ deg G x1 c := by rcases hm1 with h | h <;> omega
  have hm2' : 15 ≤ deg G x2 c := by rcases hm2 with h | h <;> omega
  have hmax (q : V) (e : Fin 4) : deg G q e ≤ 16 := deg_le_sixteen G hG q e
  have hs0 : ∑ e : Fin 4, deg G x0 e = 57 := by simpa [hV] using sum_deg G x0
  have hs1 : ∑ e : Fin 4, deg G x1 e = 57 := by simpa [hV] using sum_deg G x1
  have hs2 : ∑ e : Fin 4, deg G x2 e = 57 := by simpa [hV] using sum_deg G x2
  have hZ0 : (nbrs G x0 c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact hmax x0 c
  have hZ1 : (nbrs G x1 c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact hmax x1 c
  have hZ2 : (nbrs G x2 c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact hmax x2 c
  have hZ3 : (nbrs G x3 c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact hmax x3 c

  -- All difference bounds used below are oriented exactly as in `partner_degree_le`.
  have hD10 : (nbrs G x1 c \ nbrs G x0 c).card ≤ 1 := by
    simpa using card_sdiff_le_of_card_le_inter (n := 16) (k := 15)
      (nbrs G x1 c) (nbrs G x0 c) hZ1 hI10
  have hD20 : (nbrs G x2 c \ nbrs G x0 c).card ≤ 1 := by
    simpa using card_sdiff_le_of_card_le_inter (n := 16) (k := 15)
      (nbrs G x2 c) (nbrs G x0 c) hZ2 hI20
  have hD30 : (nbrs G x3 c \ nbrs G x0 c).card ≤ 1 := by
    simpa using card_sdiff_le_of_card_le_inter (n := 16) (k := 15)
      (nbrs G x3 c) (nbrs G x0 c) hZ3 hI30
  have hD01 : (nbrs G x0 c \ nbrs G x1 c).card ≤ 1 := by
    apply (show (nbrs G x0 c \ nbrs G x1 c).card ≤ 16 - 15 → _ by omega)
    apply card_sdiff_le_of_card_le_inter _ _ hZ0
    rwa [Finset.inter_comm]
  have hD02 : (nbrs G x0 c \ nbrs G x2 c).card ≤ 1 := by
    apply (show (nbrs G x0 c \ nbrs G x2 c).card ≤ 16 - 15 → _ by omega)
    apply card_sdiff_le_of_card_le_inter _ _ hZ0
    rwa [Finset.inter_comm]

  have hI12 : 14 ≤ (nbrs G x1 c ∩ nbrs G x2 c).card :=
    inter_card_ge_fourteen _ _ _ hZ0 hI10 hI20
  have hI13 : 14 ≤ (nbrs G x1 c ∩ nbrs G x3 c).card :=
    inter_card_ge_fourteen _ _ _ hZ0 hI10 hI30
  have hI23 : 14 ≤ (nbrs G x2 c ∩ nbrs G x3 c).card :=
    inter_card_ge_fourteen _ _ _ hZ0 hI20 hI30
  have hD21 : (nbrs G x2 c \ nbrs G x1 c).card ≤ 2 := by
    apply (show (nbrs G x2 c \ nbrs G x1 c).card ≤ 16 - 14 → _ by omega)
    apply card_sdiff_le_of_card_le_inter _ _ hZ2
    rwa [Finset.inter_comm]
  have hD31 : (nbrs G x3 c \ nbrs G x1 c).card ≤ 2 := by
    apply (show (nbrs G x3 c \ nbrs G x1 c).card ≤ 16 - 14 → _ by omega)
    apply card_sdiff_le_of_card_le_inter _ _ hZ3
    rwa [Finset.inter_comm]
  have hD12 : (nbrs G x1 c \ nbrs G x2 c).card ≤ 2 := by
    apply (show (nbrs G x1 c \ nbrs G x2 c).card ≤ 16 - 14 → _ by omega)
    apply card_sdiff_le_of_card_le_inter _ _ hZ1 hI12
  have hD32 : (nbrs G x3 c \ nbrs G x2 c).card ≤ 2 := by
    apply (show (nbrs G x3 c \ nbrs G x2 c).card ≤ 16 - 14 → _ by omega)
    apply card_sdiff_le_of_card_le_inter _ _ hZ3
    rwa [Finset.inter_comm]

  -- Step 1: at x0 every edge to x1,x2,x3 has a class of size at most 12.
  have hb01 : deg G x0 (G.col x0 x1) ≤ 12 := by
    have h := partner_degree_le G hG h01 c hc01
    omega
  have hb02 : deg G x0 (G.col x0 x2) ≤ 12 := by
    have h := partner_degree_le G hG h02 c hc02
    omega
  have hb03 : deg G x0 (G.col x0 x3) ≤ 12 := by
    have h := partner_degree_le G hG h03 c hc03
    omega
  have heq0102 : G.col x0 x1 = G.col x0 x2 :=
    colour_eq_of_two_small _ hs0 (hmax x0) c _ _ hc01 hc02 hm0' hb01 hb02
  have heq0103 : G.col x0 x1 = G.col x0 x3 :=
    colour_eq_of_two_small _ hs0 (hmax x0) c _ _ hc01 hc03 hm0' hb01 hb03

  -- Symmetric endpoint data needed by the two Step-2 applications.
  have h10 : x1 ≠ x0 := Ne.symm h01
  have h20 : x2 ≠ x0 := Ne.symm h02
  have h21 : x2 ≠ x1 := Ne.symm h12
  have hc10 : G.col x1 x0 ≠ c := by rwa [G.symm x1 x0]
  have hc20 : G.col x2 x0 ≠ c := by rwa [G.symm x2 x0]
  have hc21 : G.col x2 x1 ≠ c := by rwa [G.symm x2 x1]

  -- If an edge among x1,x2,x3 had the common x0-partner colour, it would
  -- close a monochromatic triangle with x0.  These are the essential
  -- non-degeneracy facts allowing the 12+13+13 bound to cover three classes.
  have hn12 : G.col x1 x2 ≠ G.col x0 x1 := by
    intro h
    exact hG x0 x1 x2 h01 h12 h02
      ⟨heq0102, heq0102.symm.trans h.symm⟩
  have hn13 : G.col x1 x3 ≠ G.col x0 x1 := by
    intro h
    exact hG x0 x1 x3 h01 h13 h03
      ⟨heq0103, heq0103.symm.trans h.symm⟩
  have hn23 : G.col x2 x3 ≠ G.col x0 x1 := by
    intro h
    have heq0203 : G.col x0 x2 = G.col x0 x3 := heq0102.symm.trans heq0103
    exact hG x0 x2 x3 h02 h23 h03
      ⟨heq0203, heq0203.symm.trans (heq0102.symm.trans h.symm)⟩

  -- Step 2 at x1.
  have hb10 : deg G x1 (G.col x1 x0) ≤ 12 := by
    have h := partner_degree_le G hG h10 c hc10
    omega
  have hb12 : deg G x1 (G.col x1 x2) ≤ 13 := by
    have h := partner_degree_le G hG h12 c hc12
    omega
  have hb13 : deg G x1 (G.col x1 x3) ≤ 13 := by
    have h := partner_degree_le G hG h13 c hc13
    omega
  have hn12' : G.col x1 x2 ≠ G.col x1 x0 := by rwa [G.symm x1 x0]
  have hn13' : G.col x1 x3 ≠ G.col x1 x0 := by rwa [G.symm x1 x0]
  have heq1 : G.col x1 x2 = G.col x1 x3 :=
    colour_eq_of_three_small _ hs1 (hmax x1) c _ _ _
      hc10 hc12 hc13 hn12' hn13' hm1' hb10 hb12 hb13

  -- Step 2 at x2, with exactly the same bounds after interchanging x1 and x2.
  have hb20 : deg G x2 (G.col x2 x0) ≤ 12 := by
    have h := partner_degree_le G hG h20 c hc20
    omega
  have hb21 : deg G x2 (G.col x2 x1) ≤ 13 := by
    have h := partner_degree_le G hG h21 c hc21
    omega
  have hb23 : deg G x2 (G.col x2 x3) ≤ 13 := by
    have h := partner_degree_le G hG h23 c hc23
    omega
  have hn21' : G.col x2 x1 ≠ G.col x2 x0 := by
    rw [G.symm x2 x1, G.symm x2 x0, ← heq0102]
    exact hn12
  have hn23' : G.col x2 x3 ≠ G.col x2 x0 := by
    rw [G.symm x2 x0, ← heq0102]
    exact hn23
  have heq2 : G.col x2 x1 = G.col x2 x3 :=
    colour_eq_of_three_small _ hs2 (hmax x2) c _ _ _
      hc20 hc21 hc23 hn21' hn23' hm2' hb20 hb21 hb23

  -- The two equalities make x1,x2,x3 a monochromatic triangle.
  exact hG x1 x2 x3 h12 h23 h13
    ⟨heq1, heq1.symm.trans ((G.symm x1 x2).trans heq2)⟩

end K58

#print axioms K58.theoremC
