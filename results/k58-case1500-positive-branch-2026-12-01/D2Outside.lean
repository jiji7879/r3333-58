import K58.LemmaD

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- The exact set-cardinality condition encoded in the case-1500 DIMACS
extension. It is just the contrapositive of the verified no-two-near-copy
form of Lemma D, so equality of the two colours at `x` is irrelevant. -/
theorem three_outside_of_pairwise (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x y z : V) (c : Fin 4)
    (hxy : x ≠ y) (hyz : y ≠ z) (hxz : x ≠ z)
    (hxyc : G.col x y ≠ c) (hyzc : G.col y z ≠ c) (hxzc : G.col x z ≠ c) :
    3 ≤ ((nbrs G y c \ nbrs G x c) ∪
      (nbrs G z c \ nbrs G x c)).card := by
  by_contra h
  have hle : ((nbrs G y c \ nbrs G x c) ∪
      (nbrs G z c \ nbrs G x c)).card ≤ 2 := by omega
  exact no_two_near_copy G hG hV x y z c hxy hyz hxz hxyc hyzc hxzc hle

#print axioms K58.three_outside_of_pairwise

end K58
