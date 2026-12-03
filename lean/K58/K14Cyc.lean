import Mathlib
import K58.K14Structure

/-!
Colour-permutation transport of `five_set_cycle`, giving the `C5 + C5` structure
of five-point sets that are independent in a colour other than `0`.
-/

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- The colour cycle `d ↦ 0 ↦ c ↦ d`. -/
def ccyc (c d : Fin 3) : Fin 3 → Fin 3 := fun x => if x = d then 0 else if x = 0 then c else d

theorem ccyc_zero {c d : Fin 3} (hd0 : d ≠ 0) : ccyc c d 0 = c := by
  unfold ccyc; rw [if_neg (Ne.symm hd0), if_pos rfl]

theorem ccyc_c {c d : Fin 3} (hc0 : c ≠ 0) (hcd : c ≠ d) : ccyc c d c = d := by
  unfold ccyc; rw [if_neg hcd, if_neg hc0]

theorem ccyc_d {c d : Fin 3} : ccyc c d d = 0 := by
  unfold ccyc; rw [if_pos rfl]

theorem ccyc_eq_zero {c d : Fin 3} (hc0 : c ≠ 0) (hd0 : d ≠ 0) (hcd : c ≠ d) {x : Fin 3} :
    ccyc c d x = 0 ↔ x = d := by
  rcases x with ⟨n, hn⟩; rcases c with ⟨m, hm⟩; rcases d with ⟨p, hp⟩
  interval_cases n <;> interval_cases m <;> interval_cases p <;> simp_all [ccyc]

theorem ccyc_eq_c {c d : Fin 3} (hc0 : c ≠ 0) (hd0 : d ≠ 0) (hcd : c ≠ d) {x : Fin 3} :
    ccyc c d x = c ↔ x = 0 := by
  rcases x with ⟨n, hn⟩; rcases c with ⟨m, hm⟩; rcases d with ⟨p, hp⟩
  interval_cases n <;> interval_cases m <;> interval_cases p <;> simp_all [ccyc]

theorem ccyc_eq_d {c d : Fin 3} (hc0 : c ≠ 0) (hd0 : d ≠ 0) (hcd : c ≠ d) {x : Fin 3} :
    ccyc c d x = d ↔ x = c := by
  rcases x with ⟨n, hn⟩; rcases c with ⟨m, hm⟩; rcases d with ⟨p, hp⟩
  interval_cases n <;> interval_cases m <;> interval_cases p <;> simp_all [ccyc]

theorem ccyc_inj {c d : Fin 3} (hc0 : c ≠ 0) (hd0 : d ≠ 0) (hcd : c ≠ d) :
    Function.Injective (ccyc c d) := by
  intro x y h
  rcases x with ⟨n, hn⟩; rcases y with ⟨k, hk⟩
  rcases c with ⟨m, hm⟩; rcases d with ⟨p, hp⟩
  interval_cases n <;> interval_cases k <;> interval_cases m <;> interval_cases p <;> simp_all [ccyc] <;> rfl

/-- Recolouring of an edge colouring along `ccyc c d`. -/
def permCol {c d : Fin 3} (G : EdgeCol V 3) : EdgeCol V 3 where
  col i j := ccyc c d (G.col i j)
  symm i j := by rw [G.symm i j]

theorem permCol_triangleFree {c d : Fin 3} (G : EdgeCol V 3) (hG : TriangleFree G)
    (hc0 : c ≠ 0) (hd0 : d ≠ 0) (hcd : c ≠ d) :
    TriangleFree (permCol (c := c) (d := d) G) := by
  intro i j l hij hjl hil hmono
  have e1 : G.col i j = G.col i l := ccyc_inj hc0 hd0 hcd hmono.1
  have e2 : G.col i l = G.col j l := ccyc_inj hc0 hd0 hcd hmono.2
  exact hG i j l hij hjl hil ⟨e1, e2⟩

/-- **`five_set_cycle` with a general forbidden colour.**  A five-point set with no
colour-`d` edge is two complementary five-cycles in colours `0` and `c`. -/
theorem five_set_cycle_at (G : EdgeCol V 3) (hG : TriangleFree G) {P : Finset V}
    (hP : P.card = 5) {c d : Fin 3} (hc0 : c ≠ 0) (hd0 : d ≠ 0) (hcd : c ≠ d)
    (htri : ∀ x : Fin 3, x = 0 ∨ x = c ∨ x = d)
    (hind : ∀ p ∈ P, ∀ q ∈ P, p ≠ q → G.col p q ≠ d) :
    ∀ p ∈ P,
      (P.filter (fun q => q ≠ p ∧ G.col p q = 0)).card = 2 ∧
      (P.filter (fun q => q ≠ p ∧ G.col p q = c)).card = 2 := by
  have h' : ∀ p ∈ P, ∀ q ∈ P, p ≠ q → (permCol (c := c) (d := d) G).col p q ≠ 0 := by
    intro p hp q hq hne
    have h1 := hind p hp q hq hne
    simpa [permCol, ccyc_eq_zero hc0 hd0 hcd] using h1
  have hmain := five_set_cycle (permCol (c := c) (d := d) G)
    (permCol_triangleFree G hG hc0 hd0 hcd) hP h' (c := c) (d := d) hcd htri
  intro p hp
  have hp' := hmain p hp
  have e0 : (P.filter (fun q => q ≠ p ∧ (permCol (c := c) (d := d) G).col p q = c))
      = (P.filter (fun q => q ≠ p ∧ G.col p q = 0)) := by
    apply Finset.filter_congr
    intro q _
    simp only [permCol, ccyc_eq_c hc0 hd0 hcd]
  have e1 : (P.filter (fun q => q ≠ p ∧ (permCol (c := c) (d := d) G).col p q = d))
      = (P.filter (fun q => q ≠ p ∧ G.col p q = c)) := by
    apply Finset.filter_congr
    intro q _
    simp only [permCol, ccyc_eq_d hc0 hd0 hcd]
  rw [e0] at hp'
  rw [e1] at hp'
  exact hp'

end K58

#print axioms K58.five_set_cycle_at
