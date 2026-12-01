/-
K58: support transport at the hard1300 root profile (15-vertex root arm).

The production transport theorem `K58.SupportTransport.support_mask_mem` needs
`er : ↥(arm G r 0) ≃ Fin 16`, i.e. a *sixteen*-element pinned root arm, and the
hard1300 cohort root has arms `15,15,15,12`.  This file removes that mismatch:
the same argument with the root arm pinned to `template 15 true` (the `T`
template of order 15, which is exactly the order-15 pinning carried by the
hard1300 parent units) yields an explicit 83-entry catalogue, namely the
restriction of the production 112-entry list `K58.TargetSuffix.targetSupports`
to the first 15 coordinates.

Everything is proved from the same hypotheses as the production theorem; the
finite part (83 entries, P4/C5 completeness) is kernel checked by `decide`.
-/
import K58.Support
import K58.CNF

set_option autoImplicit false
namespace K58.SupportTransport15
open K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- The 83 masks for a 15-vertex root arm pinned to the `T` template: 72
four-element and 11 five-element support sets. -/
def supports15 : List (List Nat) := [
  [0, 2, 4, 6],
  [0, 2, 4, 7],
  [0, 2, 4, 9],
  [0, 2, 5, 6],
  [0, 2, 5, 7],
  [0, 2, 5, 11],
  [0, 2, 6, 11],
  [0, 2, 7, 9],
  [0, 3, 4, 6],
  [0, 3, 4, 13],
  [0, 3, 5, 7],
  [0, 3, 5, 14],
  [0, 3, 6, 13],
  [0, 3, 7, 14],
  [0, 4, 6, 13],
  [0, 4, 7, 9],
  [0, 5, 6, 11],
  [0, 5, 7, 14],
  [0, 5, 11, 14],
  [0, 6, 11, 13],
  [0, 9, 11, 13],
  [0, 9, 11, 14],
  [0, 9, 13, 14],
  [0, 11, 13, 14],
  [1, 2, 4, 6],
  [1, 2, 5, 7],
  [1, 2, 5, 12],
  [1, 2, 7, 12],
  [1, 3, 4, 6],
  [1, 3, 4, 7],
  [1, 3, 4, 10],
  [1, 3, 5, 6],
  [1, 3, 5, 7],
  [1, 3, 5, 8],
  [1, 3, 6, 8],
  [1, 3, 7, 10],
  [1, 4, 7, 10],
  [1, 5, 6, 8],
  [1, 5, 7, 12],
  [1, 7, 10, 12],
  [1, 8, 10, 12],
  [2, 4, 7, 9],
  [2, 5, 6, 11],
  [2, 5, 7, 12],
  [2, 7, 9, 12],
  [2, 9, 11, 12],
  [3, 4, 6, 13],
  [3, 4, 7, 10],
  [3, 5, 6, 8],
  [3, 5, 7, 14],
  [3, 5, 8, 14],
  [3, 6, 8, 13],
  [3, 8, 10, 13],
  [3, 8, 10, 14],
  [3, 8, 13, 14],
  [3, 10, 13, 14],
  [4, 9, 10, 13],
  [5, 8, 11, 12],
  [5, 8, 11, 14],
  [5, 8, 12, 14],
  [5, 11, 12, 14],
  [6, 8, 11, 13],
  [7, 9, 10, 12],
  [7, 9, 10, 14],
  [7, 9, 12, 14],
  [7, 10, 12, 14],
  [8, 10, 12, 14],
  [8, 10, 13, 14],
  [8, 11, 12, 14],
  [9, 10, 12, 14],
  [9, 11, 12, 14],
  [9, 11, 13, 14],
  [0, 2, 4, 7, 9],
  [0, 2, 5, 6, 11],
  [0, 3, 4, 6, 13],
  [0, 3, 5, 7, 14],
  [0, 9, 11, 13, 14],
  [1, 2, 5, 7, 12],
  [1, 3, 4, 7, 10],
  [1, 3, 5, 6, 8],
  [3, 8, 10, 13, 14],
  [5, 8, 11, 12, 14],
  [7, 9, 10, 12, 14]]

/-- The named mask of entry `i`: the set of 15 positions it lists. -/
def patternNat (i : Nat) : Finset (Fin 15) :=
  Finset.univ.filter fun j => (supports15.getD i []).contains j.val

/-- Membership bit for one catalogue support. -/
def supportBit (supports : List (List Nat)) {k : Nat} (i : Fin k) (j : Nat) : Bool :=
  (supports.getD i.val []).contains j

/-- `S` is one of the 83 masks. -/
def inCatalogue (S : Finset (Fin 15)) : Bool :=
  (List.finRange 83).any fun i => decide (patternNat i = S)

/-- No internal edge of local colour 0 (= physical colour 1, the marked colour):
two colour-1 neighbours of the sender would close a monochromatic triangle. -/
def indep0 (S : Finset (Fin 15)) : Prop :=
  ∀ a ∈ S, ∀ b ∈ S, a ≠ b → (template 15 true).col a b ≠ 0

instance (S : Finset (Fin 15)) : Decidable (indep0 S) := by unfold indep0; infer_instance

/-! ### Facts about the emitted list itself -/

theorem supports15_length : supports15.length = 83 := by decide

theorem supports15_four_count :
    (supports15.filter fun s => s.length = 4).length = 72 := by decide

theorem supports15_five_count :
    (supports15.filter fun s => s.length = 5).length = 11 := by decide

theorem supports15_nodup : supports15.Nodup := by decide

set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
/-- **Soundness of the 83-entry list**: every entry is a marked-colour
independent set of exactly four or five positions. -/
theorem catalogue_sound :
    (List.finRange 83).all (fun i =>
      decide (indep0 (patternNat i)) &&
        (decide ((patternNat i).card = 4) || decide ((patternNat i).card = 5))) = true := by
  decide +kernel

theorem patternNat_indep (i : Fin 83) : indep0 (patternNat i.val) := by
  have h := List.all_eq_true.mp catalogue_sound i (List.mem_finRange _)
  rw [Bool.and_eq_true] at h
  exact of_decide_eq_true h.1

theorem patternNat_card (i : Fin 83) :
    (patternNat i.val).card = 4 ∨ (patternNat i.val).card = 5 := by
  have h := List.all_eq_true.mp catalogue_sound i (List.mem_finRange _)
  rcases Bool.or_eq_true .. ▸ (Bool.and_eq_true .. ▸ h).2 with h4 | h5
  · exact Or.inl (of_decide_eq_true h4)
  · exact Or.inr (of_decide_eq_true h5)

/-! ### Exact completeness at order 15 -/

set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
/-- **P4 completeness at order 15.**  Any four positions of the `T` template of
order 15 whose six mutual colours are those of a colour-1 path `a-b-d-e` with
the three diagonals in colour 2 form one of the 83 emitted four-element masks. -/
theorem p4_complete : ∀ (a b d e : Fin 15),
    (template 15 true).col a b = 1 → (template 15 true).col b d = 1 →
    (template 15 true).col d e = 1 → (template 15 true).col a d = 2 →
    (template 15 true).col a e = 2 → (template 15 true).col b e = 2 →
    inCatalogue {a, b, d, e} = true := by
  decide +kernel

set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
/-- The 15-position check behind five-set completeness: every five-element subset
of the 15 root coordinates that is independent in the marked colour is one of the
11 emitted five-element masks. -/
theorem c5_check :
    ((List.finRange 15).sublistsLen 5).all
      (fun l => !(decide (indep0 l.toFinset)) || inCatalogue l.toFinset) = true := by
  decide +kernel

/-- **C5 completeness at order 15.** -/
theorem c5_complete (S : Finset (Fin 15)) (hcard : S.card = 5) (hind : indep0 S) :
    inCatalogue S = true := by
  let l := (List.finRange 15).filter fun v => decide (v ∈ S)
  have hnd : l.Nodup := (List.nodup_finRange 15).filter _
  have htof : l.toFinset = S := by
    ext v
    simp [l]
  have hlen : l.length = 5 := by
    rw [← List.toFinset_card_of_nodup hnd, htof, hcard]
  have hmem : l ∈ (List.finRange 15).sublistsLen 5 :=
    List.mem_sublistsLen.mpr ⟨List.filter_sublist, hlen⟩
  have hh := List.all_eq_true.mp c5_check l hmem
  have hcond : (decide (indep0 l.toFinset)) = true := by
    rw [htof]; simp [hind]
  rw [hcond] at hh
  simp only [Bool.not_true, Bool.false_or] at hh
  rwa [htof] at hh

theorem succAbove_one_zero : (1 : Fin 4).succAbove (0 : Fin 3) = 0 := by decide
theorem succAbove_one_one : (1 : Fin 4).succAbove (1 : Fin 3) = 2 := by decide
theorem succAbove_zero_two : (0 : Fin 4).succAbove (2 : Fin 3) = 3 := by decide

/-- Root-coordinate map from physical vertices in the root's arm 0. -/
noncomputable def rootCoord (G : EdgeCol V 4) (r : V) (er : ↥(arm G r 0) ≃ Fin 15)
    (v : V) : Fin 15 := if h : v ∈ arm G r 0 then er ⟨v, h⟩ else 0

theorem rootCoord_of_mem (G : EdgeCol V 4) (r : V) (er : ↥(arm G r 0) ≃ Fin 15)
    {v : V} (h : v ∈ arm G r 0) : rootCoord G r er v = er ⟨v, h⟩ := by
  simp [rootCoord, h]

/-- The mask set in root coordinates. -/
noncomputable def rootMask (G : EdgeCol V 4) (r : V) (er : ↥(arm G r 0) ≃ Fin 15)
    (S : Finset V) : Finset (Fin 15) := S.image (rootCoord G r er)

/-- Local colour transfer through the root pinning: physical colour
`0.succAbove d` is local colour `d`. -/
theorem local_colour (G : EdgeCol V 4) (r : V) (er : ↥(arm G r 0) ≃ Fin 15)
    (hroot : ∀ x y : ↥(arm G r 0), x ≠ y →
      G.col x.val y.val = (0 : Fin 4).succAbove ((template 15 true).col (er x) (er y)))
    {x y : V} (hx : x ∈ arm G r 0) (hy : y ∈ arm G r 0) (hxy : x ≠ y) (d : Fin 3) :
    (G.col x y = (0 : Fin 4).succAbove d) ↔ (template 15 true).col (er ⟨x, hx⟩) (er ⟨y, hy⟩) = d := by
  have hne : (⟨x, hx⟩ : ↥(arm G r 0)) ≠ ⟨y, hy⟩ := fun h => hxy (congrArg Subtype.val h)
  rw [hroot ⟨x, hx⟩ ⟨y, hy⟩ hne]
  exact (Fin.succAbove_right_injective (p := (0 : Fin 4))).eq_iff

theorem decide_congr_iff {p q : Prop} [Decidable p] [Decidable q] (h : p ↔ q) :
    decide p = decide q := by
  by_cases hp : p
  · have hq : q := h.mp hp
    simp [hp, hq]
  · have hq : ¬ q := fun hq => hp (h.mpr hq)
    simp [hp, hq]


/-- **The transport theorem.**  In a triangle-free four-colouring `G` with
`sender x = q` and `root r`, `G.col q r = 1`, the sender's colour-1 arm pinned to
a critical template (`PinnedArm G q 1 n t`, `n = 15 ∨ n = 16`) and the root's
arm 0 pinned to `T16` in the emitted coordinates `er`, the emitted support mask
is a catalogue entry. -/
theorem support_mask_mem (G : EdgeCol V 4) (hG : TriangleFree G) (q r : V)
    (hqr_ne : q ≠ r) (hqr : G.col q r = 1) {n : ℕ} {t : Bool} (hn : n = 15 ∨ n = 16)
    (hsender : PinnedArm G q 1 n t) (er : ↥(arm G r 0) ≃ Fin 15)
    (hroot : ∀ x y : ↥(arm G r 0), x ≠ y →
      G.col x.val y.val = (0 : Fin 4).succAbove ((template 15 true).col (er x) (er y))) :
    ∃ i : Fin 83, ∀ j : Fin 15,
      (decide (G.col q (er.symm j).val = 1)) = supportBit supports15 i j := by
  -- the root lies in the sender's arm 1
  have hr_mem : r ∈ arm G q 1 :=
    Finset.mem_filter.mpr ⟨Finset.mem_univ _, hqr_ne.symm, hqr⟩
  -- the physical support shape at the sender: a colour-2 P4 or C5
  have hshape : SupportShape G (fun x => x ∈ arm G q 1 ∩ arm G r 0) 2 := by
    have h := pinned_support_shape G q r 1 hn hsender hr_mem (0 : Fin 3) (1 : Fin 3)
      (by decide)
    simpa [Finset.mem_inter, succAbove_one_zero, succAbove_one_one] using h
  obtain ⟨m, hm, f, hf, hedge⟩ := hshape
  -- the support is exactly the range of `f`
  have hSord : arm G q 1 ∩ arm G r 0 = Finset.univ.image f := by
    ext x
    simp only [Finset.mem_inter, Finset.mem_image, Finset.mem_univ, true_and]
    exact (Finset.mem_inter).symm.trans (hf x)
  set S : Finset V := Finset.univ.image f with hSdef
  have hf_inj : Function.Injective f := f.injective
  have hS_iff : ∀ v : V, v ∈ S ↔ (v ∈ arm G q 1 ∧ v ∈ arm G r 0) := by
    intro v
    have h := congrArg (fun s : Finset V => v ∈ s) hSord
    exact Iff.trans (Iff.of_eq h.symm) Finset.mem_inter
  have hS_card : S.card = m := by
    rw [hSdef, Finset.card_image_of_injective _ hf_inj, Finset.card_univ,
      Fintype.card_fin]
  -- membership facts for the four/five template positions
  have hmemS : ∀ i : Fin m, f i ∈ S := fun i =>
    Finset.mem_image.mpr ⟨i, Finset.mem_univ _, rfl⟩
  have hmemArm : ∀ i : Fin m, f i ∈ arm G q 1 ∩ arm G r 0 := by
    intro i; rw [hSord]; exact hmemS i
  have hqcol : ∀ i : Fin m, G.col q (f i) = 1 := fun i =>
    (Finset.mem_filter.mp (Finset.mem_inter.mp (hmemArm i)).1).2.2
  have hqne : ∀ i : Fin m, q ≠ f i := fun i =>
    ((Finset.mem_filter.mp (Finset.mem_inter.mp (hmemArm i)).1).2.1).symm
  have hrcol : ∀ i : Fin m, G.col r (f i) = 0 := fun i =>
    ((Finset.mem_filter.mp (Finset.mem_inter.mp (hmemArm i)).2).2).2
  have hrne : ∀ i : Fin m, r ≠ f i := fun i =>
    ((Finset.mem_filter.mp (Finset.mem_inter.mp (hmemArm i)).2).2.1).symm
  have hfne : ∀ i j : Fin m, i ≠ j → f i ≠ f j := fun i j hij h => hij (hf_inj h)
  -- triangle-freeness: no colour-1 and no colour-0 pair inside the support
  have hne1 : ∀ i j : Fin m, i ≠ j → G.col (f i) (f j) ≠ 1 := by
    intro i j hij hc
    exact hG q (f i) (f j) (hqne i) (hfne i j hij) (hqne j)
      ⟨by rw [hqcol i, hqcol j], by rw [hqcol j, hc]⟩
  have hne0 : ∀ i j : Fin m, i ≠ j → G.col (f i) (f j) ≠ 0 := by
    intro i j hij hc
    exact hG r (f i) (f j) (hrne i) (hfne i j hij) (hrne j)
      ⟨by rw [hrcol i, hrcol j], by rw [hrcol j, hc]⟩
  have hne1' : ∀ x ∈ S, ∀ y ∈ S, x ≠ y → G.col x y ≠ 1 := by
    intro x hx y hy hxy
    rw [hSdef] at hx hy
    obtain ⟨i, -, rfl⟩ := Finset.mem_image.mp hx
    obtain ⟨j, -, rfl⟩ := Finset.mem_image.mp hy
    exact hne1 i j (fun h => hxy (by rw [h]))
  have hne0' : ∀ x ∈ S, ∀ y ∈ S, x ≠ y → G.col x y ≠ 0 := by
    intro x hx y hy hxy
    rw [hSdef] at hx hy
    obtain ⟨i, -, rfl⟩ := Finset.mem_image.mp hx
    obtain ⟨j, -, rfl⟩ := Finset.mem_image.mp hy
    exact hne0 i j (fun h => hxy (by rw [h]))
  -- root coordinates: injective on the support, and local colours are the template's
  have hcoord_mem : ∀ v ∈ S, v ∈ arm G r 0 := fun v hv => by
    rw [← hSord] at hv
    exact (Finset.mem_inter.mp hv).2
  have hinjOn : ∀ x ∈ S, ∀ y ∈ S, rootCoord G r er x = rootCoord G r er y → x = y := by
    intro x hx y hy h
    rw [rootCoord_of_mem G r er (hcoord_mem x hx),
      rootCoord_of_mem G r er (hcoord_mem y hy)] at h
    exact congrArg Subtype.val (er.injective h)
  have hinner : ∀ x ∈ S, ∀ y ∈ S, x ≠ y →
      ((template 15 true).col (rootCoord G r er x) (rootCoord G r er y) = 0 ↔
        G.col x y = 1) := by
    intro x hx y hy hxy
    rw [rootCoord_of_mem G r er (hcoord_mem x hx),
      rootCoord_of_mem G r er (hcoord_mem y hy)]
    exact (local_colour G r er hroot (hcoord_mem x hx) (hcoord_mem y hy) hxy 0).symm
  have hshape_inner : ∀ x ∈ S, ∀ y ∈ S, x ≠ y →
      ((template 15 true).col (rootCoord G r er x) (rootCoord G r er y) = 1 ↔
        G.col x y = 2) := by
    intro x hx y hy hxy
    rw [rootCoord_of_mem G r er (hcoord_mem x hx),
      rootCoord_of_mem G r er (hcoord_mem y hy)]
    exact (local_colour G r er hroot (hcoord_mem x hx) (hcoord_mem y hy) hxy 1).symm
  have houter : ∀ x ∈ S, ∀ y ∈ S, x ≠ y →
      ((template 15 true).col (rootCoord G r er x) (rootCoord G r er y) = 2 ↔
        G.col x y = 3) := by
    intro x hx y hy hxy
    rw [rootCoord_of_mem G r er (hcoord_mem x hx),
      rootCoord_of_mem G r er (hcoord_mem y hy)]
    have := (local_colour G r er hroot (hcoord_mem x hx) (hcoord_mem y hy) hxy 2).symm
    simpa [succAbove_zero_two] using this
  -- the mask set
  set T : Finset (Fin 15) := rootMask G r er S with hT
  have hT_mem : ∀ j : Fin 15, j ∈ T ↔ (er.symm j).val ∈ S := by
    intro j
    rw [hT, rootMask, Finset.mem_image]
    constructor
    · rintro ⟨x, hx, hxj⟩
      rw [rootCoord_of_mem G r er (hcoord_mem x hx)] at hxj
      have hxs : x = (er.symm j).val := by
        have h1 : er ⟨x, hcoord_mem x hx⟩ = j := hxj
        rw [← h1]
        simp
      rw [← hxs]; exact hx
    · intro h
      refine ⟨(er.symm j).val, h, ?_⟩
      rw [rootCoord_of_mem G r er (hcoord_mem (er.symm j).val h)]
      exact (congrArg er (Subtype.ext rfl)).trans (er.apply_symm_apply j)
  have hT_card : T.card = m := by
    rw [hT, rootMask, Finset.card_image_of_injOn]
    · exact hS_card
    · intro x hx y hy h
      exact hinjOn x hx y hy h
  have hcoord_apply : ∀ j : Fin 15, rootCoord G r er (er.symm j).val = j := by
    intro j
    rw [rootCoord_of_mem G r er (er.symm j).property]
    exact (congrArg er (Subtype.ext rfl)).trans (er.apply_symm_apply j)
  -- the pointwise conclusion once `T` is a catalogue entry
  have concl : inCatalogue T = true → ∃ i : Fin 83, ∀ j : Fin 15,
      (decide (G.col q (er.symm j).val = 1)) = supportBit supports15 i j := by
    intro hcat
    obtain ⟨i, -, hi⟩ := List.any_eq_true.mp hcat
    refine ⟨i, fun j => ?_⟩
    have hpat : patternNat i.val = T := of_decide_eq_true hi
    have hjT : (j ∈ T) ↔ (supports15.getD i.val []).contains j.val = true := by
      rw [← hpat]; simp [patternNat]
    have hqj : (er.symm j).val ∈ arm G q 1 ↔ G.col q (er.symm j).val = 1 := by
      constructor
      · intro h
        exact (Finset.mem_filter.mp h).2.2
      · intro h
        refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_, h⟩
        intro hq
        have hmem : (er.symm j).val ∈ arm G r 0 := (er.symm j).property
        rw [hq] at hmem
        have h0 : G.col r q = 0 := (Finset.mem_filter.mp hmem).2.2
        rw [← G.symm q r, hqr] at h0
        exact absurd h0 (by decide)
    have hiff : (G.col q (er.symm j).val = 1) ↔ (j ∈ T) := by
      have h1 : (G.col q (er.symm j).val = 1) ↔ (er.symm j).val ∈ arm G q 1 := hqj.symm
      have h2 : (er.symm j).val ∈ arm G q 1 ↔ (er.symm j).val ∈ S := by
        refine ⟨fun h => ?_, fun h => (hS_iff (er.symm j).val).mp h |>.1⟩
        exact (hS_iff (er.symm j).val).mpr ⟨h, (er.symm j).property⟩
      exact h1.trans (h2.trans (hT_mem j).symm)
    refine Bool.eq_iff_iff.mpr ?_
    rw [decide_eq_true_eq]
    exact hiff.trans hjT
  rcases hm with rfl | rfl
  · -- four-vertex support: an ordered colour-2 P4 with colour-3 diagonals
    have hback : ∀ k : Fin 4, (er.symm (rootCoord G r er (f k))).val ∈ S := by
      intro k
      rw [rootCoord_of_mem G r er (hcoord_mem (f k) (hmemS k))]
      simpa using hmemS k
    have hT4 : T = {rootCoord G r er (f ⟨0, by decide⟩), rootCoord G r er (f ⟨1, by decide⟩),
        rootCoord G r er (f ⟨2, by decide⟩), rootCoord G r er (f ⟨3, by decide⟩)} := by
      ext j
      rw [hT_mem j]
      simp only [Finset.mem_insert, Finset.mem_singleton]
      constructor
      · intro hj
        rw [hSdef] at hj
        obtain ⟨k, -, hk⟩ := Finset.mem_image.mp hj
        have hjk : j = rootCoord G r er (f k) := by
          rw [rootCoord_of_mem G r er (hcoord_mem (f k) (hmemS k)), ← er.apply_symm_apply j]
          exact congrArg er (Subtype.ext hk).symm
        subst hjk
        fin_cases k <;> simp
      · rintro (rfl | rfl | rfl | rfl)
        exacts [hback _, hback _, hback _, hback _]
    have e01 : G.col (f ⟨0, by decide⟩) (f ⟨1, by decide⟩) = 2 := by
      have h := hedge ⟨0, by decide⟩ ⟨1, by decide⟩ (by decide)
      simpa [supportEdge] using h
    have e12 : G.col (f ⟨1, by decide⟩) (f ⟨2, by decide⟩) = 2 := by
      have h := hedge ⟨1, by decide⟩ ⟨2, by decide⟩ (by decide)
      simpa [supportEdge] using h
    have e23 : G.col (f ⟨2, by decide⟩) (f ⟨3, by decide⟩) = 2 := by
      have h := hedge ⟨2, by decide⟩ ⟨3, by decide⟩ (by decide)
      simpa [supportEdge] using h
    have d02 : G.col (f ⟨0, by decide⟩) (f ⟨2, by decide⟩) ≠ 2 := by
      have h := hedge ⟨0, by decide⟩ ⟨2, by decide⟩ (by decide)
      simpa [supportEdge] using h
    have d03 : G.col (f ⟨0, by decide⟩) (f ⟨3, by decide⟩) ≠ 2 := by
      have h := hedge ⟨0, by decide⟩ ⟨3, by decide⟩ (by decide)
      simpa [supportEdge] using h
    have d13 : G.col (f ⟨1, by decide⟩) (f ⟨3, by decide⟩) ≠ 2 := by
      have h := hedge ⟨1, by decide⟩ ⟨3, by decide⟩ (by decide)
      simpa [supportEdge] using h
    have hthree : ∀ i j : Fin 4, i ≠ j → G.col (f i) (f j) ≠ 2 → G.col (f i) (f j) = 3 := by
      intro i j hij h2
      have h0 := hne0 i j hij
      have h1 := hne1 i j hij
      have hv := (G.col (f i) (f j)).isLt
      refine Fin.ext (by
        have hz : (G.col (f i) (f j)).val ≠ 0 := fun h => h0 (Fin.ext h)
        have ho : (G.col (f i) (f j)).val ≠ 1 := fun h => h1 (Fin.ext h)
        have ht : (G.col (f i) (f j)).val ≠ 2 := fun h => h2 (Fin.ext h)
        omega)
    have eq1 : (template 15 true).col (rootCoord G r er (f ⟨0, by decide⟩))
        (rootCoord G r er (f ⟨1, by decide⟩)) = 1 :=
      (hshape_inner (f ⟨0, by decide⟩) (hmemS _) (f ⟨1, by decide⟩) (hmemS _)
        (hfne _ _ (by decide))).mpr e01
    have eq2 : (template 15 true).col (rootCoord G r er (f ⟨1, by decide⟩))
        (rootCoord G r er (f ⟨2, by decide⟩)) = 1 :=
      (hshape_inner (f ⟨1, by decide⟩) (hmemS _) (f ⟨2, by decide⟩) (hmemS _)
        (hfne _ _ (by decide))).mpr e12
    have eq3 : (template 15 true).col (rootCoord G r er (f ⟨2, by decide⟩))
        (rootCoord G r er (f ⟨3, by decide⟩)) = 1 :=
      (hshape_inner (f ⟨2, by decide⟩) (hmemS _) (f ⟨3, by decide⟩) (hmemS _)
        (hfne _ _ (by decide))).mpr e23
    have eq4 : (template 15 true).col (rootCoord G r er (f ⟨0, by decide⟩))
        (rootCoord G r er (f ⟨2, by decide⟩)) = 2 :=
      (houter (f ⟨0, by decide⟩) (hmemS _) (f ⟨2, by decide⟩) (hmemS _)
        (hfne _ _ (by decide))).mpr (hthree _ _ (by decide) d02)
    have eq5 : (template 15 true).col (rootCoord G r er (f ⟨0, by decide⟩))
        (rootCoord G r er (f ⟨3, by decide⟩)) = 2 :=
      (houter (f ⟨0, by decide⟩) (hmemS _) (f ⟨3, by decide⟩) (hmemS _)
        (hfne _ _ (by decide))).mpr (hthree _ _ (by decide) d03)
    have eq6 : (template 15 true).col (rootCoord G r er (f ⟨1, by decide⟩))
        (rootCoord G r er (f ⟨3, by decide⟩)) = 2 :=
      (houter (f ⟨1, by decide⟩) (hmemS _) (f ⟨3, by decide⟩) (hmemS _)
        (hfne _ _ (by decide))).mpr (hthree _ _ (by decide) d13)
    exact concl (by rw [hT4]; exact p4_complete _ _ _ _ eq1 eq2 eq3 eq4 eq5 eq6)
  · -- five-vertex support: the emitted five-set check needs only marked independence
    have hcard5 : T.card = 5 := by rw [hT_card]
    have hind5 : indep0 T := by
      intro a ha b hb hab hcol
      have ha' : (er.symm a).val ∈ S := (hT_mem a).mp ha
      have hb' : (er.symm b).val ∈ S := (hT_mem b).mp hb
      have hne : (er.symm a).val ≠ (er.symm b).val :=
        fun h => hab (er.symm.injective (Subtype.ext h))
      have key := hinner (er.symm a).val ha' (er.symm b).val hb' hne
      rw [hcoord_apply a, hcoord_apply b] at key
      exact hne1' _ ha' _ hb' hne (key.mp hcol)
    exact concl (c5_complete T hcard5 hind5)


/-! ### Exactness of the 83-entry list, and soundness for a `U`-pinned root -/

/-- Number of local-colour-`c` neighbours of `v` inside `S` (`T` template). -/
def localDeg (S : Finset (Fin 15)) (c : Fin 3) (v : Fin 15) : Nat :=
  (S.filter fun w => decide (w ≠ v ∧ (template 15 true).col v w = c)).card

/-- Four positions whose colour-1 degrees are `1,1,2,2`, i.e. a path. -/
def pathDegrees (S : Finset (Fin 15)) : Bool :=
  decide (S.card = 4) && decide (∀ v ∈ S, localDeg S 1 v = 1 ∨ localDeg S 1 v = 2) &&
    decide ((S.filter fun v => decide (localDeg S 1 v = 1)).card = 2)

set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
/-- **Tightness for four-element entries**: every emitted four-element mask is a
colour-1 path with colour-2 diagonals, so the list is not an over-approximation
on four-element masks. -/
theorem catalogue_pathDegrees :
    (List.finRange 83).all (fun i =>
      !(decide ((patternNat i).card = 4)) || pathDegrees (patternNat i)) = true := by
  decide +kernel

set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
/-- **Tightness for five-element entries**: every emitted five-element mask is a
colour-1 five-cycle. -/
theorem catalogue_c5_degrees :
    (List.finRange 83).all (fun i =>
      !(decide ((patternNat i).card = 5)) ||
        decide (∀ v ∈ (patternNat i), localDeg (patternNat i) 1 v = 2)) = true := by
  decide +kernel

/-- Marked-colour independence for the `U` template of order 15. -/
def indep0U (S : Finset (Fin 15)) : Prop :=
  ∀ a ∈ S, ∀ b ∈ S, a ≠ b → (template 15 false).col a b ≠ 0

instance (S : Finset (Fin 15)) : Decidable (indep0U S) := by unfold indep0U; infer_instance

/-- Colour-1 degrees in the `U` template of order 15. -/
def localDegU (S : Finset (Fin 15)) (c : Fin 3) (v : Fin 15) : Nat :=
  (S.filter fun w => decide (w ≠ v ∧ (template 15 false).col v w = c)).card

/-- Path condition in the `U` template of order 15. -/
def pathDegreesU (S : Finset (Fin 15)) : Bool :=
  decide (S.card = 4) && decide (∀ v ∈ S, localDegU S 1 v = 1 ∨ localDegU S 1 v = 2) &&
    decide ((S.filter fun v => decide (localDegU S 1 v = 1)).card = 2)

set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
/-- **Kind-blindness, four-element part**: every four-element mask compatible
with a `U`-pinned root arm of order 15 is one of the 83 `T` entries.  So the
emitted list needs no case split on the root template kind. -/
theorem catU_four :
    ((List.finRange 15).sublistsLen 4).all (fun l =>
      !(decide (indep0U l.toFinset) && pathDegreesU l.toFinset) || inCatalogue l.toFinset) = true := by
  decide +kernel

set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
/-- **Kind-blindness, five-element part**. -/
theorem catU_five :
    ((List.finRange 15).sublistsLen 5).all (fun l =>
      !(decide (indep0U l.toFinset) &&
          decide (∀ v ∈ l.toFinset, localDegU l.toFinset 1 v = 2)) ||
        inCatalogue l.toFinset) = true := by
  decide +kernel

/-- The `U`-shaped four-element predicate implies catalogue membership. -/
theorem catU_four_complete (S : Finset (Fin 15)) (hind : indep0U S) (h : pathDegreesU S = true) :
    inCatalogue S = true := by
  let l := (List.finRange 15).filter fun v => decide (v ∈ S)
  have hnd : l.Nodup := (List.nodup_finRange 15).filter _
  have htof : l.toFinset = S := by ext v; simp [l]
  have h4 : S.card = 4 := by
    have h' : decide (S.card = 4) = true := by
      have h2 := h
      simp only [pathDegreesU, Bool.and_eq_true] at h2
      exact h2.1.1
    simpa using h'
  have hlen : l.length = 4 := by
    rw [← List.toFinset_card_of_nodup hnd, htof, h4]
  have hmem : l ∈ (List.finRange 15).sublistsLen 4 :=
    List.mem_sublistsLen.mpr ⟨List.filter_sublist, hlen⟩
  have hh := List.all_eq_true.mp catU_four l hmem
  have hcond : (decide (indep0U l.toFinset) && pathDegreesU l.toFinset) = true := by
    rw [htof]
    have hi : (decide (indep0U S)) = true := by simp [hind]
    simp [hi, h]
  rw [hcond] at hh
  simp only [Bool.not_true, Bool.false_or] at hh
  rwa [htof] at hh

/-- The `U`-shaped five-element predicate implies catalogue membership. -/
theorem catU_five_complete (S : Finset (Fin 15)) (hcard : S.card = 5) (hind : indep0U S)
    (hdeg : ∀ v ∈ S, localDegU S 1 v = 2) : inCatalogue S = true := by
  let l := (List.finRange 15).filter fun v => decide (v ∈ S)
  have hnd : l.Nodup := (List.nodup_finRange 15).filter _
  have htof : l.toFinset = S := by ext v; simp [l]
  have hlen : l.length = 5 := by
    rw [← List.toFinset_card_of_nodup hnd, htof, hcard]
  have hmem : l ∈ (List.finRange 15).sublistsLen 5 :=
    List.mem_sublistsLen.mpr ⟨List.filter_sublist, hlen⟩
  have hh := List.all_eq_true.mp catU_five l hmem
  have hcond : (decide (indep0U l.toFinset) &&
      decide (∀ v ∈ l.toFinset, localDegU l.toFinset 1 v = 2)) = true := by
    rw [htof]
    have hi : (decide (indep0U S)) = true := by simp [hind]
    have hdec : (decide (∀ v ∈ S, localDegU S 1 v = 2)) = true := by
      rw [decide_eq_true_eq]; exact hdeg
    rw [hi, hdec]
    rfl
  rw [hcond] at hh
  simp only [Bool.not_true, Bool.false_or] at hh
  rwa [htof] at hh

/-- The emitted ready proposition at `sender`-style coordinates: a mask that is
one catalogue entry makes `emittedSupportStep.ready` hold for a valuation that
agrees with the mask on the 15 atom variables. -/
theorem ready_of_mask {v : Valuation} {g : Nat} {x : Nat → Nat} {mask : Fin 15 → Bool}
    (hmask : ∃ i : Fin 83, ∀ j : Fin 15, mask j = supportBit supports15 i j)
    (hv : ∀ j : Fin 15, v (x j) = mask j) :
    v g = true → ∃ i : Fin 83, ∀ j < 15, v (x j) = supportBit supports15 i j := by
  intro _
  obtain ⟨i, hi⟩ := hmask
  exact ⟨i, fun j hj => by rw [hv ⟨j, hj⟩, hi ⟨j, hj⟩]⟩


/-- The same statement with `PinnedArm` as the root hypothesis (the form the
physical memo states): root arm 0 pinned to `T15` at the emitted coordinates. -/
theorem support_mask_mem_of_pinned (G : EdgeCol V 4) (hG : TriangleFree G) (q r : V)
    (hqr_ne : q ≠ r) (hqr : G.col q r = 1) {n : ℕ} {t : Bool} (hn : n = 15 ∨ n = 16)
    (hsender : PinnedArm G q 1 n t) (hroot : PinnedArm G r 0 15 true) :
    ∃ (er : ↥(arm G r 0) ≃ Fin 15), ∃ i : Fin 83, ∀ j : Fin 15,
      (decide (G.col q (er.symm j).val = 1)) = supportBit supports15 i j := by
  obtain ⟨er, her⟩ := hroot
  exact ⟨er, support_mask_mem G hG q r hqr_ne hqr hn hsender er her⟩



/-- **The emitted readiness obligation at an arbitrary guard.**  Same hypotheses
as `support_mask_mem`, no restriction on the guard number or on the atom list:
any valuation that agrees with the physical mask on the 15 atoms of a
15-coordinate root arm satisfies the emitted `ready` proposition at that
guard.  This is the 15-arm analogue of
`K58.SupportTransport.ready_at_guard`. -/
theorem ready_at_guard (G : EdgeCol V 4) (hG : TriangleFree G) (q r : V)
    (hqr_ne : q ≠ r) (hqr : G.col q r = 1) {n : ℕ} {t : Bool} (hn : n = 15 ∨ n = 16)
    (hsender : PinnedArm G q 1 n t) (er : ↥(arm G r 0) ≃ Fin 15)
    (hroot : ∀ x y : ↥(arm G r 0), x ≠ y →
      G.col x.val y.val = (0 : Fin 4).succAbove ((template 15 true).col (er x) (er y)))
    (g : Nat) (atoms : Nat → Nat) {v : Valuation}
    (hv : ∀ j : Fin 15, v (atoms j) = decide (G.col q (er.symm j).val = 1)) :
    v g = true → ∃ i : Fin 83, ∀ j < 15, v (atoms j) = supportBit supports15 i j :=
  ready_of_mask (support_mask_mem G hG q r hqr_ne hqr hn hsender er hroot) hv



set_option maxRecDepth 1000000 in
set_option maxHeartbeats 0 in
/-- Finite containment: every four-element subset of an emitted five-element mask
is itself an emitted four-element mask. -/
theorem c5_four_subsets :
    (List.finRange 83).all (fun i =>
      !(decide ((patternNat i).card = 5)) ||
        ((List.finRange 15).sublistsLen 4).all (fun l =>
          !(decide (l.toFinset ⊆ patternNat i)) || inCatalogue l.toFinset)) = true := by
  decide +kernel

/-- **The four-element support law at a 15-vertex `T` root arm.**  Under the
hypotheses of `support_mask_mem`: if four root coordinates are all colour-1
neighbours of the sender, then the colour-1 graph they induce is a path `P4`
(never a four-cycle, never a matching).  Marked independence is not needed as a
hypothesis: a colour-1 pair inside the four would already have closed a
monochromatic triangle at the sender.  Equivalently: none of the 18
marked-independent non-path four-sets of the 15-arm is a subset of the sender's
colour-1 neighbourhood. -/
theorem four_support_path (G : EdgeCol V 4) (hG : TriangleFree G) (q r : V)
    (hqr_ne : q ≠ r) (hqr : G.col q r = 1) {n : ℕ} {t : Bool} (hn : n = 15 ∨ n = 16)
    (hsender : PinnedArm G q 1 n t) (er : ↥(arm G r 0) ≃ Fin 15)
    (hroot : ∀ x y : ↥(arm G r 0), x ≠ y →
      G.col x.val y.val = (0 : Fin 4).succAbove ((template 15 true).col (er x) (er y)))
    {S : Finset (Fin 15)} (hcard : S.card = 4)
    (hall : ∀ j ∈ S, G.col q (er.symm j).val = 1) : pathDegrees S = true := by
  obtain ⟨i, hi⟩ := support_mask_mem G hG q r hqr_ne hqr hn hsender er hroot
  have hsub : ∀ j ∈ S, j ∈ patternNat i.val := by
    intro j hj
    have h1 : (decide (G.col q (er.symm j).val = 1)) = true := by simp [hall j hj]
    rw [hi j] at h1
    have h2 : (supports15.getD i.val []).contains j.val = true := h1
    simpa [patternNat] using h2
  rcases patternNat_card i with h4 | h5
  · have hSe : S = patternNat i.val := by
      refine Finset.eq_of_subset_of_card_le hsub ?_
      rw [hcard, h4]
    have hp := List.all_eq_true.mp catalogue_pathDegrees i (List.mem_finRange i)
    have hdec : (decide ((patternNat i.val).card = 4)) = true := by simp [h4]
    rw [hSe]
    simpa [hdec] using hp
  · have hmem : (List.finRange 15).filter (fun v => decide (v ∈ S)) ∈
        (List.finRange 15).sublistsLen 4 := by
      refine List.mem_sublistsLen.mpr ⟨List.filter_sublist, ?_⟩
      have hnd : ((List.finRange 15).filter (fun v => decide (v ∈ S))).Nodup :=
        (List.nodup_finRange 15).filter _
      have htof : ((List.finRange 15).filter (fun v => decide (v ∈ S))).toFinset = S := by
        ext v; simp
      rw [← List.toFinset_card_of_nodup hnd, htof, hcard]
    have hss : ((List.finRange 15).filter (fun v => decide (v ∈ S))).toFinset ⊆ patternNat i.val := by
      intro v hv
      have hvS : v ∈ S := by
        have htof : ((List.finRange 15).filter (fun v => decide (v ∈ S))).toFinset = S := by
          ext u; simp
        rw [← htof]; exact hv
      exact hsub v hvS
    have hcat := List.all_eq_true.mp c5_four_subsets i (List.mem_finRange i)
    rw [h5] at hcat
    simp only [decide_true, Bool.not_true, Bool.false_or] at hcat
    have hl := List.all_eq_true.mp hcat _ hmem
    have hdec2 : (decide (((List.finRange 15).filter (fun v => decide (v ∈ S))).toFinset ⊆
        patternNat i.val)) = true := by
      rw [decide_eq_true_eq]; exact hss
    rw [hdec2] at hl
    simp only [Bool.not_true, Bool.false_or] at hl
    have htof : ((List.finRange 15).filter (fun v => decide (v ∈ S))).toFinset = S := by
      ext v; simp
    rw [htof] at hl
    obtain ⟨i', -, hi'⟩ := List.any_eq_true.mp hl
    have hpat : patternNat i' = S := of_decide_eq_true hi'
    have hp := List.all_eq_true.mp catalogue_pathDegrees i' (List.mem_finRange i')
    have hdec : (decide ((patternNat i').card = 4)) = true := by simp [hpat, hcard]
    rw [← hpat]
    simpa [hdec] using hp

end K58.SupportTransport15
