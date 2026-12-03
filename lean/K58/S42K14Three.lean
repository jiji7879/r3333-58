/-
K58 T0 cube 442 support S42 (member m8): glue from a 3-colouring K14 bound to the
4-palette form used by `S42K14Audit.K14CommonBound`.

`K14ThreeColourBound` is the statement about a genuine triangle-free 3-colouring
of a 14-point type that a finite enumeration would prove.
`k14CommonBound_of_three` transfers it: a 14-element set whose internal edges
avoid one colour `d` is a 3-coloured `K_14` after collapsing the palette
`{c // c ≠ d}` to `Fin 3`.  So a proof of the 3-colouring statement completes
`K58.S42K14.excluded_of_inputs` with no further bridge.
-/
import K58.S42K14Audit

namespace K58.S42K14

open K58

/-- The K14 common-neighbour bound for a triangle-free 3-colouring of a 14-point
type: any two distinct vertices have at most four common neighbours of one colour. -/
def K14ThreeColourBound : Prop :=
  ∀ (V : Type) [Fintype V] [DecidableEq V] (H : EdgeCol V 3), TriangleFree H →
    (Finset.univ : Finset V).card = 14 →
    ∀ (u v : V) (c : Fin 3), u ≠ v →
      (Finset.univ.filter (fun z => z ≠ u ∧ z ≠ v ∧ H.col u z = c ∧ H.col v z = c)).card ≤ 4

/-- The palette `Fin 4` with one colour removed has three elements. -/
theorem card_palette (d : Fin 4) : Fintype.card {x : Fin 4 // x ≠ d} = 3 := by
  rw [Fintype.card_subtype]
  fin_cases d <;> decide

/-- **The transfer.**  The 3-colouring bound implies the 4-palette bound used by
`excluded_of_K14`: inside a 14-element set that avoids the colour `d`, collapse
the three remaining colours to `Fin 3`. -/
theorem k14CommonBound_of_three (h3 : K14ThreeColourBound) (G : EdgeCol (Fin 58) 4)
    (hG : TriangleFree G) : K14CommonBound G := by
  classical
  intro S d c hcard havoid u hu v hv huv
  have havoid' : ∀ x y : ↥S, x ≠ y → G.col x.1 y.1 ≠ d :=
    fun x y hxy => havoid x.1 x.2 y.1 y.2 (fun hh => hxy (Subtype.ext hh))
  let φ : {x : Fin 4 // x ≠ d} ≃ Fin 3 := Fintype.equivFinOfCardEq (card_palette d)
  let ψ : Fin 4 → Fin 3 := fun x => if h : x = d then 0 else φ ⟨x, h⟩
  have hψ : ∀ (x : Fin 4) (hx : x ≠ d), ψ x = φ ⟨x, hx⟩ := fun x hx => dif_neg hx
  have hψinj : ∀ a b : Fin 4, a ≠ d → b ≠ d → ψ a = ψ b → a = b := by
    intro a b ha hb hab
    rw [hψ a ha, hψ b hb] at hab
    exact congrArg Subtype.val (φ.injective hab)
  let H : EdgeCol ↥S 3 :=
    { col := fun p q => ψ (G.col p.1 q.1)
      symm := by
        intro p q
        show ψ (G.col p.1 q.1) = ψ (G.col q.1 p.1)
        rw [G.symm p.1 q.1] }
  have hH : TriangleFree H := by
    intro p q r hpq hqr hpr hmono
    obtain ⟨e1, e2⟩ := hmono
    have h1 : G.col p.1 q.1 = G.col p.1 r.1 :=
      hψinj _ _ (havoid' p q hpq) (havoid' p r hpr) e1
    have h2 : G.col p.1 r.1 = G.col q.1 r.1 :=
      hψinj _ _ (havoid' p r hpr) (havoid' q r hqr) e2
    exact hG p.1 q.1 r.1 (fun hh => hpq (Subtype.ext hh)) (fun hh => hqr (Subtype.ext hh))
      (fun hh => hpr (Subtype.ext hh)) ⟨h1, h2⟩
  have hcardS : (Finset.univ : Finset ↥S).card = 14 := by
    rw [Finset.card_univ, Fintype.card_coe]
    exact hcard
  by_cases hcd : c = d
  · have hempty : commonNbr G S u v c = ∅ := by
      rw [Finset.eq_empty_iff_forall_notMem]
      intro z hz
      obtain ⟨hzS, hzu, hzv, hc1, hc2⟩ := Finset.mem_filter.mp hz
      exact havoid u hu z hzS (fun hh => hzu hh.symm) (by rw [hc1, hcd])
    rw [hempty]
    simp
  · obtain hbound := h3 ↥S H hH hcardS ⟨u, hu⟩ ⟨v, hv⟩ (φ ⟨c, hcd⟩)
      (fun hh => huv (by simpa using congrArg Subtype.val hh))
    have hbridge :
        (Finset.univ.filter (fun z : ↥S => z ≠ ⟨u, hu⟩ ∧ z ≠ ⟨v, hv⟩ ∧
          H.col ⟨u, hu⟩ z = φ ⟨c, hcd⟩ ∧ H.col ⟨v, hv⟩ z = φ ⟨c, hcd⟩)).card
          = (commonNbr G S u v c).card := by
      refine Finset.card_bij (fun (z : ↥S) (_ : z ∈ Finset.univ.filter (fun z : ↥S => z ≠ ⟨u, hu⟩ ∧ z ≠ ⟨v, hv⟩ ∧
          H.col ⟨u, hu⟩ z = φ ⟨c, hcd⟩ ∧ H.col ⟨v, hv⟩ z = φ ⟨c, hcd⟩)) => z.1) ?_ ?_ ?_
      · intro z hz
        simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hz
        obtain ⟨hzu, hzv, h1, h2⟩ := hz
        have hzu' : z.1 ≠ u := fun hh => hzu (Subtype.ext hh)
        have hzv' : z.1 ≠ v := fun hh => hzv (Subtype.ext hh)
        have c1 : G.col u z.1 = c := by
          apply hψinj _ _ (havoid' ⟨u, hu⟩ z (fun hh => hzu hh.symm)) hcd
          show ψ (G.col u z.1) = ψ c
          rw [show ψ (G.col u z.1) = φ ⟨c, hcd⟩ from h1, hψ c hcd]
        have c2 : G.col v z.1 = c := by
          apply hψinj _ _ (havoid' ⟨v, hv⟩ z (fun hh => hzv hh.symm)) hcd
          show ψ (G.col v z.1) = ψ c
          rw [show ψ (G.col v z.1) = φ ⟨c, hcd⟩ from h2, hψ c hcd]
        simp only [commonNbr, Finset.mem_filter]
        exact ⟨z.2, hzu', hzv', c1, c2⟩
      · intro z1 _ z2 _ heq
        exact Subtype.ext heq
      · intro y hy
        obtain ⟨hyS, hyu, hyv, hc1, hc2⟩ := Finset.mem_filter.mp hy
        refine ⟨⟨y, hyS⟩, ?_, rfl⟩
        simp only [Finset.mem_filter, Finset.mem_univ, true_and]
        refine ⟨fun hh => hyu (by simpa using congrArg Subtype.val hh),
                fun hh => hyv (by simpa using congrArg Subtype.val hh), ?_, ?_⟩
        · show ψ (G.col u y) = φ ⟨c, hcd⟩
          rw [hψ (G.col u y) (havoid' ⟨u, hu⟩ ⟨y, hyS⟩ (fun hh => hyu (congrArg Subtype.val hh).symm))]
          exact congrArg φ (Subtype.ext hc1)
        · show ψ (G.col v y) = φ ⟨c, hcd⟩
          rw [hψ (G.col v y) (havoid' ⟨v, hv⟩ ⟨y, hyS⟩ (fun hh => hyv (congrArg Subtype.val hh).symm))]
          exact congrArg φ (Subtype.ext hc2)
    rw [← hbridge]
    exact hbound

/-- The S42 exclusion from the compiled local certificate, the placement facts,
and the 3-colouring K14 bound. -/
theorem excluded_of_inputs_three (h3 : K14ThreeColourBound)
    (G : EdgeCol (Fin 58) 4) (hG : TriangleFree G)
    (d : K58.S42.Inputs G.col)
    (hcard : (nbr G 51 2).card = 14)
    (h1 : G.col 1 51 = 2) (h2 : G.col 2 51 = 2)
    (hredA : ∀ e ∈ endpoints, G.col 1 e = 0) :
    False :=
  excluded_of_inputs G hG (k14CommonBound_of_three h3 G hG) d hcard h1 h2 hredA

#print axioms K58.S42K14.k14CommonBound_of_three
#print axioms K58.S42K14.excluded_of_inputs_three

end K58.S42K14
