/-
Member m7, swarm `smx6q0vta`, direction d5: the certified reduction layer for the
K14 common-neighbour bound.

`K58.S42K14.K14ThreeColourBound` (file `.ultramath/smx6oh1f4/m8/lean/S42K14Three.lean`)
quantifies over an arbitrary finite type `V` of cardinality 14.  Any proof by a
finite enumeration will be performed on `Fin 14`.  This file supplies the
transport that converts such a `Fin 14` statement into the exact accepted
statement, so that a refutation on `Fin 14` closes `K14ThreeColourBound` for all
`V`, `u`, `v`, `c`.

Nothing here assumes the bound; the theorem is an implication whose hypothesis
is the `Fin 14` statement.
-/
import K58.Basic
import K58.S42K14Three

namespace K58.S42K14

open K58

/-- The accepted bound restricted to the model case `V = Fin 14`, with `u`, `v`,
`c` still arbitrary (no symmetry reduction is used). -/
def Fin14Bound : Prop :=
  ∀ (H : EdgeCol (Fin 14) 3), TriangleFree H →
    ∀ (u v : Fin 14) (c : Fin 3), u ≠ v →
      (Finset.univ.filter (fun z : Fin 14 => z ≠ u ∧ z ≠ v ∧ H.col u z = c ∧ H.col v z = c)).card ≤ 4

/-- Pull an edge colouring back along an equivalence of vertex types. -/
def pullCol {V W : Type*} {k : ℕ} (e : V ≃ W) (H : EdgeCol V k) : EdgeCol W k where
  col p q := H.col (e.symm p) (e.symm q)
  symm p q := H.symm (e.symm p) (e.symm q)

@[simp] theorem pullCol_apply {V W : Type*} {k : ℕ} (e : V ≃ W) (H : EdgeCol V k) (p q : W) :
    (pullCol e H).col p q = H.col (e.symm p) (e.symm q) := rfl

theorem triangleFree_pullCol {V W : Type*} {k : ℕ} {e : V ≃ W} {H : EdgeCol V k}
    (hH : TriangleFree H) : TriangleFree (pullCol e H) := by
  intro i j l hij hjl hil hmono
  refine hH (e.symm i) (e.symm j) (e.symm l) ?_ ?_ ?_ ?_
  · exact fun h => hij (by simpa using congrArg e h)
  · exact fun h => hjl (by simpa using congrArg e h)
  · exact fun h => hil (by simpa using congrArg e h)
  · exact hmono

/-- The common-`c`-neighbour set of `u`, `v` transported along an equivalence. -/
theorem commonSet_image {V W : Type*} [Fintype V] [DecidableEq V] [Fintype W] [DecidableEq W]
    {k : ℕ} (e : V ≃ W) (H : EdgeCol V k) (u v : V) (c : Fin k) :
    (Finset.univ.filter (fun z : V => z ≠ u ∧ z ≠ v ∧ H.col u z = c ∧ H.col v z = c)).image e =
      (Finset.univ.filter (fun z : W => z ≠ e u ∧ z ≠ e v ∧
        (pullCol e H).col (e u) z = c ∧ (pullCol e H).col (e v) z = c)) := by
  ext z
  simp only [Finset.mem_image, Finset.mem_filter, Finset.mem_univ, true_and]
  constructor
  · rintro ⟨y, ⟨hyu, hyv, h1, h2⟩, rfl⟩
    refine ⟨?_, ?_, ?_, ?_⟩
    · exact fun h => hyu (e.injective h)
    · exact fun h => hyv (e.injective h)
    · show (pullCol e H).col (e u) (e y) = c
      rw [pullCol_apply, Equiv.symm_apply_apply, Equiv.symm_apply_apply]
      exact h1
    · show (pullCol e H).col (e v) (e y) = c
      rw [pullCol_apply, Equiv.symm_apply_apply, Equiv.symm_apply_apply]
      exact h2
  · rintro ⟨hzu, hzv, h1, h2⟩
    refine ⟨e.symm z, ⟨?_, ?_, ?_, ?_⟩, by simp⟩
    · exact fun h => hzu (by simpa using congrArg e h)
    · exact fun h => hzv (by simpa using congrArg e h)
    · have h1' : H.col (e.symm (e u)) (e.symm z) = c := h1
      simpa using h1'
    · have h2' : H.col (e.symm (e v)) (e.symm z) = c := h2
      simpa using h2'

/-- **Transport.**  The `Fin 14` statement implies the accepted bound on every
finite type of cardinality 14. -/
theorem k14ThreeColourBound_of_fin14 (h : Fin14Bound) : K14ThreeColourBound := by
  intro V _ _ H hH hcard u v c huv
  let e : V ≃ Fin 14 := Fintype.equivFinOfCardEq hcard
  have hH' : TriangleFree (pullCol e H) := triangleFree_pullCol hH
  have hbound := h (pullCol e H) hH' (e u) (e v) c (by simpa using huv)
  have hEq : (Finset.univ.filter (fun z : V => z ≠ u ∧ z ≠ v ∧ H.col u z = c ∧ H.col v z = c)).card
      = (Finset.univ.filter (fun z : Fin 14 => z ≠ e u ∧ z ≠ e v ∧
          (pullCol e H).col (e u) z = c ∧ (pullCol e H).col (e v) z = c)).card := by
    rw [← Finset.card_image_of_injective
      (s := Finset.univ.filter (fun z : V => z ≠ u ∧ z ≠ v ∧ H.col u z = c ∧ H.col v z = c))
      e.injective, commonSet_image e H u v c]
  rw [hEq]
  exact hbound

#print axioms K58.S42K14.k14ThreeColourBound_of_fin14

end K58.S42K14
