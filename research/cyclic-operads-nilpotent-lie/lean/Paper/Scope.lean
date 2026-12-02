import Paper.Defs

/-! # Exact ordinary nilpotence premise available in Mathlib

This is the *input half only*. It does not create any of the operadic or
generalized-cyclic objects in the handover's conclusion.
-/

namespace Paper.Scope

/-- A nilpotent Lie algebra, as a self-module in Mathlib's convention. -/
def NilpotentPremise (L : Type*) [LieRing L] : Prop := LieModule.IsNilpotent L L

/-- The class-based premise is equivalent to termination of the lower central
series over the selected coefficient ring. Characteristic zero and finite
dimensionality are additional hypotheses, not part of this proposition. -/
theorem nilpotentPremise_iff {R L : Type*} [CommRing R] [LieRing L] [LieAlgebra R L] :
    NilpotentPremise L ↔ ∃ k, LieModule.lowerCentralSeries R L L k = ⊥ :=
  LieModule.isNilpotent_iff R L L

end Paper.Scope
