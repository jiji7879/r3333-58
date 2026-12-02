import Mathlib

/-!
A minimal kernel for the palette-transfer obstruction.  It deliberately uses
only the colouring semantics, not repository K58 modules or any CNF scan.
-/

namespace PaletteObstruction

universe u

structure Colouring (V : Type u) (k : Nat) where
  col : V → V → Fin k
  symm : ∀ x y, col x y = col y x

/-- Postcompose every edge colour by a permutation; vertices are not moved. -/
def recolour {V : Type u} {k : Nat} (G : Colouring V k)
    (pi : Equiv.Perm (Fin k)) : Colouring V k where
  col x y := pi (G.col x y)
  symm x y := congrArg pi (G.symm x y)

/-- If a pin has colour `c` and `pi` moves `c`, the recolouring violates that
same literal-colour pin.  This needs no SAT hypothesis or auxiliary variables. -/
theorem moved_colour_breaks_pin {V : Type u} {k : Nat}
    (G : Colouring V k) (pi : Equiv.Perm (Fin k)) (r v : V) (c : Fin k)
    (hpin : G.col r v = c) (hmoved : pi c ≠ c) :
    (recolour G pi).col r v ≠ c := by
  change pi (G.col r v) ≠ c
  rw [hpin]
  exact hmoved

/-- The concrete swap used by the executable semantic control. -/
theorem swap02_colour (G : Colouring (Fin 58) 4)
    (hpin : G.col 0 1 = 0) :
    (recolour G (Equiv.swap 0 2)).col 0 1 = 2 := by
  change (Equiv.swap (0 : Fin 4) 2) (G.col 0 1) = 2
  rw [hpin]
  exact Equiv.swap_apply_left 0 2

theorem swap02_breaks_root_pin (G : Colouring (Fin 58) 4)
    (hpin : G.col 0 1 = 0) :
    (recolour G (Equiv.swap 0 2)).col 0 1 ≠ 0 := by
  rw [swap02_colour G hpin]
  decide

#print axioms PaletteObstruction.moved_colour_breaks_pin
#print axioms PaletteObstruction.swap02_colour
#print axioms PaletteObstruction.swap02_breaks_root_pin

end PaletteObstruction
