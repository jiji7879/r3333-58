import Mathlib

/-!
# Finite Chevalley--Eilenberg sanity checks

The selected example is the three-dimensional Heisenberg Lie algebra. The matrix
`firstDifferential` is the *scalar* CE differential on one-cochains:
`dx* = dy* = 0`, `dz*(x,y) = -1`. All claims in this module are elementary.
No generalized cyclic homology, cyclic operad or crossed-module result is asserted.
-/

namespace Paper.Heisenberg

/-- Structure constants `[x,y] = z`, with antisymmetric extension. -/
def bracketCoeff : Fin 3 → Fin 3 → Fin 3 → ℚ
  | 0, 1, 2 => 1
  | 1, 0, 2 => -1
  | _, _, _ => 0

/-- The entrywise Jacobi check in this chosen basis. -/
theorem bracketCoeff_jacobi : ∀ i j k t : Fin 3,
    (Finset.univ : Finset (Fin 3)).sum (fun u =>
      bracketCoeff i j u * bracketCoeff u k t +
      bracketCoeff j k u * bracketCoeff u i t +
      bracketCoeff k i u * bracketCoeff u j t) = 0 := by
  decide +kernel

/-- All brackets with the selected centre direction vanish. -/
theorem bracketCoeff_central : ∀ i k, bracketCoeff i 2 k = 0 := by
  decide

/-- The antisymmetry check in the chosen basis. -/
theorem bracketCoeff_antisymm : ∀ i j k,
    bracketCoeff i j k = -bracketCoeff j i k := by
  decide

/-- Matrix of `d : Λ^1(g*) → Λ^2(g*)` in the ordered exterior basis. -/
def firstDifferential : Matrix (Fin 3) (Fin 3) ℚ :=
  !![0, 0, -1; 0, 0, 0; 0, 0, 0]

/-- The zero matrix `d : Λ^2(g*) → Λ^3(g*)` for the Heisenberg example. -/
def secondDifferential : Matrix (Fin 1) (Fin 3) ℚ := 0

/-- Formula giving `d(z*) = -x* ∧ y*` on a one-cochain vector. -/
theorem firstDifferential_mulVec (a b c : ℚ) :
    firstDifferential.mulVec ![a, b, c] = ![-c, 0, 0] := by
  funext i
  fin_cases i <;>
    simp [firstDifferential, Matrix.mulVec, dotProduct, Fin.sum_univ_three]

/-- The nonzero part of the complex satisfies `d² = 0`. -/
theorem second_comp_first : secondDifferential * firstDifferential = 0 := by
  ext i j
  fin_cases i <;>
    simp [secondDifferential, firstDifferential, Matrix.mul_apply]

/-- The rank-one image is precisely the span of `-(x* ∧ y*)`. -/
theorem image_firstDifferential (v : Fin 3 → ℚ) :
    (∃ w, firstDifferential.mulVec w = v) ↔
      v ∈ Set.range (fun q : ℚ => ![-q, 0, 0]) := by
  constructor
  · rintro ⟨w, rfl⟩
    refine ⟨w 2, ?_⟩
    have hw : ![w 0, w 1, w 2] = w := by
      ext i
      fin_cases i <;> rfl
    rw [← hw]
    exact (firstDifferential_mulVec (w 0) (w 1) (w 2)).symm
  · rintro ⟨q, rfl⟩
    exact ⟨![0, 0, q], firstDifferential_mulVec 0 0 q⟩

/-- The ordered exterior-binomial dimensions `1,3,3,1`. -/
theorem exteriorDimensions :
    (Nat.choose 3 0, Nat.choose 3 1, Nat.choose 3 2, Nat.choose 3 3) = (1, 3, 3, 1) := by
  decide

end Paper.Heisenberg
