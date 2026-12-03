/-
The K14 common-neighbour bound in the guarded form used by the T0 encoders.

`joined.formula` puts at most four colour-`c` contacts from a vertex `z` into
common red supports of two centres, after assuming that both centre edges at `z`
have colour `c`.  Those clauses are not an extra classification hypothesis: if
`N_c(z)` has fourteen vertices, they follow directly from the proved K14 bound.
-/
import K58.K14Final
import K58.Ticket

namespace K58.T0K14

open K58

/-- The T0 degree caps force every non-red neighbourhood to have fourteen
vertices: the four degrees sum to 57, the red degree is at most 15 and every
other degree is at most 14. -/
theorem nonred_link_card (G : EdgeCol (Fin 58) 4) (z : Fin 58)
    (hred : deg G z 0 ≤ 15)
    (hother : ∀ d : Fin 4, d ≠ 0 → deg G z d ≤ 14)
    {c : Fin 4} (hc : c ≠ 0) : (nbr G z c).card = 14 := by
  rw [nbr_card]
  have hsum := sum_deg_eq_card_sub_one G z
  rw [show Fintype.card (Fin 58) = 58 by decide, Fin.sum_univ_four] at hsum
  have h1 := hother 1 (by decide)
  have h2 := hother 2 (by decide)
  have h3 := hother 3 (by decide)
  fin_cases c
  · exact (hc rfl).elim
  · change deg G z 1 = 14
    omega
  · change deg G z 2 = 14
    omega
  · change deg G z 3 = 14
    omega

/-- A common-neighbour bound inside any fourteen-vertex `c`-link.  The colour
`d` whose common neighbours are counted need not be different from `c`. -/
theorem commonNbr_le_four (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (z : Fin 58) (c d : Fin 4) (hcard : (nbr G z c).card = 14)
    (u : Fin 58) (hu : u ∈ nbr G z c) (v : Fin 58) (hv : v ∈ nbr G z c)
    (huv : u ≠ v) :
    (S42K14.commonNbr G (nbr G z c) u v d).card ≤ 4 :=
  S42K14.k14CommonBound_of_three S42K14.k14ThreeColourBound_core G hG
    (nbr G z c) c d hcard (S42K14.nbr_two_avoid G hG z c) u hu v hv huv

/-- The guarded finite-support form emitted by `joined.py`.  If every vertex of
`L` is a red neighbour of two distinct centres `u`, `v`, then a fourteen-vertex
`c`-link at `z` contains at most four vertices of `L`.  Membership of `u` and
`v` in that link is the Boolean guard in the CNF. -/
theorem common_support_le_four (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (z : Fin 58) (c : Fin 4) (hcard : (nbr G z c).card = 14)
    (u : Fin 58) (hu : u ∈ nbr G z c) (v : Fin 58) (hv : v ∈ nbr G z c)
    (huv : u ≠ v) (L : Finset (Fin 58))
    (hL : ∀ w ∈ L, G.col u w = 0 ∧ G.col v w = 0)
    (hLne : ∀ w ∈ L, w ≠ u ∧ w ≠ v) :
    ((nbr G z c) ∩ L).card ≤ 4 := by
  have hsub : (nbr G z c) ∩ L ⊆ S42K14.commonNbr G (nbr G z c) u v 0 := by
    intro w hw
    obtain ⟨hwlink, hwL⟩ := Finset.mem_inter.mp hw
    simp only [S42K14.commonNbr, Finset.mem_filter]
    exact ⟨hwlink, (hLne w hwL).1, (hLne w hwL).2, (hL w hwL).1, (hL w hwL).2⟩
  exact (Finset.card_le_card hsub).trans (commonNbr_le_four G hG z c 0 hcard u hu v hv huv)

#print axioms K58.T0K14.nonred_link_card
#print axioms K58.T0K14.commonNbr_le_four
#print axioms K58.T0K14.common_support_le_four

end K58.T0K14
