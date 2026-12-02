import K58.Palette

set_option autoImplicit false

namespace K58.ColourGuardGadgetAudit

/-- The exact palette-symmetry statement used by the explicit M-variable
transfer in REPORT.md.  U (`false`) and T (`true`) are treated separately. -/
theorem palette_15_rechecked (t : Bool) (p : Equiv.Perm (Fin 3)) :
    ∃ e : Equiv.Perm (Fin 15), ∀ i j, i ≠ j →
      (template 15 t).col (e i) (e j) = p ((template 15 t).col i j) := by
  exact K58.palette_15 t p

#print axioms K58.ColourGuardGadgetAudit.palette_15_rechecked
#print axioms K58.palette_15
#print axioms R4333.k15PaletteVertexMap_bijective
#print axioms R4333.k15PaletteVertexMap_preserves
#print axioms R4333.k15Template_fullPaletteSymmetry

end K58.ColourGuardGadgetAudit
