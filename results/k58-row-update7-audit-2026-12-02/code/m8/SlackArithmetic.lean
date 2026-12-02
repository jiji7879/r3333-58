import Mathlib

namespace K58Update7M8

/-- Exact slack profiles for case 199.62 with two distinctly coloured partners.
`delta16`, `delta17` are the sums of the two passive-bin deficits at the partners.
No natural subtraction is used in the hypotheses. -/
theorem distinct_sender_profiles
    (nd ne nf a b delta16 delta17 : ℕ)
    (hsum : nd + ne + nf = 42)
    (h16 : nd + delta16 = 11 + a)
    (h17 : ne + delta17 = 11 + b)
    (hq : a + b ≤ 5) (hf : nf ≤ 16) :
    (nf = 15 ∧ a + b = 5 ∧ delta16 + delta17 = 0) ∨
    (nf = 16 ∧ a + b = 4 ∧ delta16 + delta17 = 0) ∨
    (nf = 16 ∧ a + b = 5 ∧ delta16 + delta17 = 1) := by
  omega

/-- If the two partner edges have the same colour, that active class has size at
most 13 in case 199.62. At least one of the other two classes is critical. -/
theorem same_sender_has_critical_class
    (nd ne nf : ℕ) (hsum : nd + ne + nf = 42)
    (hd : nd ≤ 13) (he : ne ≤ 16) (hf : nf ≤ 16) :
    15 ≤ ne ∨ 15 ≤ nf := by
  omega

/-- In any 3-colouring of the forced 16-vertex class, the three internal colour
degrees at a vertex sum to 15 and each is at most five by R(3,3)=6. -/
theorem critical16_internal_degrees (a b c : ℕ)
    (hsum : a + b + c = 15) (ha : a ≤ 5) (hb : b ≤ 5) (hc : c ≤ 5) :
    a = 5 ∧ b = 5 ∧ c = 5 := by
  omega

/-- The corresponding catalogue-independent regularity at order 15. -/
theorem critical15_internal_degrees (a b c : ℕ)
    (hsum : a + b + c = 14) (ha : a ≤ 5) (hb : b ≤ 5) (hc : c ≤ 5) :
    (a = 4 ∧ b = 5 ∧ c = 5) ∨
    (a = 5 ∧ b = 4 ∧ c = 5) ∨
    (a = 5 ∧ b = 5 ∧ c = 4) := by
  omega

#print axioms distinct_sender_profiles
#print axioms same_sender_has_critical_class
#print axioms critical16_internal_degrees
#print axioms critical15_internal_degrees

end K58Update7M8
