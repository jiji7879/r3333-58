import K58.Mixture

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- On a nonred edge `vh` of colour `s` with a fourteen-vertex `s`-link at `v`,
at least three of the other thirteen link vertices are joined to `h` in red. -/
theorem three_zero_spokes (G : EdgeCol V 4) (hG : TriangleFree G)
    {v h : V} {s : Fin 4} (hs : s ≠ 0)
    (hh : h ∈ nbr G v s) (hcard : (nbr G v s).card = 14) :
    3 ≤ (((nbr G v s).erase h).filter (fun x => G.col h x = 0)).card := by
  classical
  let T := (nbr G v s).erase h
  have hTcard : T.card = 13 := by
    change ((nbr G v s).erase h).card = 13
    rw [Finset.card_erase_of_mem hh, hcard]
  have hmaps : Set.MapsTo (fun x : V => G.col h x)
      (↑T : Set V) (↑(Finset.univ : Finset (Fin 4)) : Set (Fin 4)) :=
    fun x _ => Finset.mem_univ _
  have hsum0 := Finset.card_eq_sum_card_fiberwise hmaps
  have hsum : ∑ c : Fin 4, (T.filter (fun x => G.col h x = c)).card = T.card := hsum0.symm
  have hle (c : Fin 4) (hc : c ≠ s) :
      (T.filter (fun x => G.col h x = c)).card ≤ 5 := by
    refine (Finset.card_le_card ?_).trans (mixture G hG v h s c (Ne.symm hc))
    intro x hx
    have hx' := Finset.mem_filter.mp hx
    have hxT : x ∈ T := hx'.1
    have hxN : x ∈ nbr G v s := Finset.mem_of_mem_erase hxT
    have hxh : x ≠ h := (Finset.mem_erase.mp hxT).1
    exact Finset.mem_inter.mpr ⟨hxN, by simp [nbr, hxh, hx'.2]⟩
  have hzero : (T.filter (fun x => G.col h x = s)).card = 0 := by
    rw [Finset.card_eq_zero]
    apply Finset.eq_empty_iff_forall_notMem.mpr
    intro x hx
    have hx' := Finset.mem_filter.mp hx
    have hxN : x ∈ nbr G v s := Finset.mem_of_mem_erase hx'.1
    have hxh : x ≠ h := (Finset.mem_erase.mp hx'.1).1
    exact nbr_indep G hG v s h hh x hxN (Ne.symm hxh) hx'.2
  change 3 ≤ (T.filter (fun x => G.col h x = 0)).card
  fin_cases s
  · exact (hs rfl).elim
  · have h2 := hle 2 (by decide)
    have h3 := hle 3 (by decide)
    have hzero' : (T.filter (fun x => G.col h x = 1)).card = 0 := by simpa using hzero
    rw [Fin.sum_univ_four, hzero', hTcard] at hsum
    omega
  · have h1 := hle 1 (by decide)
    have h3 := hle 3 (by decide)
    have hzero' : (T.filter (fun x => G.col h x = 2)).card = 0 := by simpa using hzero
    rw [Fin.sum_univ_four, hzero', hTcard] at hsum
    omega
  · have h1 := hle 1 (by decide)
    have h2 := hle 2 (by decide)
    have hzero' : (T.filter (fun x => G.col h x = 3)).card = 0 := by simpa using hzero
    rw [Fin.sum_univ_four, hzero', hTcard] at hsum
    omega

#print axioms K58.three_zero_spokes

end K58
