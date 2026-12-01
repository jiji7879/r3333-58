import K58.LemmaD

/-!
Exact base-15 arithmetic used by the case-14352 encoder.  This is only a
scoped instantiation of the existing Lemma D development, not a new counting
theorem or a full-parent proof.  The CNF builder separately checks the physical
units and triangle clauses needed to instantiate the two sets of hypotheses.
-/

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- With an exact 15-point centre neighbourhood, the unconditional two-partner
outside union has at least four points. -/
theorem outside_two_at_least_four_of_base_fifteen
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x y z : V) (c : Fin 4)
    (hxy : x ≠ y) (hyz : y ≠ z) (hxz : x ≠ z)
    (hxyc : G.col x y ≠ c) (hyzc : G.col y z ≠ c) (hxzc : G.col x z ≠ c)
    (hbase : (nbrs G x c).card = 15) :
    4 ≤ ((nbrs G y c \ nbrs G x c) ∪ (nbrs G z c \ nbrs G x c)).card := by
  have hlow := triple_union_bound_58 G hG hV x y z c hxy hyz hxz hxyc hyzc hxzc
  rw [Finset.union_assoc] at hlow
  have hupp := card_union_two_partners_le (nbrs G x c) (nbrs G y c) (nbrs G z c)
  omega

/-- Under Lemma D's three-distinct-colour hypothesis and an exact 15-point
centre neighbourhood, the three-partner outside union has at least nine points. -/
theorem outside_three_at_least_nine_of_base_fifteen
    (G : EdgeCol V 4) (hG : TriangleFree G)
    (hV : Fintype.card V = 58) (x : V) (c : Fin 4)
    (D : Finset (Fin 4)) (p : Fin 4 → V)
    (hD : ∀ d ∈ D, d ≠ c ∧ x ≠ p d ∧ G.col x (p d) = d)
    (hDcard : D.card = 3) (hbase : (nbrs G x c).card = 15) :
    9 ≤ (D.biUnion (fun d => nbrs G (p d) c \ nbrs G x c)).card := by
  have hlow := lemmaD_three_58 G hG hV x c D p hD hDcard
  have hupp := card_union_partner_family_le (nbrs G x c) D (fun d => nbrs G (p d) c)
  omega

#print axioms K58.outside_two_at_least_four_of_base_fifteen
#print axioms K58.outside_three_at_least_nine_of_base_fifteen

end K58
