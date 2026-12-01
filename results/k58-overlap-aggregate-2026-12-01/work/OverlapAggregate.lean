/-
Aggregate overlap consequences of Lemma D.

This file is independent of Theorem C and does not assert a parent closure.
-/
import K58.LemmaD

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- Lemma D in aggregate-overlap form.  Unlike the coarse outside parts, the
sum on the left is exactly accounted for by the neighbourhood partitions. -/
theorem lemmaD_overlap_sum (G : EdgeCol V 4) (hG : TriangleFree G)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    Fintype.card V + 5 * D.card +
        ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card ≤
      49 + (nbrs G x c).card + ∑ d ∈ D, (nbrs G (p d) c).card := by
  classical
  have hlow := lemmaD G hG x c D p hD
  have hout : (D.biUnion (fun d => nbrs G (p d) c \ nbrs G x c)).card ≤
      ∑ d ∈ D, (nbrs G (p d) c \ nbrs G x c).card :=
    Finset.card_biUnion_le
  have hupper₀ := card_union_partner_family_le (nbrs G x c) D
    (fun d => nbrs G (p d) c)
  have hupper : (nbrs G x c ∪ D.biUnion (fun d => nbrs G (p d) c)).card ≤
      (nbrs G x c).card +
        ∑ d ∈ D, (nbrs G (p d) c \ nbrs G x c).card :=
    hupper₀.trans (Nat.add_le_add_left hout _)
  have hsplit :
      (∑ d ∈ D, (nbrs G (p d) c \ nbrs G x c).card) +
          ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card =
        ∑ d ∈ D, (nbrs G (p d) c).card := by
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro d _hd
    exact Finset.card_sdiff_add_card_inter _ _
  omega

/-- The exact-degree aggregate form at `K₅₈`, useful when the partners'
`c`-degrees are known more precisely than the cap 16. -/
theorem lemmaD_overlap_sum_58_exact (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    (∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card) + 9 + 5 * D.card ≤
      (nbrs G x c).card + ∑ d ∈ D, (nbrs G (p d) c).card := by
  have h := lemmaD_overlap_sum G hG x c D p hD
  rw [hV] at h
  omega

/-- At `K₅₈`, the sum of overlaps with the centre has a linear upper bound.
Equivalently, for `k = |D|`, it is at most `|Z_x| + 11*k - 9`; the displayed
nontruncating form avoids natural subtraction. -/
theorem lemmaD_overlap_sum_58 (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    (∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card) + 9 ≤
      (nbrs G x c).card + 11 * D.card := by
  classical
  have h := lemmaD_overlap_sum G hG x c D p hD
  have hcaps : (∑ d ∈ D, (nbrs G (p d) c).card) ≤ 16 * D.card := by
    calc
      (∑ d ∈ D, (nbrs G (p d) c).card) ≤ ∑ _d ∈ D, (16 : ℕ) := by
        apply Finset.sum_le_sum
        intro d _hd
        rw [← deg_eq_card_nbrs]
        exact deg_le_sixteen G hG (p d) c
      _ = 16 * D.card := by simp [Nat.mul_comm]
  rw [hV] at h
  omega

/-- New low-base pair exclusion at `K₅₈`: when `|Z_x| ≤ 14`, two active
partners in distinct colours cannot both have overlap at least 14 with `Z_x`.
The older unrestricted pair exclusion needs overlap 15. -/
theorem no_two_overlap_fourteen_of_base_le_fourteen
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 2)
    (hbase : (nbrs G x c).card ≤ 14)
    (hoverlap : ∀ d ∈ D,
      14 ≤ (nbrs G (p d) c ∩ nbrs G x c).card) : False := by
  classical
  have hagg := lemmaD_overlap_sum_58 G hG hV x c D p hD
  have hlow : 14 * D.card ≤
      ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card := by
    calc
      14 * D.card = ∑ _d ∈ D, (14 : ℕ) := by simp [Nat.mul_comm]
      _ ≤ ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card := by
        exact Finset.sum_le_sum hoverlap
  omega

/-- New low-base triple exclusion at `K₅₈`: when `|Z_x| ≤ 14`, active partners
in all three non-`c` colours cannot all have overlap at least 13 with `Z_x`.
The older unrestricted triple exclusion needs overlap 14. -/
theorem no_three_overlap_thirteen_of_base_le_fourteen
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 3)
    (hbase : (nbrs G x c).card ≤ 14)
    (hoverlap : ∀ d ∈ D,
      13 ≤ (nbrs G (p d) c ∩ nbrs G x c).card) : False := by
  classical
  have hagg := lemmaD_overlap_sum_58 G hG hV x c D p hD
  have hlow : 13 * D.card ≤
      ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card := by
    calc
      13 * D.card = ∑ _d ∈ D, (13 : ℕ) := by simp [Nat.mul_comm]
      _ ≤ ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card := by
        exact Finset.sum_le_sum hoverlap
  omega

/-- Forced degree 16 from two high-overlap partners at a low base.  If both
partner degrees were at most 15, the exact aggregate inequality would give
`45 ≤ 44`. -/
theorem exists_degree_sixteen_of_two_overlap_thirteen_of_base_le_fourteen
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 2)
    (hbase : (nbrs G x c).card ≤ 14)
    (hoverlap : ∀ d ∈ D,
      13 ≤ (nbrs G (p d) c ∩ nbrs G x c).card) :
    ∃ d ∈ D, (nbrs G (p d) c).card = 16 := by
  classical
  have hexact := lemmaD_overlap_sum_58_exact G hG hV x c D p hD
  have hlow : 13 * D.card ≤
      ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card := by
    calc
      13 * D.card = ∑ _d ∈ D, (13 : ℕ) := by simp [Nat.mul_comm]
      _ ≤ ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card := by
        exact Finset.sum_le_sum hoverlap
  by_contra hnone
  have hle15 : ∀ d ∈ D, (nbrs G (p d) c).card ≤ 15 := by
    intro d hd
    have hcap : (nbrs G (p d) c).card ≤ 16 := by
      rw [← deg_eq_card_nbrs]
      exact deg_le_sixteen G hG (p d) c
    have hne : (nbrs G (p d) c).card ≠ 16 := by
      intro heq
      exact hnone ⟨d, hd, heq⟩
    omega
  have hsum : (∑ d ∈ D, (nbrs G (p d) c).card) ≤ 15 * D.card := by
    calc
      (∑ d ∈ D, (nbrs G (p d) c).card) ≤ ∑ _d ∈ D, (15 : ℕ) := by
        exact Finset.sum_le_sum hle15
      _ = 15 * D.card := by simp [Nat.mul_comm]
  omega

/-- Forced degree 16 from three moderately high-overlap partners at a low
base.  If all three partner degrees were at most 15, the exact aggregate
inequality would give `60 ≤ 59`. -/
theorem exists_degree_sixteen_of_three_overlap_twelve_of_base_le_fourteen
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 3)
    (hbase : (nbrs G x c).card ≤ 14)
    (hoverlap : ∀ d ∈ D,
      12 ≤ (nbrs G (p d) c ∩ nbrs G x c).card) :
    ∃ d ∈ D, (nbrs G (p d) c).card = 16 := by
  classical
  have hexact := lemmaD_overlap_sum_58_exact G hG hV x c D p hD
  have hlow : 12 * D.card ≤
      ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card := by
    calc
      12 * D.card = ∑ _d ∈ D, (12 : ℕ) := by simp [Nat.mul_comm]
      _ ≤ ∑ d ∈ D, (nbrs G (p d) c ∩ nbrs G x c).card := by
        exact Finset.sum_le_sum hoverlap
  by_contra hnone
  have hle15 : ∀ d ∈ D, (nbrs G (p d) c).card ≤ 15 := by
    intro d hd
    have hcap : (nbrs G (p d) c).card ≤ 16 := by
      rw [← deg_eq_card_nbrs]
      exact deg_le_sixteen G hG (p d) c
    have hne : (nbrs G (p d) c).card ≠ 16 := by
      intro heq
      exact hnone ⟨d, hd, heq⟩
    omega
  have hsum : (∑ d ∈ D, (nbrs G (p d) c).card) ≤ 15 * D.card := by
    calc
      (∑ d ∈ D, (nbrs G (p d) c).card) ≤ ∑ _d ∈ D, (15 : ℕ) := by
        exact Finset.sum_le_sum hle15
      _ = 15 * D.card := by simp [Nat.mul_comm]
  omega

end K58

#print axioms K58.lemmaD_overlap_sum
#print axioms K58.lemmaD_overlap_sum_58_exact
#print axioms K58.lemmaD_overlap_sum_58
#print axioms K58.no_two_overlap_fourteen_of_base_le_fourteen
#print axioms K58.no_three_overlap_thirteen_of_base_le_fourteen
#print axioms K58.exists_degree_sixteen_of_two_overlap_thirteen_of_base_le_fourteen
#print axioms K58.exists_degree_sixteen_of_three_overlap_twelve_of_base_le_fourteen
