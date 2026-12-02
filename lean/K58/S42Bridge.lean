import K58.Basic
import K58.S42FiveSpokes

namespace K58.S42

/-- Ordered triangle-freeness follows from the project's symmetric graph notion. -/
theorem good_of_triangleFree (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G) : Good G.col := by
  intro i j k c hij hjk eij eik ejk
  exact hG i j k (ne_of_lt hij) (ne_of_lt hjk) (ne_of_lt (hij.trans hjk))
    ⟨eij.trans eik.symm, eik.trans ejk.symm⟩

/-- The five-spoke theorem restated for the project's actual edge colourings. -/
theorem fiveSpokes_of_triangleFree (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (d : Inputs G.col) :
    G.col 17 51 = 2 ∧ G.col 30 51 = 2 ∧ G.col 34 51 = 2 ∧
      G.col 44 51 = 2 ∧ G.col 45 51 = 2 :=
  fiveSpokes G.col (good_of_triangleFree G hG) d

#print axioms K58.S42.good_of_triangleFree
#print axioms K58.S42.fiveSpokes_of_triangleFree

end K58.S42
