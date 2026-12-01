/-
Global degree-sum and intersection consequences of Lemma D.

This file is independent of Theorem C and makes no parent-closure assertion.
-/
import K58.LemmaD

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- Lemma D bounds the sum of the centre and partner `c`-degrees from below.
This form uses only `|A ∪ B| ≤ |A| + |B|`; no truncation or degree cap is
needed. -/
theorem lemmaD_degree_sum (G : EdgeCol V 4) (hG : TriangleFree G)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    Fintype.card V + 5 * D.card ≤ 49 + (nbrs G x c).card +
      ∑ d ∈ D, (nbrs G (p d) c).card := by
  classical
  have hlow := lemmaD G hG x c D p hD
  have hbi : (D.biUnion (fun d => nbrs G (p d) c)).card ≤
      ∑ d ∈ D, (nbrs G (p d) c).card := Finset.card_biUnion_le
  have hunion := Finset.card_union_le (nbrs G x c)
    (D.biUnion (fun d => nbrs G (p d) c))
  omega

/-- The numerical degree-sum form at `K₅₈`: if `k = |D|`, the sum of the
centre and active partner degrees is at least `9 + 5k`. -/
theorem lemmaD_degree_sum_58 (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d) :
    9 + 5 * D.card ≤ deg G x c + ∑ d ∈ D, deg G (p d) c := by
  have h := lemmaD_degree_sum G hG x c D p hD
  rw [hV] at h
  simp only [deg_eq_card_nbrs]
  omega

/-- One non-`c` edge at `K₅₈` already forces the sum of its endpoints'
`c`-degrees to be at least 14. -/
theorem nonc_degree_sum_fourteen (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) {x p : V} (hxp : x ≠ p)
    (c : Fin 4) (hc : G.col x p ≠ c) :
    14 ≤ deg G x c + deg G p c := by
  let d : Fin 4 := G.col x p
  have hD : ∀ e ∈ ({d} : Finset (Fin 4)),
      e ≠ c ∧ x ≠ (fun _ : Fin 4 => p) e ∧ G.col x ((fun _ : Fin 4 => p) e) = e := by
    intro e he
    rw [Finset.mem_singleton] at he
    subst e
    exact ⟨hc, hxp, rfl⟩
  have h := lemmaD_degree_sum_58 G hG hV x c {d} (fun _ => p) hD
  simpa [deg_eq_card_nbrs] using h

/-- The one-partner union bound at `K₅₈`, with all dummy-diagonal and non-`c`
hypotheses explicit. -/
theorem nonc_union_fourteen (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) {x p : V} (hxp : x ≠ p)
    (c : Fin 4) (hc : G.col x p ≠ c) :
    14 ≤ (nbrs G x c ∪ nbrs G p c).card := by
  let d : Fin 4 := G.col x p
  have hD : ∀ e ∈ ({d} : Finset (Fin 4)),
      e ≠ c ∧ x ≠ (fun _ : Fin 4 => p) e ∧ G.col x ((fun _ : Fin 4 => p) e) = e := by
    intro e he
    rw [Finset.mem_singleton] at he
    subst e
    exact ⟨hc, hxp, rfl⟩
  have h := lemmaD G hG x c {d} (fun _ => p) hD
  rw [hV] at h
  simp only [Finset.card_singleton, mul_one, Finset.singleton_biUnion] at h
  omega

/-- General nontruncating intersection/degree form for one non-`c` edge.
No cardinality hypothesis and no natural subtraction are used. -/
theorem nonc_intersection_add_card_le_degree_sum
    (G : EdgeCol V 4) (hG : TriangleFree G) {x p : V} (hxp : x ≠ p)
    (c : Fin 4) (hc : G.col x p ≠ c) :
    (nbrs G x c ∩ nbrs G p c).card + Fintype.card V ≤
      44 + deg G x c + deg G p c := by
  let d : Fin 4 := G.col x p
  have hD : ∀ e ∈ ({d} : Finset (Fin 4)),
      e ≠ c ∧ x ≠ (fun _ : Fin 4 => p) e ∧ G.col x ((fun _ : Fin 4 => p) e) = e := by
    intro e he
    rw [Finset.mem_singleton] at he
    subst e
    exact ⟨hc, hxp, rfl⟩
  have h := lemmaD G hG x c {d} (fun _ => p) hD
  simp only [Finset.card_singleton, mul_one, Finset.singleton_biUnion] at h
  have hcards := Finset.card_union_add_card_inter (nbrs G x c) (nbrs G p c)
  simp only [deg_eq_card_nbrs]
  omega

/-- Exact intersection strengthening of the non-`c` degree-sum inequality. -/
theorem nonc_intersection_add_fourteen_le_degree_sum
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) {x p : V} (hxp : x ≠ p)
    (c : Fin 4) (hc : G.col x p ≠ c) :
    (nbrs G x c ∩ nbrs G p c).card + 14 ≤ deg G x c + deg G p c := by
  have h := nonc_intersection_add_card_le_degree_sum G hG hxp c hc
  rw [hV] at h
  omega

/-- Equality 14 in the non-`c` degree-sum bound forces the two `c`-
neighbourhoods to be disjoint and their union to have exactly 14 points. -/
theorem nonc_disjoint_of_degree_sum_eq_fourteen
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) {x p : V} (hxp : x ≠ p)
    (c : Fin 4) (hc : G.col x p ≠ c)
    (hsum : deg G x c + deg G p c = 14) :
    nbrs G x c ∩ nbrs G p c = ∅ ∧ (nbrs G x c ∪ nbrs G p c).card = 14 := by
  have hi := nonc_intersection_add_fourteen_le_degree_sum G hG hV hxp c hc
  have hu := nonc_union_fourteen G hG hV hxp c hc
  have hcards := Finset.card_union_add_card_inter (nbrs G x c) (nbrs G p c)
  have hi0 : (nbrs G x c ∩ nbrs G p c).card = 0 := by omega
  have hiempty : nbrs G x c ∩ nbrs G p c = ∅ := Finset.card_eq_zero.mp hi0
  refine ⟨hiempty, ?_⟩
  simp only [deg_eq_card_nbrs] at hsum
  omega

/-- The non-`c` neighbours and the `c`-neighbours partition the 57 other
vertices at `K₅₈`. -/
theorem card_nonc_add_deg_58 (G : EdgeCol V 4) (hV : Fintype.card V = 58)
    (x : V) (c : Fin 4) :
    ((Finset.univ.erase x).filter (fun p => G.col x p ≠ c)).card + deg G x c = 57 := by
  classical
  let T : Finset V := Finset.univ.erase x
  let S : Finset V := T.filter (fun p => G.col x p ≠ c)
  change S.card + deg G x c = 57
  have hc : T.filter (fun p => G.col x p = c) = nbrs G x c := by
    ext p
    simp [T, nbrs, and_comm]
  have hcard := Finset.card_filter_add_card_filter_not (s := T) (fun p => G.col x p = c)
  change (T.filter (fun p => G.col x p = c)).card + S.card = T.card at hcard
  rw [hc, Finset.card_erase_of_mem (Finset.mem_univ x), Finset.card_univ, hV,
    ← deg_eq_card_nbrs] at hcard
  omega

/-- Summing the pair bound around the whole non-`c` neighbourhood.  Unlike a
bound using a maximum partner degree, this retains every partner's actual
`c`-degree. -/
theorem nonc_neighbour_degree_sum_58 (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x : V) (c : Fin 4) :
    14 * ((Finset.univ.erase x).filter (fun p => G.col x p ≠ c)).card ≤
      ((Finset.univ.erase x).filter (fun p => G.col x p ≠ c)).card * deg G x c +
        ∑ p ∈ (Finset.univ.erase x).filter (fun p => G.col x p ≠ c), deg G p c := by
  classical
  let S : Finset V := (Finset.univ.erase x).filter (fun p => G.col x p ≠ c)
  change 14 * S.card ≤ S.card * deg G x c + ∑ p ∈ S, deg G p c
  have hterm : ∀ p ∈ S, 14 ≤ deg G x c + deg G p c := by
    intro p hp
    have hp' := Finset.mem_filter.mp hp
    have hxp : x ≠ p := (Finset.mem_erase.mp hp'.1).1.symm
    exact nonc_degree_sum_fourteen G hG hV hxp c hp'.2
  have hsum := Finset.sum_le_sum hterm
  simpa [Finset.sum_add_distrib, Nat.mul_comm] using hsum

/-- The stronger global form retains every overlap with a non-`c` neighbour.
It double-counts precisely the pairs `(p,z)` with `z` in both colour-`c`
neighbourhoods, while `xp` is not colour `c`. -/
theorem nonc_neighbour_intersection_degree_sum_58
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x : V) (c : Fin 4) :
    (∑ p ∈ (Finset.univ.erase x).filter (fun p => G.col x p ≠ c),
        (nbrs G x c ∩ nbrs G p c).card) +
      14 * ((Finset.univ.erase x).filter (fun p => G.col x p ≠ c)).card ≤
      ((Finset.univ.erase x).filter (fun p => G.col x p ≠ c)).card * deg G x c +
        ∑ p ∈ (Finset.univ.erase x).filter (fun p => G.col x p ≠ c), deg G p c := by
  classical
  let S : Finset V := (Finset.univ.erase x).filter (fun p => G.col x p ≠ c)
  change (∑ p ∈ S, (nbrs G x c ∩ nbrs G p c).card) + 14 * S.card ≤
    S.card * deg G x c + ∑ p ∈ S, deg G p c
  have hterm : ∀ p ∈ S, (nbrs G x c ∩ nbrs G p c).card + 14 ≤
      deg G x c + deg G p c := by
    intro p hp
    have hp' := Finset.mem_filter.mp hp
    have hxp : x ≠ p := (Finset.mem_erase.mp hp'.1).1.symm
    exact nonc_intersection_add_fourteen_le_degree_sum G hG hV hxp c hp'.2
  have hsum := Finset.sum_le_sum hterm
  simpa [Finset.sum_add_distrib, Nat.mul_comm, Nat.add_assoc] using hsum

end K58

#print axioms K58.nonc_neighbour_intersection_degree_sum_58
#print axioms K58.card_nonc_add_deg_58
#print axioms K58.nonc_neighbour_degree_sum_58
#print axioms K58.lemmaD_degree_sum
#print axioms K58.lemmaD_degree_sum_58
#print axioms K58.nonc_degree_sum_fourteen
#print axioms K58.nonc_union_fourteen
#print axioms K58.nonc_intersection_add_card_le_degree_sum
#print axioms K58.nonc_intersection_add_fourteen_le_degree_sum
#print axioms K58.nonc_disjoint_of_degree_sum_eq_fourteen
