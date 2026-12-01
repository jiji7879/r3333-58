/-
Selected-degree refinements of Lemma D.

The coarse proof of Lemma D replaces the unselected colour degrees by 16.
These declarations retain those degrees.  In particular, the outside-union
bound is valid at every order and does not follow by adding coarse differences.
No parent, cover, ticket, or Theorem C hypothesis is used.
-/
import K58.LemmaD

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- **Selected-degree outside-union form of Lemma D.**  For a rainbow family
of non-`c` partners at `x`, their selected degrees at `x` are paid for by the
union of their new `c`-neighbours, with exactly eleven units of slack each.
No bound on `Fintype.card V` is needed. -/
theorem lemmaD_refined_outside (G : EdgeCol V 4) (hG : TriangleFree G)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    (∑ d ∈ D, deg G x d) ≤ 11 * D.card +
      ((D.biUnion (fun d => nbrs G (p d) c)) \ nbrs G x c).card := by
  classical
  set Zx : Finset V := nbrs G x c with hZx
  set O : Finset V := (D.biUnion (fun d => nbrs G (p d) c)) \ Zx with hO
  set Q : Fin 4 → Finset V := fun d => nbrs G x d ∩ nbrs G (p d) c with hQ
  have hQsub : ∀ d ∈ D, Q d ⊆ O := by
    intro d hd r hr
    have hr' := Finset.mem_inter.mp hr
    have hrN := mem_nbrs.mp hr'.1
    have hrp : r ∈ nbrs G (p d) c := hr'.2
    rw [hO, Finset.mem_sdiff]
    constructor
    · rw [Finset.mem_biUnion]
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
  have hQsum : ∑ d ∈ D, (Q d).card ≤ O.card := by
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
  change (∑ d ∈ D, deg G x d) ≤ 11 * D.card + O.card
  omega

/-- Full-union equivalent of `lemmaD_refined_outside`. -/
theorem lemmaD_refined (G : EdgeCol V 4) (hG : TriangleFree G)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    (∑ d ∈ D, deg G x d) + (nbrs G x c).card ≤ 11 * D.card +
      (nbrs G x c ∪ D.biUnion (fun d => nbrs G (p d) c)).card := by
  classical
  set Zx : Finset V := nbrs G x c with hZx
  set P : Finset V := D.biUnion (fun d => nbrs G (p d) c) with hP
  have hout := lemmaD_refined_outside G hG x c D p hD
  change (∑ d ∈ D, deg G x d) ≤ 11 * D.card + (P \ Zx).card at hout
  have hW : (Zx ∪ P).card = Zx.card + (P \ Zx).card := by
    have h1 := Finset.card_union_add_card_inter Zx P
    have h2 := Finset.card_sdiff_add_card_inter P Zx
    have hcomm : P ∩ Zx = Zx ∩ P := Finset.inter_comm _ _
    rw [hcomm] at h2
    omega
  change (∑ d ∈ D, deg G x d) + Zx.card ≤ 11 * D.card + (Zx ∪ P).card
  omega

/-- Aggregate-overlap consequence retaining the selected degrees.  This is
strictly sharper than replacing all unselected degrees by 16 before deriving
an overlap budget. -/
theorem lemmaD_refined_overlap (G : EdgeCol V 4) (hG : TriangleFree G)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    (∑ d ∈ D, deg G x d) +
        ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card ≤
      11 * D.card + ∑ d ∈ D, (nbrs G (p d) c).card := by
  classical
  have hout := lemmaD_refined_outside G hG x c D p hD
  have hdiff : (D.biUnion (fun d => nbrs G (p d) c)) \ nbrs G x c =
      D.biUnion (fun d => nbrs G (p d) c \ nbrs G x c) := by
    ext r
    simp only [Finset.mem_sdiff, Finset.mem_biUnion]
    constructor
    · rintro ⟨⟨d, hd, hrP⟩, hrX⟩
      exact ⟨d, hd, hrP, hrX⟩
    · rintro ⟨d, hd, hrP, hrX⟩
      exact ⟨⟨d, hd, hrP⟩, hrX⟩
  rw [hdiff] at hout
  have hOsum : (D.biUnion (fun d => nbrs G (p d) c \ nbrs G x c)).card ≤
      ∑ d ∈ D, (nbrs G (p d) c \ nbrs G x c).card := Finset.card_biUnion_le
  have hsplit :
      (∑ d ∈ D, (nbrs G (p d) c \ nbrs G x c).card) +
          ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card =
        ∑ d ∈ D, (nbrs G (p d) c).card := by
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro d _hd
    exact Finset.card_sdiff_add_card_inter _ _
  omega

private theorem sum_fin_four_of_distinct (c d e f : Fin 4)
    (hcd : c ≠ d) (hce : c ≠ e) (hcf : c ≠ f)
    (hde : d ≠ e) (hdf : d ≠ f) (hef : e ≠ f) (F : Fin 4 → ℕ) :
    ∑ a : Fin 4, F a = F c + F d + F e + F f := by
  classical
  have huniv : ({c,d,e,f} : Finset (Fin 4)) = Finset.univ := by
    apply Finset.eq_univ_of_card
    simp [Finset.card_insert_of_notMem, hcd, hce, hcf, hde, hdf, hef]
  rw [← huniv]
  simp [hcd, hce, hcf, hde, hdf, hef, add_left_comm, add_comm]

/-- Two-partner selected-degree outside bound.  The two colours at `x` are
distinct, but no non-`c` hypothesis on the edge between the partners is used. -/
theorem lemmaD_refined_two_outside (G : EdgeCol V 4) (hG : TriangleFree G)
    (x p q : V) (c d e : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e) :
    deg G x d + deg G x e ≤ 22 +
      ((nbrs G p c \ nbrs G x c) ∪ (nbrs G q c \ nbrs G x c)).card := by
  classical
  let partner : Fin 4 → V := fun a => if a = d then p else q
  let D : Finset (Fin 4) := {d, e}
  have hpartner : ∀ a ∈ D, a ≠ c ∧ x ≠ partner a ∧ G.col x (partner a) = a := by
    intro a ha
    simp only [D, Finset.mem_insert, Finset.mem_singleton] at ha
    rcases ha with rfl | rfl
    · simp [partner, hdc, hxp, hxpc]
    · simp [partner, Ne.symm hde, hec, hxq, hxqc]
  have h := lemmaD_refined_outside G hG x c D partner hpartner
  have hDcard : D.card = 2 := by simp [D, hde]
  have hP0 : D.biUnion (fun a => nbrs G (partner a) c) =
      nbrs G p c ∪ nbrs G q c := by
    ext r
    simp [D, partner, Ne.symm hde]
  have hP : (D.biUnion (fun a => nbrs G (partner a) c)) \ nbrs G x c =
      (nbrs G p c \ nbrs G x c) ∪ (nbrs G q c \ nbrs G x c) := by
    rw [hP0]
    ext r
    simp only [Finset.mem_sdiff, Finset.mem_union]
    tauto
  rw [hDcard, hP] at h
  simpa [D, hde, Nat.mul_comm] using h

/-- Exact passive-degree slack at `K₅₈`.  Here `c,d,e,f` are the four colours,
and the partners are in colours `d,e`.  Compared with the earlier `D₂` bound,
the gain is precisely `16 - deg_x f`. -/
theorem lemmaD_refined_pair_slack_58 (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p q : V) (c d e f : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e) :
    35 ≤ (nbrs G x c).card + deg G x f +
      ((nbrs G p c \ nbrs G x c) ∪ (nbrs G q c \ nbrs G x c)).card := by
  have hout := lemmaD_refined_two_outside G hG x p q c d e
    hxp hxq hxpc hxqc hdc hec hde
  have hsum := sum_deg G x
  rw [sum_fin_four_of_distinct c d e f (Ne.symm hdc) (Ne.symm hec) (Ne.symm hfc)
    hde (Ne.symm hfd) (Ne.symm hfe) (fun a => deg G x a), hV] at hsum
  have hZ : deg G x c = (nbrs G x c).card := deg_eq_card_nbrs G x c
  omega

/-- A noncritical unselected colour improves the old full `D₂` bound from 19
to 21, after writing the full union as `Z_x` plus its two outside additions. -/
theorem lemmaD_refined_pair_low_passive_58
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p q : V) (c d e f : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e)
    (hf14 : deg G x f ≤ 14) :
    21 ≤ (nbrs G x c).card +
      ((nbrs G p c \ nbrs G x c) ∪ (nbrs G q c \ nbrs G x c)).card := by
  have h := lemmaD_refined_pair_slack_58 G hG hV x p q c d e f
    hxp hxq hxpc hxqc hdc hec hde hfc hfd hfe
  omega

/-- If both the base colour and the unselected colour are noncritical, two
partners in the other two colours contribute at least seven distinct points
outside the base `c`-neighbourhood. -/
theorem lemmaD_refined_pair_two_low_58
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p q : V) (c d e f : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e)
    (hc14 : deg G x c ≤ 14) (hf14 : deg G x f ≤ 14) :
    7 ≤ ((nbrs G p c \ nbrs G x c) ∪
      (nbrs G q c \ nbrs G x c)).card := by
  have h := lemmaD_refined_pair_low_passive_58 G hG hV x p q c d e f
    hxp hxq hxpc hxqc hdc hec hde hfc hfd hfe hf14
  have hZ : deg G x c = (nbrs G x c).card := deg_eq_card_nbrs G x c
  omega

/-- Direct exclusion form: with two noncritical colours, two outside additions
covering at most six points are impossible.  The coarse `D₂` argument alone
only excludes at most four points when the base has size 14. -/
theorem no_pair_two_low_outside_six_58
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p q : V) (c d e f : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e)
    (hc14 : deg G x c ≤ 14) (hf14 : deg G x f ≤ 14)
    (houtside : ((nbrs G p c \ nbrs G x c) ∪
      (nbrs G q c \ nbrs G x c)).card ≤ 6) : False := by
  have h := lemmaD_refined_pair_two_low_58 G hG hV x p q c d e f
    hxp hxq hxpc hxqc hdc hec hde hfc hfd hfe hc14 hf14
  omega

/-- New low-passive overlap exclusion.  If the fourth, unselected colour is
noncritical, two rainbow partners cannot both have overlap at least 14 with
the base.  Unlike the older unrestricted theorem, the base may have size 16;
unlike the low-base theorem, no bound on the base is needed. -/
theorem no_pair_low_passive_overlap_fourteen_58
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x p q : V) (c d e f : Fin 4)
    (hxp : x ≠ p) (hxq : x ≠ q)
    (hxpc : G.col x p = d) (hxqc : G.col x q = e)
    (hdc : d ≠ c) (hec : e ≠ c) (hde : d ≠ e)
    (hfc : f ≠ c) (hfd : f ≠ d) (hfe : f ≠ e)
    (hf14 : deg G x f ≤ 14)
    (hp : 14 ≤ (nbrs G p c ∩ nbrs G x c).card)
    (hq : 14 ≤ (nbrs G q c ∩ nbrs G x c).card) : False := by
  have hlow := lemmaD_refined_pair_low_passive_58 G hG hV x p q c d e f
    hxp hxq hxpc hxqc hdc hec hde hfc hfd hfe hf14
  have hZp : (nbrs G p c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG p c
  have hZq : (nbrs G q c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG q c
  have hZx : (nbrs G x c).card ≤ 16 := by
    rw [← deg_eq_card_nbrs]
    exact deg_le_sixteen G hG x c
  have hp' := Finset.card_sdiff_add_card_inter (nbrs G p c) (nbrs G x c)
  have hq' := Finset.card_sdiff_add_card_inter (nbrs G q c) (nbrs G x c)
  have hout : ((nbrs G p c \ nbrs G x c) ∪
      (nbrs G q c \ nbrs G x c)).card ≤ 4 := by
    have h := Finset.card_union_le (nbrs G p c \ nbrs G x c)
      (nbrs G q c \ nbrs G x c)
    omega
  omega

end K58

#print axioms K58.lemmaD_refined_outside
#print axioms K58.lemmaD_refined
#print axioms K58.lemmaD_refined_overlap
#print axioms K58.lemmaD_refined_two_outside
#print axioms K58.lemmaD_refined_pair_slack_58
#print axioms K58.lemmaD_refined_pair_low_passive_58
#print axioms K58.lemmaD_refined_pair_two_low_58
#print axioms K58.no_pair_two_low_outside_six_58
#print axioms K58.no_pair_low_passive_overlap_fourteen_58
