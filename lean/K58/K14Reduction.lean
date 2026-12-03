/-
Member m7, swarm `smx6q0vta`, direction d5 (continued).

Reduction of the accepted bound to the concrete "five common neighbours" exclusion
of `.ultramath/smx6oh1f4/m1/K14Link.md` (the `k14_exclusion` target), with the
common colour normalised to `0` by an explicit colour permutation.

Together with `K14Transport.lean` this reduces `K58.S42K14.K14ThreeColourBound`
to a single concrete statement about fourteen points, with no cardinality or
counting layer left.
-/
import K58.K14Transport

namespace K58.S42K14

open K58

/-- Permute the colour palette of an edge colouring. -/
def permCol {V : Type*} {k : ℕ} (τ : Equiv.Perm (Fin k)) (H : EdgeCol V k) : EdgeCol V k where
  col i j := τ (H.col i j)
  symm i j := by rw [H.symm]

@[simp] theorem permCol_apply {V : Type*} {k : ℕ} (τ : Equiv.Perm (Fin k)) (H : EdgeCol V k)
    (i j : V) : (permCol τ H).col i j = τ (H.col i j) := rfl

theorem triangleFree_permCol {V : Type*} {k : ℕ} {τ : Equiv.Perm (Fin k)} {H : EdgeCol V k}
    (hH : TriangleFree H) : TriangleFree (permCol τ H) := by
  intro i j l hij hjl hil hmono
  refine hH i j l hij hjl hil ⟨?_, ?_⟩
  · show H.col i j = H.col i l
    exact τ.injective (by simpa [permCol_apply] using hmono.1)
  · show H.col i l = H.col j l
    exact τ.injective (by simpa [permCol_apply] using hmono.2)

theorem commonSet_permCol {V : Type*} [Fintype V] [DecidableEq V] {k : ℕ}
    (τ : Equiv.Perm (Fin k)) (H : EdgeCol V k) (u v : V) (c : Fin k) :
    (Finset.univ.filter (fun z : V => z ≠ u ∧ z ≠ v ∧
        (permCol τ H).col u z = τ c ∧ (permCol τ H).col v z = τ c)) =
      (Finset.univ.filter (fun z : V => z ≠ u ∧ z ≠ v ∧ H.col u z = c ∧ H.col v z = c)) := by
  apply Finset.filter_congr
  intro z _
  simp only [permCol_apply]
  constructor
  · rintro ⟨h1, h2, e1, e2⟩
    exact ⟨h1, h2, τ.injective e1, τ.injective e2⟩
  · rintro ⟨h1, h2, e1, e2⟩
    exact ⟨h1, h2, by rw [e1], by rw [e2]⟩

/-- A colour permutation moving `c` to `0`. -/
def swapToZero (c : Fin 3) : Equiv.Perm (Fin 3) :=
  if h : c = 0 then Equiv.refl (Fin 3) else Equiv.swap c 0

theorem swapToZero_apply (c : Fin 3) : swapToZero c c = 0 := by
  unfold swapToZero
  split
  · next h => rw [h]; rfl
  · next h => exact Equiv.swap_apply_left c 0

/-- The concrete exclusion: no triangle-free three-colouring of fourteen points has
two distinct points both colour-`0` adjacent to a colour-`0` independent five-set.
This is the statement recorded as `k14_exclusion` in
`.ultramath/smx6oh1f4/m1/K14Link.md`. -/
def K14Exclusion : Prop :=
  ∀ (V : Type) [Fintype V] [DecidableEq V] (G : EdgeCol V 3), TriangleFree G →
    Fintype.card V = 14 →
    ∀ {u v : V}, u ≠ v → ∀ {P : Finset V}, P.card = 5 → u ∉ P → v ∉ P →
      (∀ p ∈ P, G.col u p = 0) → (∀ p ∈ P, G.col v p = 0) →
      (∀ p ∈ P, ∀ q ∈ P, p ≠ q → G.col p q ≠ 0) → False

/-- **The counting layer, discharged.**  The exclusion of a colour-`0` common
five-set implies the bound on the *count* of common neighbours (in any colour). -/
theorem fin14Bound_of_exclusion (h : K14Exclusion) : Fin14Bound := by
  intro H hH u v c huv
  by_contra hle
  simp only [not_le] at hle
  set τ := swapToZero c with hτ
  have hτc : τ c = 0 := swapToZero_apply c
  have hEq : (Finset.univ.filter (fun z : Fin 14 => z ≠ u ∧ z ≠ v ∧ H.col u z = c ∧ H.col v z = c))
      = (Finset.univ.filter (fun z : Fin 14 => z ≠ u ∧ z ≠ v ∧
          (permCol τ H).col u z = 0 ∧ (permCol τ H).col v z = 0)) := by
    rw [← commonSet_permCol τ H u v c, hτc]
  have hcard : 5 ≤ (Finset.univ.filter (fun z : Fin 14 => z ≠ u ∧ z ≠ v ∧
      (permCol τ H).col u z = 0 ∧ (permCol τ H).col v z = 0)).card := by
    rw [← hEq]; omega
  obtain ⟨P, hPsub, hPcard⟩ := Finset.exists_subset_card_eq hcard
  have hPmem : ∀ p ∈ P, p ≠ u ∧ p ≠ v ∧ (permCol τ H).col u p = 0 ∧
      (permCol τ H).col v p = 0 := by
    intro p hp
    have h' := hPsub hp
    simpa using (Finset.mem_filter.mp h').2
  have huP : u ∉ P := fun hmem => (hPmem u hmem).1 rfl
  have hvP : v ∉ P := fun hmem => (hPmem v hmem).2.1 rfl
  have hH' : TriangleFree (permCol τ H) := triangleFree_permCol hH
  have hind : ∀ p ∈ P, ∀ q ∈ P, p ≠ q → (permCol τ H).col p q ≠ 0 := by
    intro p hp q hq hpq h0
    refine hH' u p q (fun hcon => huP (hcon ▸ hp)) hpq (fun hcon => huP (hcon ▸ hq)) ⟨?_, ?_⟩
    · rw [(hPmem p hp).2.2.1, (hPmem q hq).2.2.1]
    · rw [(hPmem q hq).2.2.1, h0]
  exact h (Fin 14) _ hH' (by simpa using hcard) huv hPcard huP hvP
    (fun p hp => (hPmem p hp).2.2.1) (fun p hp => (hPmem p hp).2.2.2) hind

/-- **The reduction.**  `K14Exclusion` alone yields the accepted
`K58.S42K14.K14ThreeColourBound`, hence (via the compiled bridge of swarm
`smx6oh1f4`) the S42 exclusion. -/
theorem k14ThreeColourBound_of_exclusion (h : K14Exclusion) : K14ThreeColourBound :=
  k14ThreeColourBound_of_fin14 (fin14Bound_of_exclusion h)

#print axioms K58.S42K14.fin14Bound_of_exclusion
#print axioms K58.S42K14.k14ThreeColourBound_of_exclusion

end K58.S42K14

namespace K58.S42K14

/-! ## End-to-end corollary

The compiled bridge of swarm `smx6oh1f4` turns `K14ThreeColourBound` into the S42
exclusion.  Composing with the reduction above shows that the whole S42 case rests
on the single concrete statement `K14Exclusion`. -/

/-- The S42 exclusion, from the concrete K14 five-common-neighbour exclusion. -/
theorem excluded_of_inputs_three_of_exclusion (h : K14Exclusion)
    (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (d : K58.S42.Inputs G.col)
    (hcard : (nbr G 51 2).card = 14)
    (h1 : G.col 1 51 = 2) (h2 : G.col 2 51 = 2)
    (hredA : ∀ e ∈ endpoints, G.col 1 e = 0) :
    False :=
  excluded_of_inputs_three (k14ThreeColourBound_of_exclusion h) G hG d hcard h1 h2 hredA

#print axioms K58.S42K14.excluded_of_inputs_three_of_exclusion

end K58.S42K14
