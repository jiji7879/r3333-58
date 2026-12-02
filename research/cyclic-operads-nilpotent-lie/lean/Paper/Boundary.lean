import Paper.Defs

/-! # Boundary of the proposed operad/cohomology identification

The selected finite scalar output modules are explicitly defined in the source
conventions: `CA_zero` is the kernel of the identity on a one-dimensional space,
and `CC_zero` is that space itself. We do **not** identify the handed-over
generalized Connes or crossed-module output with Getzler--Kapranov `CC`.
-/

namespace Paper.Boundary

/-- A zero-dimensional input, represented by its finite vector-index type. -/
abbrev CA_zero := Fin 0

/-- The one-dimensional output, represented by its finite vector-index type. -/
abbrev CC_zero := Fin 1

/-- A formalization of identifying the zero- and one-dimensional models. -/
def identify_degree_zero : Prop := Nonempty (CA_zero ≃ CC_zero)

/-- No such equivalence exists: it would produce an element of `Fin 0`.
This is a direct type-level audit of explicit indices, not a theorem about the
larger generalized Connes comparison. -/
theorem no_identification_C0_C1 : ¬ identify_degree_zero := by
  rintro ⟨e⟩
  exact Fin.elim0 (e.symm 0)

end Paper.Boundary
