import K58.PBRoot
import K58.LemmaDSingleSender

open Finset

namespace K58

/-- Rename the four edge colours, retaining the vertex labels. -/
def recolour (G : EdgeCol (Fin 58) 4) (p : Equiv.Perm (Fin 4)) : EdgeCol (Fin 58) 4 where
  col i j := p (G.col i j)
  symm i j := congrArg p (G.symm i j)

@[simp] theorem deg_recolour (G : EdgeCol (Fin 58) 4) (p : Equiv.Perm (Fin 4))
    (x : Fin 58) (c : Fin 4) : deg (recolour G p) x (p c) = deg G x c := by
  unfold deg
  congr 1
  ext y
  simp [recolour]

/-- Send nonred `d` to blue 0 and red 0 to colour 3.  The two swaps are
well-defined also when d=3. -/
def nonredPalette (d : Fin 4) : Equiv.Perm (Fin 4) :=
  (Equiv.swap 0 d).trans (Equiv.swap d 3)

lemma nonredPalette_d {d : Fin 4} (hd : d ≠ 0) : nonredPalette d d = 0 := by
  fin_cases d <;> simp_all [nonredPalette, Equiv.swap_apply_def]

lemma nonredPalette_0 {d : Fin 4} (hd : d ≠ 0) : nonredPalette d 0 = 3 := by
  fin_cases d <;> simp_all [nonredPalette]

lemma degree_sum_57 (G : EdgeCol (Fin 58) 4) (x : Fin 58) :
    deg G x 0 + deg G x 1 + deg G x 2 + deg G x 3 = 57 := by
  have h := Finset.card_eq_sum_card_fiberwise (s := univ.erase x)
    (t := (univ : Finset (Fin 4))) (f := fun y : Fin 58 => G.col x y)
    (fun x _ => mem_univ _)
  have hcard : (univ.erase x).card = 57 := by
    rw [Finset.card_erase_of_mem (mem_univ x), Finset.card_univ]
    simp
  rw [hcard] at h
  have hterm : ∀ c : Fin 4, ((univ.erase x).filter (fun y : Fin 58 => G.col x y = c)).card =
      deg G x c := by
    intro c
    rw [deg, ← Finset.filter_filter]
    congr 1
    ext y
    simp only [mem_filter, mem_erase, mem_univ, true_and]
    tauto
  rw [Finset.sum_congr rfl (fun c _ => hterm c)] at h
  rw [h, Fin.sum_univ_four]

/-- The attached upper caps already force the exact two-sided profile. -/
lemma attached_exact_degrees (G : EdgeCol (Fin 58) 4)
    (hred : ∀ x, deg G x 0 ≤ 15)
    (hord : ∀ x c, c ≠ 0 → deg G x c ≤ 14) (x : Fin 58) :
    deg G x 0 = 15 ∧ ∀ c : Fin 4, c ≠ 0 → deg G x c = 14 := by
  have hs := degree_sum_57 G x
  have h0 := hred x
  have h1 := hord x 1 (by decide)
  have h2 := hord x 2 (by decide)
  have h3 := hord x 3 (by decide)
  have hr : deg G x 0 = 15 := by omega
  refine ⟨hr, ?_⟩
  intro c hc
  fin_cases c
  · exact False.elim (hc rfl)
  · change deg G x 1 = 14
    omega
  · change deg G x 2 = 14
    omega
  · change deg G x 3 = 14
    omega

/-- The stronger common-red bound for the attached nonred centre--centre edge.
For centres 1 and 2, host 0 supplies the one common neighbour outside the three
outer-cell intersections, hence their outer overlap sum is at most eleven. -/
theorem nonred_edge_red_codegree_le_twelve_attached
    (G : EdgeCol (Fin 58) 4) (hT : TriangleFree G)
    {u v : Fin 58} (huv : u ≠ v) (hnonred : G.col u v ≠ 0)
    (hred : ∀ x, deg G x 0 ≤ 15)
    (hord : ∀ x c, c ≠ 0 → deg G x c ≤ 14) :
    (nbrs G u 0 ∩ nbrs G v 0).card ≤ 12 := by
  rw [Finset.inter_comm]
  have h := degree_add_overlap_add_residual_le G hT huv 0 hnonred
  have hd : deg G u (G.col u v) = 14 := (attached_exact_degrees G hred hord u).2 _ hnonred
  have hp : deg G v 0 = 15 := (attached_exact_degrees G hred hord v).1
  rw [deg_eq_card_nbrs] at hp
  omega

/-- In the exact balanced red profile, no nonred edge has fourteen common red
neighbours.  This is the attached encoder's red=0 convention, with an arbitrary
nonred edge colour, obtained by explicit colour transport of PBRoot. -/
theorem no_codegree_fourteen_balanced
    (G : EdgeCol (Fin 58) 4) (hT : TriangleFree G)
    {u v : Fin 58} (huv : u ≠ v) (hnonred : G.col u v ≠ 0)
    (hcodeg : (univ.filter (fun x : Fin 58 =>
      x ≠ u ∧ x ≠ v ∧ G.col u x = 0 ∧ G.col v x = 0)).card = 14)
    (hred : ∀ x, deg G x 0 ≤ 15)
    (hred15 : ∀ x, deg G x 0 = 15)
    (hord : ∀ x c, c ≠ 0 → deg G x c ≤ 14) : False := by
  let d : Fin 4 := G.col u v
  let p : Equiv.Perm (Fin 4) := nonredPalette d
  let H : EdgeCol (Fin 58) 4 := recolour G p
  have hd : d ≠ 0 := hnonred
  have hpd : p d = 0 := nonredPalette_d hd
  have hp0 : p 0 = 3 := nonredPalette_0 hd
  have hblue : H.col u v = 0 := by
    change p (G.col u v) = 0
    exact hpd
  have hHt : TriangleFree H := by
    intro i j l hij hjl hil hmono
    apply hT i j l hij hjl hil
    exact ⟨p.injective hmono.1, p.injective hmono.2⟩
  have hred_iff (a x : Fin 58) : H.col a x = 3 ↔ G.col a x = 0 := by
    change p (G.col a x) = 3 ↔ G.col a x = 0
    rw [← hp0]
    exact p.injective.eq_iff
  have hcodegH : (univ.filter (fun x : Fin 58 =>
      x ≠ u ∧ x ≠ v ∧ H.col u x = 3 ∧ H.col v x = 3)).card = 14 := by
    rw [← hcodeg]
    congr 1
    ext x
    simp only [mem_filter, mem_univ, true_and]
    rw [hred_iff u x, hred_iff v x]
  have hredH : ∀ x, deg H x 3 ≤ 16 := by
    intro x
    have heq : deg H x 3 = deg G x 0 := by
      rw [← hp0]
      exact deg_recolour G p x 0
    have hr := hred x
    omega
  have hred15H : 15 ≤ deg H v 3 := by
    have heq : deg H v 3 = deg G v 0 := by
      rw [← hp0]
      exact deg_recolour G p v 0
    have hr := hred15 v
    omega
  have hordH : ∀ x c, c ≠ 3 → deg H x c ≤ 14 := by
    intro x c hc
    have hc0 : p.symm c ≠ 0 := by
      intro hz
      apply hc
      calc
        c = p (p.symm c) := (p.apply_symm_apply c).symm
        _ = p 0 := congrArg p hz
        _ = 3 := hp0
    have heq : deg H x c = deg G x (p.symm c) := by
      calc
        deg H x c = deg H x (p (p.symm c)) := by rw [p.apply_symm_apply]
        _ = deg G x (p.symm c) := deg_recolour G p x (p.symm c)
    rw [heq]
    exact hord x (p.symm c) hc0
  have h := pb_root_blue_degree H hHt huv hblue hcodegH hredH hordH hred15H
  have heq : deg H u 3 = deg G u 0 := by
    rw [← hp0]
    exact deg_recolour G p u 0
  have hu16 : deg G u 0 = 16 := by
    rw [← heq]
    exact h.2
  have hu15 := hred u
  omega

/-- Cap-only form matching pb58c.base: no separate equality premise remains. -/
theorem no_codegree_fourteen_of_attached_caps
    (G : EdgeCol (Fin 58) 4) (hT : TriangleFree G)
    {u v : Fin 58} (huv : u ≠ v) (hnonred : G.col u v ≠ 0)
    (hcodeg : (univ.filter (fun x : Fin 58 =>
      x ≠ u ∧ x ≠ v ∧ G.col u x = 0 ∧ G.col v x = 0)).card = 14)
    (hred : ∀ x, deg G x 0 ≤ 15)
    (hord : ∀ x c, c ≠ 0 → deg G x c ≤ 14) : False := by
  exact no_codegree_fourteen_balanced G hT huv hnonred hcodeg hred
    (fun x => (attached_exact_degrees G hred hord x).1) hord

#print axioms degree_sum_57
#print axioms attached_exact_degrees
#print axioms nonred_edge_red_codegree_le_twelve_attached
#print axioms no_codegree_fourteen_balanced
#print axioms no_codegree_fourteen_of_attached_caps

end K58
