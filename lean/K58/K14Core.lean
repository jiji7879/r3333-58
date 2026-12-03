/-
K14 finite core (swarm smx6q0vta, member m2).

This file isolates and *proves* the finite combinatorial core left open after the
compiled structural reduction of swarm smx6oh1f4 (m1, `K58.k14_structure_core`).

Setting.  Let `chi` be a triangle-free 3-colouring of the pairs of a 14-point
set.  Let `u ≠ v` and suppose `P` is a five-point set of common neighbours of
`u` and `v` in colour `0`.  Then `chi u v = c` for some `c ≠ 0`; let `d` be the
third colour.  m1's compiled theorem says the seven remaining points split as

  `A`  = two points with `chi u · = c`, `chi v · = d`,
  `B1` = two points with `chi u · = d`, `chi v · = c`,
  `B2` = three points with `chi u · = chi v · = d`,

`A` and `B1` are colour-`0` cliques and `B2` has no colour-`d` edge.  Since the
colour-`d` neighbourhoods of `u` and `v` are `B1 ∪ B2` and `A ∪ B2`, both of size
five, the five-point `d`-independent set lemma makes each of them a colour-`0`
five-cycle together with a colour-`c` five-cycle.  With labels
`a1 a2` for `A`, `b1 b2` for `B1`, `y1 y2 y3` for `B2` (indices `0…6`) the
residual colouring is forced to be

  colour `0`: `a1a2 b1b2 y1y2 y2y3 a2y1 y3a1 b2y1 y3b1`
  colour `c`: `y1y3 y1a1 y2a1 y2a2 y3a2 b1y1 b1y2 b2y2 b2y3`
  colour `d`: `a1b1 a2b2`
  undetermined (hence in `{0,d}` because no edge to `y2` is colour `c`):
  `a1b2 a2b1`

and on `P = Fin 5` the colour-`c` edges form the five-cycle `01 12 23 34 40`
and the colour-`d` edges the complementary five-cycle `02 13 24 30 41`.

The only remaining question is whether the seven residual points can be
*attached* to the five points of `P`.  Write `C p x` for the colour of the pair
`(x, P p)`.  Then `C` must satisfy

* for every residual edge `xy` of colour `k`: no `p` has `C p x = C p y = k`,
* for every colour-`c` edge `p q` of `P`: no `x` has `C p x = C q x = c`,
* for every colour-`d` edge `p q` of `P`: no `x` has `C p x = C q x = d`,
* every point of `P` has two neighbours of each colour inside `P`, hence at most
  three attachment points of any one colour: each column uses each colour at
  most three times.

This file proves, by a complete and kernel-checked five-column search with a
proved soundness lemma, that no such `C` exists, for each of the four choices of
the two undetermined edges.  So the residual configuration is impossible, and
the K14 bound follows once the structural reduction above is derived from the
colouring hypotheses (m1 supplies the `2,2,3` split; the five-cycle refinement of
`N_d(u)`, `N_d(v)` is the remaining bookkeeping).

No `native_decide`, no `sorry`, no new axioms.
-/
import Mathlib

namespace K14Core

/-- The seven residual vertices, as functions to the three colours. -/
abbrev Col := Fin 7 → Fin 3

/-! ### Boolean list helpers (self-contained) -/

def lany : List α → (α → Bool) → Bool
  | [], _ => false
  | a :: t, p => p a || lany t p

def lall : List α → (α → Bool) → Bool
  | [], _ => true
  | a :: t, p => p a && lall t p

theorem lany_eq_false (l : List α) (p : α → Bool) :
    (lany l p = false) ↔ ∀ x ∈ l, p x = false := by
  induction l with
  | nil => simp [lany]
  | cons a t ih =>
      simp only [lany, Bool.or_eq_false_iff, ih, List.mem_cons]
      constructor
      · rintro ⟨ha, ht⟩ x (rfl | hx)
        · exact ha
        · exact ht x hx
      · intro h
        exact ⟨h a (Or.inl rfl), fun x hx => h x (Or.inr hx)⟩

theorem lall_eq_true (l : List α) (p : α → Bool) :
    (lall l p = true) ↔ ∀ x ∈ l, p x = true := by
  induction l with
  | nil => simp [lall]
  | cons a t ih =>
      simp only [lall, Bool.and_eq_true, ih, List.mem_cons]
      constructor
      · rintro ⟨ha, ht⟩ x (rfl | hx)
        · exact ha
        · exact ht x hx
      · intro h
        exact ⟨h a (Or.inl rfl), fun x hx => h x (Or.inr hx)⟩

/-- The seven residual vertices, as a list. -/
def vs : List (Fin 7) := [0, 1, 2, 3, 4, 5, 6]

/-- The three colours, as a list. -/
def fs3 : List (Fin 3) := [0, 1, 2]

/-- Number of vertices of a column carrying a given colour. -/
def ccount (c : Col) (k : Fin 3) : Nat := vs.countP (fun x => c x == k)

/-! ### The skeleton on the seven residual vertices -/

def mkCol (a b c d e f g : Fin 3) : Col := ![a, b, c, d, e, f, g]

/-- All colourings of the seven residual vertices. -/
def allCols : List Col :=
  fs3.flatMap fun a =>
  fs3.flatMap fun b =>
  fs3.flatMap fun c =>
  fs3.flatMap fun d =>
  fs3.flatMap fun e =>
  fs3.flatMap fun f =>
  fs3.map fun g => mkCol a b c d e f g

/-- colour-`0` edges of the skeleton -/
def e0s : List (Fin 7 × Fin 7) :=
  [(0, 1), (2, 3), (4, 5), (5, 6), (1, 4), (6, 0), (3, 4), (6, 2)]

/-- colour-`c` (= `2`) edges of the skeleton -/
def e2s : List (Fin 7 × Fin 7) :=
  [(4, 6), (4, 0), (5, 0), (5, 1), (6, 1), (2, 4), (2, 5), (3, 5), (3, 6)]

/-- colour-`d` (= `1`) edges of the skeleton, apart from the two undetermined ones -/
def e1s : List (Fin 7 × Fin 7) :=
  [(0, 2), (1, 3)]

def ue0 : Fin 7 × Fin 7 := (0, 3)
def ue1 : Fin 7 × Fin 7 := (1, 2)

/-- `colOK e0 e1 c`: the colouring `c` of the seven residual vertices respects
the skeleton, and each colour occurs at most three times (the degree cap at the
point of `P` that this column describes). -/
def colOK (e0 e1 : Fin 3) (c : Col) : Bool :=
  lall e0s (fun p => !(c p.1 == 0 && c p.2 == 0)) &&
  lall e2s (fun p => !(c p.1 == 2 && c p.2 == 2)) &&
  lall e1s (fun p => !(c p.1 == 1 && c p.2 == 1)) &&
  (!(c ue0.1 == e0 && c ue0.2 == e0)) &&
  (!(c ue1.1 == e1 && c ue1.2 == e1)) &&
  (ccount c 0 <= 3) && (ccount c 1 <= 3) && (ccount c 2 <= 3)

/-- Adjacency of two points of `P` in colour `c`. -/
def cAdj (i j : Fin 5) : Bool := ((i - j).val == 1) || ((i - j).val == 4)

/-- Adjacency of two points of `P` in colour `d`. -/
def dAdj (i j : Fin 5) : Bool := ((i - j).val == 2) || ((i - j).val == 3)

/-- Compatibility of two columns of the attachment matrix: no residual vertex
sees colour `c` in two `c`-adjacent columns, and no residual vertex sees colour
`d` in two `d`-adjacent columns. -/
def compat (i j : Fin 5) (u v : Col) : Bool :=
  (!(cAdj i j) || lall vs (fun x => !(u x == 2 && v x == 2))) &&
  (!(dAdj i j) || lall vs (fun x => !(u x == 1 && v x == 1)))

/-- All colourings of the residual vertices compatible with the skeleton. -/
def allowed (e0 e1 : Fin 3) : List Col :=
  allCols.filter (fun c => colOK e0 e1 c)

/-- Domains after the first chosen column (position `0`): for every position `j`
the admissible columns are those compatible with it. -/
def F1 (e0 e1 : Fin 3) (c0 : Col) : Fin 5 → List Col :=
  fun j => (allowed e0 e1).filter (fun c => compat 0 j c0 c)

/-- Domains after the columns at positions `0` and `2` are chosen. -/
def F2 (e0 e1 : Fin 3) (c0 c2 : Col) : Fin 5 → List Col :=
  fun j => (F1 e0 e1 c0 j).filter (fun c => compat 2 j c2 c)

/-- Domains after the columns at positions `0`, `2`, `3` are chosen. -/
def F3 (e0 e1 : Fin 3) (c0 c2 c3 : Col) : Fin 5 → List Col :=
  fun j => (F2 e0 e1 c0 c2 j).filter (fun c => compat 3 j c3 c)

/-- Domains after the columns at positions `0`, `2`, `3`, `1` are chosen. -/
def F4 (e0 e1 : Fin 3) (c0 c2 c3 c1 : Col) : Fin 5 → List Col :=
  fun j => (F3 e0 e1 c0 c2 c3 j).filter (fun c => compat 1 j c1 c)

/-- Complete five-column search with forward filtering, positions visited in the
order `0, 2, 3, 1, 4`. -/
def search (e0 e1 : Fin 3) : Bool :=
  lany (allowed e0 e1) fun c0 =>
  lany (F1 e0 e1 c0 2) fun c2 =>
  lany (F2 e0 e1 c0 c2 3) fun c3 =>
  lany (F3 e0 e1 c0 c2 c3 1) fun c1 =>
  lany (F4 e0 e1 c0 c2 c3 c1 4) fun _ => true

/-- **Soundness of the search.**  If the search returns `false`, then no
attachment matrix satisfies the constraints. -/
theorem search_sound (e0 e1 : Fin 3) (C : Fin 5 → Col)
    (hD : ∀ p, C p ∈ allowed e0 e1)
    (hcomp : ∀ i j, i ≠ j → compat i j (C i) (C j) = true)
    (h : search e0 e1 = false) : False := by
  rw [search] at h
  rw [lany_eq_false] at h
  have h0 := h (C 0) (hD 0)
  rw [lany_eq_false] at h0
  -- position 2
  have mc2 : C 2 ∈ F1 e0 e1 (C 0) 2 := by
    rw [F1, List.mem_filter]; exact ⟨hD 2, hcomp 0 2 (by decide)⟩
  have h2 := h0 (C 2) mc2
  rw [lany_eq_false] at h2
  -- position 3
  have mc3a : C 3 ∈ F1 e0 e1 (C 0) 3 := by
    rw [F1, List.mem_filter]; exact ⟨hD 3, hcomp 0 3 (by decide)⟩
  have mc3 : C 3 ∈ F2 e0 e1 (C 0) (C 2) 3 := by
    rw [F2, List.mem_filter]; exact ⟨mc3a, hcomp 2 3 (by decide)⟩
  have h3 := h2 (C 3) mc3
  rw [lany_eq_false] at h3
  -- position 1
  have mc1a : C 1 ∈ F1 e0 e1 (C 0) 1 := by
    rw [F1, List.mem_filter]; exact ⟨hD 1, hcomp 0 1 (by decide)⟩
  have mc1b : C 1 ∈ F2 e0 e1 (C 0) (C 2) 1 := by
    rw [F2, List.mem_filter]; exact ⟨mc1a, hcomp 2 1 (by decide)⟩
  have mc1 : C 1 ∈ F3 e0 e1 (C 0) (C 2) (C 3) 1 := by
    rw [F3, List.mem_filter]; exact ⟨mc1b, hcomp 3 1 (by decide)⟩
  have h1 := h3 (C 1) mc1
  rw [lany_eq_false] at h1
  -- position 4
  have md4a : C 4 ∈ F1 e0 e1 (C 0) 4 := by
    rw [F1, List.mem_filter]; exact ⟨hD 4, hcomp 0 4 (by decide)⟩
  have md4b : C 4 ∈ F2 e0 e1 (C 0) (C 2) 4 := by
    rw [F2, List.mem_filter]; exact ⟨md4a, hcomp 2 4 (by decide)⟩
  have md4c : C 4 ∈ F3 e0 e1 (C 0) (C 2) (C 3) 4 := by
    rw [F3, List.mem_filter]; exact ⟨md4b, hcomp 3 4 (by decide)⟩
  have md4 : C 4 ∈ F4 e0 e1 (C 0) (C 2) (C 3) (C 1) 4 := by
    rw [F4, List.mem_filter]; exact ⟨md4c, hcomp 1 4 (by decide)⟩
  exact absurd (h1 (C 4) md4) (by decide)

set_option maxRecDepth 3000 in
set_option maxHeartbeats 40000000 in
/-- **The finite core.**  For each of the four choices of the two undetermined
skeleton edges there is no attachment of the seven residual vertices to the five
points of `P`. -/
theorem core (e0 e1 : Fin 3) (h0 : e0 = 0 ∨ e0 = 1) (h1 : e1 = 0 ∨ e1 = 1) :
    ¬ ∃ C : Fin 5 → Col,
      (∀ p, C p ∈ allowed e0 e1) ∧ (∀ i j, i ≠ j → compat i j (C i) (C j) = true) := by
  rintro ⟨C, hD, hcomp⟩
  have hs : search e0 e1 = false := by
    rcases h0 with rfl | rfl <;> rcases h1 with rfl | rfl <;> decide
  exact search_sound e0 e1 C hD hcomp hs

#print axioms K14Core.core

end K14Core
