/-
K58 T0 cube 442 support S42 (swarm smx6oh1f4, member m8): kernel-checked sharpness
witnesses for the K14 common-neighbour bound.

`K14CommonBound` in `S42K14Audit.lean` asks, for a 14-element set carrying a
triangle-free colouring whose internal edges avoid one colour, that any two
vertices have at most four common neighbours of one colour.  Both hypotheses of
the "at most four" bound are used, and the bound is attained:

* `k13_common_five`: a triangle-free 3-colouring of `K_13` in which vertices 0 and
  1 have exactly five common colour-0 neighbours.  So the number 14 is exact:
  the same statement at 13 vertices is false.
* `k14_common_five_four`: a triangle-free 4-colouring of `K_14` in which vertices
  0 and 1 have exactly five common colour-0 neighbours.  So the hypothesis that
  the 14 points use only three colours (one colour avoided inside the set) is
  not removable: it is what the application supplies, where the 14 points are
  the colour-2 neighbourhood of vertex 51 and a colour-2 edge inside it would
  close a colour-2 triangle with 51.

Both matrices come from the cadical search in `../search/sharp.py`; the Lean
file re-checks symmetry, triangle-freeness and the common-neighbour count in the
kernel with `decide` (no `native_decide`, no `sorry`).
-/
import K58.Mixture

namespace K58.S42K14Sharp

open K58

/-- A triangle-free 3-colouring of `K_13` with five common 0-neighbours at 0 and 1. -/
def k13v : Fin 13 → Fin 13 → Fin 3 :=
  ![  ![0, 1, 0, 0, 0, 0, 0, 1, 2, 2, 2, 1, 2],
     ![1, 0, 0, 0, 0, 0, 0, 2, 1, 2, 1, 2, 2],
     ![0, 0, 0, 2, 2, 1, 1, 1, 0, 2, 1, 2, 0],
     ![0, 0, 2, 0, 1, 1, 2, 2, 0, 0, 1, 1, 2],
     ![0, 0, 2, 1, 0, 2, 1, 1, 2, 0, 0, 0, 2],
     ![0, 0, 1, 1, 2, 0, 2, 0, 1, 2, 0, 2, 0],
     ![0, 0, 1, 2, 1, 2, 0, 0, 2, 0, 2, 1, 1],
     ![1, 2, 1, 2, 1, 0, 0, 0, 0, 1, 2, 0, 1],
     ![2, 1, 0, 0, 2, 1, 2, 0, 0, 1, 0, 2, 1],
     ![2, 2, 2, 0, 0, 2, 0, 1, 1, 0, 1, 1, 0],
     ![2, 1, 1, 1, 0, 0, 2, 2, 0, 1, 0, 2, 1],
     ![1, 2, 2, 1, 0, 2, 1, 0, 2, 1, 2, 0, 0],
     ![2, 2, 0, 2, 2, 0, 1, 1, 1, 0, 1, 0, 0]]

def k13G : EdgeCol (Fin 13) 3 where
  col := k13v
  symm := by decide

theorem k13_triangleFree : TriangleFree k13G := by
  unfold TriangleFree
  decide

/-- Vertices 0 and 1 of the `K_13` witness have five common colour-0 neighbours. -/
theorem k13_common_five :
    (Finset.univ.filter (fun z : Fin 13 => z ≠ 0 ∧ z ≠ 1 ∧ k13v 0 z = 0 ∧ k13v 1 z = 0)).card
      = 5 := by
  decide

/-- They are not joined in colour 0, as a counterexample must be. -/
theorem k13_not_joined_red : k13v 0 1 = 1 := by
  decide

/-- A triangle-free 4-colouring of `K_14` with five common 0-neighbours at 0 and 1. -/
def k14fourv : Fin 14 → Fin 14 → Fin 4 :=
  ![  ![0, 1, 0, 0, 0, 0, 0, 3, 3, 1, 1, 3, 2, 1],
     ![1, 0, 0, 0, 0, 0, 0, 2, 1, 2, 2, 1, 1, 3],
     ![0, 0, 0, 1, 2, 3, 1, 1, 0, 0, 2, 3, 0, 0],
     ![0, 0, 1, 0, 1, 2, 2, 0, 1, 2, 0, 2, 0, 3],
     ![0, 0, 2, 1, 0, 2, 2, 0, 0, 1, 1, 2, 0, 3],
     ![0, 0, 3, 2, 2, 0, 1, 2, 2, 1, 0, 0, 0, 3],
     ![0, 0, 1, 2, 2, 1, 0, 2, 1, 0, 1, 0, 0, 3],
     ![3, 2, 1, 0, 0, 2, 2, 0, 1, 0, 1, 0, 2, 3],
     ![3, 1, 0, 1, 0, 2, 1, 1, 0, 1, 0, 0, 2, 3],
     ![1, 2, 0, 2, 1, 1, 0, 0, 1, 0, 0, 1, 2, 3],
     ![1, 2, 2, 0, 1, 0, 1, 1, 0, 0, 0, 1, 2, 3],
     ![3, 1, 3, 2, 2, 0, 0, 0, 0, 1, 1, 0, 2, 3],
     ![2, 1, 0, 0, 0, 0, 0, 2, 2, 2, 2, 2, 0, 3],
     ![1, 3, 0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 0]]

def k14fourG : EdgeCol (Fin 14) 4 where
  col := k14fourv
  symm := by decide

theorem k14four_triangleFree : TriangleFree k14fourG := by
  unfold TriangleFree
  decide

/-- Vertices 0 and 1 of the 4-colour witness have five common colour-0 neighbours,
so a K14 bound without the "one colour is avoided inside the set" hypothesis is false. -/
theorem k14four_common_five :
    (Finset.univ.filter (fun z : Fin 14 => z ≠ 0 ∧ z ≠ 1 ∧ k14fourv 0 z = 0 ∧ k14fourv 1 z = 0)).card
      = 5 := by
  decide

theorem k14four_not_joined_red : k14fourv 0 1 = 1 := by
  decide

#print axioms K58.S42K14Sharp.k13_triangleFree
#print axioms K58.S42K14Sharp.k13_common_five
#print axioms K58.S42K14Sharp.k14four_triangleFree
#print axioms K58.S42K14Sharp.k14four_common_five

end K58.S42K14Sharp
