/-
Lemma D for triangle-free edge-four-colourings, and its two-partner consequences.
The development is deliberately independent of Theorem C.
-/
import K58.Attachment

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- The sharp endpoint form of the attachment partition.  The endpoint `p`
contributes one, the two passive parts contribute at most five each, and the
remaining part is precisely `N_d(x) ∩ Z_p`. -/
lemma degree_le_eleven_add_cpart (G : EdgeCol V 4) (hG : TriangleFree G)
    {x p : V} (hxp : x ≠ p) (c : Fin 4) (hc : G.col x p ≠ c) :
    deg G x (G.col x p) ≤
      11 + (nbrs G x (G.col x p) ∩ nbrs G p c).card := by
  classical
  set d : Fin 4 := G.col x p with hd
  have hdc : d ≠ c := fun h => hc (hd.symm.trans h)
  set S : Finset V := nbrs G x d with hS
  set Q : Finset V := S ∩ nbrs G p c with hQ
  set Uc : Finset (Fin 4) := (Finset.univ.erase d).erase c with hUc
  have hUccard : Uc.card = 2 := by
    have hq_mem : c ∈ Finset.univ.erase d := by simp [Ne.symm hdc]
    have hp_mem : d ∈ Finset.univ := Finset.mem_univ d
    rw [hUc, Finset.card_erase_of_mem hq_mem, Finset.card_erase_of_mem hp_mem,
      Finset.card_univ, Fintype.card_fin]
  obtain ⟨a, b, hab, hUcab⟩ := Finset.card_eq_two.mp hUccard
  have hmemUc : ∀ e : Fin 4, e ≠ d → e ≠ c → e ∈ Uc := by
    intro e h1 h2
    simp [hUc, h1, h2]
  have hUcelim : ∀ e : Fin 4, e ∈ Uc → e = a ∨ e = b := by
    intro e he
    rw [hUcab] at he
    simpa using he
  have had : a ≠ d := by
    have ha : a ∈ Uc := by rw [hUcab]; simp
    have h1 : a ≠ d := by
      have h2 := ha
      simp only [hUc, Finset.mem_erase, Finset.mem_univ, and_true] at h2
      exact h2.2
    exact h1
  have hbd : b ≠ d := by
    have hb : b ∈ Uc := by rw [hUcab]; simp
    have h1 : b ≠ d := by
      have h2 := hb
      simp only [hUc, Finset.mem_erase, Finset.mem_univ, and_true] at h2
      exact h2.2
    exact h1
  have hcover : S ⊆ {p} ∪ Q ∪ (S ∩ nbrs G p a) ∪ (S ∩ nbrs G p b) := by
    intro r hr
    have hrx : r ≠ x := (mem_nbrs.mp hr).1
    have hcol : G.col x r = d := (mem_nbrs.mp hr).2
    rw [Finset.mem_union, Finset.mem_union, Finset.mem_union]
    by_cases hrp : r = p
    · exact Or.inl (Or.inl (Or.inl (by simp [hrp])))
    · have hne : G.col p r ≠ d := by
        intro h
        have h1 : G.col x p = G.col x r := hd.symm.trans hcol.symm
        have h2 : G.col x r = G.col p r := by rw [hcol, h]
        exact hG x p r hxp (Ne.symm hrp) (Ne.symm hrx) ⟨h1, h2⟩
      by_cases hpc : G.col p r = c
      · have hrQ : r ∈ Q := by
          rw [hQ]
          exact Finset.mem_inter.mpr ⟨hr, by rw [mem_nbrs]; exact ⟨hrp, hpc⟩⟩
        exact Or.inl (Or.inl (Or.inr hrQ))
      · have hmem : G.col p r ∈ Uc := hmemUc _ hne hpc
        rcases hUcelim _ hmem with h | h
        · have hrI : r ∈ S ∩ nbrs G p a := by
            refine Finset.mem_inter.mpr ⟨hr, ?_⟩
            rw [mem_nbrs]
            exact ⟨hrp, h⟩
          exact Or.inl (Or.inr hrI)
        · have hrI : r ∈ S ∩ nbrs G p b := by
            refine Finset.mem_inter.mpr ⟨hr, ?_⟩
            rw [mem_nbrs]
            exact ⟨hrp, h⟩
          exact Or.inr hrI
  have hpart : ∀ e : Fin 4, e ∈ Uc → (S ∩ nbrs G p e).card ≤ 5 := by
    intro e he
    have hed : e ≠ d := by
      have h2 := he
      simp only [hUc, Finset.mem_erase, Finset.mem_univ, and_true] at h2
      exact h2.2
    have hde : d ≠ e := fun h => hed h.symm
    refine card_le_five_of_two_colours G hG _ d e hde ?_
    rintro r hr s hs hrs
    have hrS : r ∈ S := (Finset.mem_inter.mp hr).1
    have hre : r ∈ nbrs G p e := (Finset.mem_inter.mp hr).2
    have hsS : s ∈ S := (Finset.mem_inter.mp hs).1
    have hse : s ∈ nbrs G p e := (Finset.mem_inter.mp hs).2
    have hrx : r ≠ x := (mem_nbrs.mp hrS).1
    have hrcol : G.col x r = d := (mem_nbrs.mp hrS).2
    have hsx : s ≠ x := (mem_nbrs.mp hsS).1
    have hscol : G.col x s = d := (mem_nbrs.mp hsS).2
    have hrp : r ≠ p := (mem_nbrs.mp hre).1
    have hrefcol : G.col p r = e := (mem_nbrs.mp hre).2
    have hsp : s ≠ p := (mem_nbrs.mp hse).1
    have hsefcol : G.col p s = e := (mem_nbrs.mp hse).2
    constructor
    · intro h
      exact hG x r s (Ne.symm hrx) hrs (Ne.symm hsx)
        ⟨by rw [hrcol, hscol], by rw [hscol, h]⟩
    · intro h
      exact hG p r s (Ne.symm hrp) hrs (Ne.symm hsp)
        ⟨by rw [hrefcol, hsefcol], by rw [hsefcol, h]⟩
  have hScard : S.card ≤ 1 + Q.card + 5 + 5 := by
    have h1 : S.card ≤ ({p} ∪ Q ∪ (S ∩ nbrs G p a) ∪ (S ∩ nbrs G p b)).card :=
      Finset.card_le_card hcover
    have h2 : ({p} ∪ Q ∪ (S ∩ nbrs G p a) ∪ (S ∩ nbrs G p b)).card
        ≤ 1 + Q.card + (S ∩ nbrs G p a).card + (S ∩ nbrs G p b).card := by
      have h3 := Finset.card_union_le ({p} ∪ Q ∪ (S ∩ nbrs G p a)) (S ∩ nbrs G p b)
      have h4 := Finset.card_union_le ({p} ∪ Q) (S ∩ nbrs G p a)
      have h5 := Finset.card_union_le ({p} : Finset V) Q
      simp only [Finset.card_singleton] at h3 h4 h5
      omega
    have h6 : (S ∩ nbrs G p a).card ≤ 5 := hpart a (by rw [hUcab]; simp)
    have h7 : (S ∩ nbrs G p b).card ≤ 5 := hpart b (by rw [hUcab]; simp)
    omega
  have hQS : Q.card = (nbrs G x (G.col x p) ∩ nbrs G p c).card := by
    rw [hQ, hS, hd]
  rw [← deg_eq_card_nbrs, ← hS] at *
  omega

/-- **Lemma D, indexed by active colours.**  For each `d ∈ D`, `p d` is a
partner of `x` with `χ(x,p d)=d`; all active colours differ from `c`.  The
conclusion is the non-truncated form of `|Z_x ∪ ⋃ Z_p| ≥ n-49+5|D|`.
Only the attachment partition and `deg ≤ 16` are used. -/
theorem lemmaD (G : EdgeCol V 4) (hG : TriangleFree G)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    Fintype.card V + 5 * D.card ≤ 49 +
      (nbrs G x c ∪ D.biUnion (fun d => nbrs G (p d) c)).card := by
  classical
  set Zx : Finset V := nbrs G x c with hZx
  set P : Finset V := D.biUnion (fun d => nbrs G (p d) c) with hP
  set Q : Fin 4 → Finset V := fun d => nbrs G x d ∩ nbrs G (p d) c with hQ
  set Uc : Finset (Fin 4) := Finset.univ.erase c with hUc
  have hDsub : D ⊆ Uc := by
    intro d hd
    simp [hUc, (hD d hd).1]
  have hDcard : D.card ≤ 3 := by
    have h := Finset.card_le_card hDsub
    have hUcard : Uc.card = 3 := by simp [hUc]
    omega
  have hUcard : Uc.card = 3 := by simp [hUc]
  have hEcard : (Uc \ D).card + D.card = 3 := by
    have h := Finset.card_sdiff_add_card_inter Uc D
    have hinter : Uc ∩ D = D := Finset.inter_eq_right.mpr hDsub
    rw [hinter, hUcard] at h
    exact h
  have hQsub : ∀ d ∈ D, Q d ⊆ P \ Zx := by
    intro d hd r hr
    have hr' := Finset.mem_inter.mp hr
    have hrN := (mem_nbrs.mp hr'.1)
    have hrp : r ∈ nbrs G (p d) c := hr'.2
    rw [Finset.mem_sdiff]
    constructor
    · rw [hP, Finset.mem_biUnion]
      exact ⟨d, hd, hrp⟩
    · intro hrZ
      have hrc := (mem_nbrs.mp hrZ).2
      exact (hD d hd).1 (by rw [← hrN.2, hrc])
  have hQdisj : (↑D : Set (Fin 4)).PairwiseDisjoint Q := by
    intro d hd e he hde
    change Disjoint (Q d) (Q e)
    rw [Finset.disjoint_left]


    intro r hrd hre
    have hrd' := (mem_nbrs.mp (Finset.mem_inter.mp hrd).1).2
    have hre' := (mem_nbrs.mp (Finset.mem_inter.mp hre).1).2
    exact hde (by rw [← hrd', ← hre'])
  have hQsum : ∑ d ∈ D, (Q d).card ≤ (P \ Zx).card := by
    rw [← Finset.card_biUnion hQdisj]
    apply Finset.card_le_card
    intro r hr
    rw [Finset.mem_biUnion] at hr
    obtain ⟨d, hd, hrd⟩ := hr
    exact hQsub d hd hrd
  have hactive : ∑ d ∈ D, deg G x d ≤ 11 * D.card + ∑ d ∈ D, (Q d).card := by
    calc
      ∑ d ∈ D, deg G x d ≤ ∑ d ∈ D, (11 + (Q d).card) := by
        apply Finset.sum_le_sum
        intro d hd
        have hh := hD d hd
        have hend := degree_le_eleven_add_cpart G hG hh.2.1 c
          (by rw [hh.2.2]; exact hh.1)
        rw [hh.2.2] at hend
        exact hend
      _ = 11 * D.card + ∑ d ∈ D, (Q d).card := by
        simp [Finset.sum_add_distrib, Nat.mul_comm]
  have hpassive : ∑ d ∈ Uc \ D, deg G x d ≤ 16 * (Uc \ D).card := by
    calc
      ∑ d ∈ Uc \ D, deg G x d ≤ ∑ _d ∈ Uc \ D, (16 : ℕ) := by
        exact Finset.sum_le_sum (fun d _hd => deg_le_sixteen G hG x d)
      _ = 16 * (Uc \ D).card := by simp [mul_comm]
  have hsplit : ∑ d ∈ Uc \ D, deg G x d + ∑ d ∈ D, deg G x d =
      ∑ d ∈ Uc, deg G x d := Finset.sum_sdiff hDsub
  have hnonc : ∑ d ∈ Uc, deg G x d + deg G x c = ∑ d, deg G x d := by
    rw [hUc]
    exact Finset.sum_erase_add _ _ (Finset.mem_univ c)
  have hsum := sum_deg G x
  have hZdeg : deg G x c = Zx.card := by rw [hZx, deg_eq_card_nbrs]
  have hW : (Zx ∪ P).card = Zx.card + (P \ Zx).card := by
    have h1 := Finset.card_union_add_card_inter Zx P
    have h2 := Finset.card_sdiff_add_card_inter P Zx
    have hcomm : P ∩ Zx = Zx ∩ P := Finset.inter_comm _ _
    rw [hcomm] at h2
    omega
  change Fintype.card V + 5 * D.card ≤ 49 + (Zx ∪ P).card
  omega

/-- The exact integer-valued `n-49+5k` form, valid without a lower bound on `n`. -/
theorem lemmaD_int (G : EdgeCol V 4) (hG : TriangleFree G)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    (Fintype.card V : ℤ) - 49 + 5 * (D.card : ℤ) ≤
      ((nbrs G x c ∪ D.biUnion (fun d => nbrs G (p d) c)).card : ℤ) := by
  have h := lemmaD G hG x c D p hD
  omega

/-- The natural-subtraction form of Lemma D, under the necessary `49 ≤ n` hypothesis. -/
theorem lemmaD_sub (G : EdgeCol V 4) (hG : TriangleFree G)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hn : 49 ≤ Fintype.card V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    Fintype.card V - 49 + 5 * D.card ≤
      (nbrs G x c ∪ D.biUnion (fun d => nbrs G (p d) c)).card := by
  have h := lemmaD G hG x c D p hD
  omega

/-- At `K₅₈`, Lemma D gives `9+5k`, hence `14,19,24` for `k=1,2,3`. -/
theorem lemmaD_58 (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    9 + 5 * D.card ≤
      (nbrs G x c ∪ D.biUnion (fun d => nbrs G (p d) c)).card := by
  have h := lemmaD_sub G hG x c D p (by omega) hD
  rw [hV] at h
  omega

/-- Two distinctly coloured partners: `D₂` in the same non-truncated form. -/
theorem lemmaD_two (G : EdgeCol V 4) (hG : TriangleFree G)
    (x p q : V) (c d e : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e) :
    Fintype.card V + 10 ≤ 49 +
      (nbrs G x c ∪ (nbrs G p c ∪ nbrs G q c)).card := by
  classical
  let partner : Fin 4 → V := fun a => if a = d then p else q
  let D : Finset (Fin 4) := {d, e}
  have hpartner : ∀ a ∈ D, a ≠ c ∧ x ≠ partner a ∧ G.col x (partner a) = a := by
    intro a ha
    simp only [D, Finset.mem_insert, Finset.mem_singleton] at ha
    rcases ha with rfl | rfl
    · simp [partner, hdc, hxp, hxpc]
    · simp [partner, Ne.symm hde, hec, hxq, hxqc]
  have h := lemmaD G hG x c D partner hpartner
  have hDcard : D.card = 2 := by simp [D, hde]
  have hP : D.biUnion (fun a => nbrs G (partner a) c) =
      nbrs G p c ∪ nbrs G q c := by
    ext r
    simp [D, partner, Ne.symm hde]
  rw [hDcard, hP] at h
  simpa [Nat.mul_comm] using h

/-- The original truncated-subtraction form of the two-partner bound. -/
theorem lemmaD_two_sub (G : EdgeCol V 4) (hG : TriangleFree G)
    (x p q : V) (c d e : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e) :
    Fintype.card V - 39 ≤
      (nbrs G x c ∪ (nbrs G p c ∪ nbrs G q c)).card := by
  have h := lemmaD_two G hG x p q c d e hxp hxq hxpc hxqc hdc hec hde
  omega

/-- The numerical two-partner bound at `K₅₈`. -/
theorem lemmaD_two_58 (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p q : V) (c d e : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e) :
    19 ≤ (nbrs G x c ∪ (nbrs G p c ∪ nbrs G q c)).card := by
  have h := lemmaD_two_sub G hG x p q c d e hxp hxq hxpc hxqc hdc hec hde
  rw [hV] at h
  simpa using h

/-- The numerical three-active-colour bound at `K₅₈`. -/
theorem lemmaD_three_58 (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 3) :
    24 ≤ (nbrs G x c ∪ D.biUnion (fun d => nbrs G (p d) c)).card := by
  have h := lemmaD_58 G hG hV x c D p hD
  omega

/-- Any three pairwise non-`c`-joined vertices have a centre seeing the other
 two in different non-`c` colours.  If the colours at `x` agree, triangle
 freeness makes the colours at `y` differ. -/
theorem triple_union_bound (G : EdgeCol V 4) (hG : TriangleFree G)
    (x y z : V) (c : Fin 4)
    (hxy : x ≠ y) (hyz : y ≠ z) (hxz : x ≠ z)
    (hxyc : G.col x y ≠ c) (hyzc : G.col y z ≠ c) (hxzc : G.col x z ≠ c) :
    Fintype.card V - 39 ≤
      ((nbrs G x c ∪ nbrs G y c) ∪ nbrs G z c).card := by
  by_cases hcol : G.col x y = G.col x z
  · have hyx : y ≠ x := Ne.symm hxy
    have hyxc : G.col y x ≠ c := by rwa [G.symm y x]
    have hyze : G.col y z ≠ G.col y x := by
      intro h
      have h1 : G.col x y = G.col x z := hcol
      have h2 : G.col x z = G.col y z := by
        rw [G.symm y x] at h
        exact hcol.symm.trans h.symm
      exact hG x y z hxy hyz hxz ⟨h1, h2⟩
    have h := lemmaD_two_sub G hG y x z c (G.col y x) (G.col y z)
      hyx hyz rfl rfl hyxc hyzc (Ne.symm hyze)
    have hset : nbrs G y c ∪ (nbrs G x c ∪ nbrs G z c) =
        (nbrs G x c ∪ nbrs G y c) ∪ nbrs G z c := by
      ext r; simp only [Finset.mem_union]; tauto
    rwa [hset] at h
  · have h := lemmaD_two_sub G hG x y z c (G.col x y) (G.col x z)
      hxy hxz rfl rfl hxyc hxzc hcol
    have hset : nbrs G x c ∪ (nbrs G y c ∪ nbrs G z c) =
        (nbrs G x c ∪ nbrs G y c) ∪ nbrs G z c := by rw [Finset.union_assoc]
    rwa [hset] at h

/-- The numerical triple bound at `K₅₈`. -/
theorem triple_union_bound_58 (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x y z : V) (c : Fin 4)
    (hxy : x ≠ y) (hyz : y ≠ z) (hxz : x ≠ z)
    (hxyc : G.col x y ≠ c) (hyzc : G.col y z ≠ c) (hxzc : G.col x z ≠ c) :
    19 ≤ ((nbrs G x c ∪ nbrs G y c) ∪ nbrs G z c).card := by
  have h := triple_union_bound G hG x y z c hxy hyz hxz hxyc hyzc hxzc
  rw [hV] at h
  simpa using h

/-- Elementary union bound in the orientation used for near-copy senders. -/
lemma card_union_two_partners_le {W : Type*} [DecidableEq W] (X Y Z : Finset W) :
    (X ∪ (Y ∪ Z)).card ≤ X.card + ((Y \ X) ∪ (Z \ X)).card := by
  classical
  have hcover : X ∪ (Y ∪ Z) ⊆ X ∪ ((Y \ X) ∪ (Z \ X)) := by
    intro r hr
    simp only [Finset.mem_union] at hr ⊢
    rcases hr with h | (h | h)
    · exact Or.inl h
    · by_cases hx : r ∈ X
      · exact Or.inl hx
      · exact Or.inr (Or.inl (Finset.mem_sdiff.mpr ⟨h, hx⟩))
    · by_cases hx : r ∈ X
      · exact Or.inl hx
      · exact Or.inr (Or.inr (Finset.mem_sdiff.mpr ⟨h, hx⟩))
  have hcard := Finset.card_le_card hcover
  have hu := Finset.card_union_le X ((Y \ X) ∪ (Z \ X))
  omega

omit [Fintype V] in
lemma card_union_partner_family_le {ι : Type*} [DecidableEq ι]
    (X : Finset V) (D : Finset ι) (Y : ι → Finset V) :
    (X ∪ D.biUnion Y).card ≤ X.card + (D.biUnion (fun d => Y d \ X)).card := by
  classical
  have hcover : X ∪ D.biUnion Y ⊆ X ∪ D.biUnion (fun d => Y d \ X) := by
    intro r hr
    rw [Finset.mem_union] at hr ⊢
    rcases hr with h | h
    · exact Or.inl h
    · rw [Finset.mem_biUnion] at h
      obtain ⟨d, hd, hrY⟩ := h
      by_cases hx : r ∈ X
      · exact Or.inl hx
      · exact Or.inr (Finset.mem_biUnion.mpr ⟨d, hd, Finset.mem_sdiff.mpr ⟨hrY, hx⟩⟩)
  have hcard := Finset.card_le_card hcover
  have hu := Finset.card_union_le X (D.biUnion (fun d => Y d \ X))
  omega

/-- **No-two-near-copy, without a colour-distinctness premise.**  Three
pairwise non-`c`-joined vertices cannot have the two outer neighbourhoods
add at most two points in total to the centre's neighbourhood at `K₅₈`.
The proof uses the triple corollary, hence works whether the two edge colours
at the chosen centre agree or differ. -/
theorem no_two_near_copy (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x y z : V) (c : Fin 4)
    (hxy : x ≠ y) (hyz : y ≠ z) (hxz : x ≠ z)
    (hxyc : G.col x y ≠ c) (hyzc : G.col y z ≠ c) (hxzc : G.col x z ≠ c)
    (houtside : ((nbrs G y c \ nbrs G x c) ∪
      (nbrs G z c \ nbrs G x c)).card ≤ 2) : False := by
  have hlow := triple_union_bound G hG x y z c hxy hyz hxz hxyc hyzc hxzc
  rw [Finset.union_assoc] at hlow
  have hupper := card_union_two_partners_le (nbrs G x c) (nbrs G y c) (nbrs G z c)
  have hZx : (nbrs G x c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG x c
  rw [hV] at hlow
  omega

/-- At `K₅₈`, three active colours are incompatible with all three partners
having overlap at least 14 with the centre.  The outside union has at most
six points, so its union with the centre has at most 22 points, against D₃. -/
theorem no_three_overlap_fourteen (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 3)
    (hoverlap : ∀ d ∈ D, 14 ≤ (nbrs G (p d) c ∩ nbrs G x c).card) : False := by
  classical
  have hlow := lemmaD_three_58 G hG hV x c D p hD hDcard
  have hupper := card_union_partner_family_le (nbrs G x c) D
    (fun d => nbrs G (p d) c)
  have hZx : (nbrs G x c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG x c
  have hdiff : ∀ d ∈ D, (nbrs G (p d) c \ nbrs G x c).card ≤ 2 := by
    intro d hd
    have hZp : (nbrs G (p d) c).card ≤ 16 := by
      rw [← deg_eq_card_nbrs]
      exact deg_le_sixteen G hG (p d) c
    have h := Finset.card_sdiff_add_card_inter (nbrs G (p d) c) (nbrs G x c)
    have hi := hoverlap d hd
    omega
  have hout : (D.biUnion (fun d => nbrs G (p d) c \ nbrs G x c)).card ≤ 6 := by
    calc
      (D.biUnion (fun d => nbrs G (p d) c \ nbrs G x c)).card
          ≤ ∑ d ∈ D, (nbrs G (p d) c \ nbrs G x c).card := Finset.card_biUnion_le
      _ ≤ ∑ _d ∈ D, (2 : ℕ) := Finset.sum_le_sum hdiff
      _ = 6 := by simp [hDcard]
  omega

/-- At `K₅₈`, two active partners cannot add only two points in total to the
centre's `c`-neighbourhood.  This is the sharp no-two-near-copy consequence. -/
theorem no_two_partners_outside_two (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p q : V) (c d e : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (houtside : ((nbrs G p c \ nbrs G x c) ∪
      (nbrs G q c \ nbrs G x c)).card ≤ 2) : False := by
  have hlow := lemmaD_two G hG x p q c d e hxp hxq hxpc hxqc hdc hec hde
  have hZx : (nbrs G x c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG x c
  set A := (nbrs G p c \ nbrs G x c) ∪ (nbrs G q c \ nbrs G x c) with hA
  have hcover : nbrs G x c ∪ (nbrs G p c ∪ nbrs G q c) ⊆ nbrs G x c ∪ A := by
    intro r hr
    simp only [Finset.mem_union] at hr ⊢
    rcases hr with h | (h | h)
    · exact Or.inl h
    · by_cases hx : r ∈ nbrs G x c
      · exact Or.inl hx
      · exact Or.inr (by rw [hA]; exact Finset.mem_union_left _ (Finset.mem_sdiff.mpr ⟨h, hx⟩))
    · by_cases hx : r ∈ nbrs G x c
      · exact Or.inl hx
      · exact Or.inr (by rw [hA]; exact Finset.mem_union_right _ (Finset.mem_sdiff.mpr ⟨h, hx⟩))
  have hcard := Finset.card_le_card hcover
  have hu := Finset.card_union_le (nbrs G x c) A
  rw [hV] at hlow
  omega

/-- The usual overlap-15 near-copy hypotheses imply the preceding `≤2`
outside-union condition, hence are contradictory at `K₅₈`. -/
theorem no_two_overlap_fifteen (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p q : V) (c d e : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (hp : 15 ≤ (nbrs G p c ∩ nbrs G x c).card)
    (hq : 15 ≤ (nbrs G q c ∩ nbrs G x c).card) : False := by
  have hZp : (nbrs G p c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG p c
  have hZq : (nbrs G q c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG q c
  have hp' := Finset.card_sdiff_add_card_inter (nbrs G p c) (nbrs G x c)
  have hq' := Finset.card_sdiff_add_card_inter (nbrs G q c) (nbrs G x c)
  have hout : ((nbrs G p c \ nbrs G x c) ∪
      (nbrs G q c \ nbrs G x c)).card ≤ 2 := by
    have h := Finset.card_union_le (nbrs G p c \ nbrs G x c)
      (nbrs G q c \ nbrs G x c)
    omega
  exact no_two_partners_outside_two G hG hV x p q c d e hxp hxq hxpc hxqc
    hdc hec hde hout

/-- Overlap-15 near-copy hypotheses are also contradictory from the triple
corollary alone; no assumption about equality of the two colours at `x` is used. -/
theorem no_two_overlap_fifteen_pairwise (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x y z : V) (c : Fin 4)
    (hxy : x ≠ y) (hyz : y ≠ z) (hxz : x ≠ z)
    (hxyc : G.col x y ≠ c) (hyzc : G.col y z ≠ c) (hxzc : G.col x z ≠ c)
    (hy : 15 ≤ (nbrs G y c ∩ nbrs G x c).card)
    (hz : 15 ≤ (nbrs G z c ∩ nbrs G x c).card) : False := by
  have hZy : (nbrs G y c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG y c
  have hZz : (nbrs G z c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG z c
  have hy' := Finset.card_sdiff_add_card_inter (nbrs G y c) (nbrs G x c)
  have hz' := Finset.card_sdiff_add_card_inter (nbrs G z c) (nbrs G x c)
  have hout : ((nbrs G y c \ nbrs G x c) ∪
      (nbrs G z c \ nbrs G x c)).card ≤ 2 := by
    have h := Finset.card_union_le (nbrs G y c \ nbrs G x c)
      (nbrs G z c \ nbrs G x c)
    omega
  exact no_two_near_copy G hG hV x y z c hxy hyz hxz hxyc hyzc hxzc hout

end K58
