/-
Localised, threshold and mixed-degree forms of the CAT58 overlap lemma.

`K58.cat58` (in `lean/K58/CAT58.lean`) says: in a triangle-free 4-colouring of
`K_58` there are distinct `u v`, a colour `c` and `s ∈ {15,16}` with
`deg u c = deg v c = s` and `|N_c u ∩ N_c v| ≥ 3`.  Its proof first finds a
colour whose critical set has at least 15 members, and then applies a union
bound to a 6- (or 5-) subset of that set.

This file records the union bound in the form actually needed by a case-local
argument: the conclusion does not need the *global* critical set at all, only
the six (or five) vertices in front of you, and the degrees need not be equal.
Concretely, for any prescribed finite set `S` of vertices of one colour,

  `∑_{v ∈ S} deg v c > 58 + k * |S|.choose 2`  ⟹  some pair of `S` shares at
  least `k + 1` `c`-neighbours.

`k = 2`, `|S| = 6`, `deg = 15` gives `90 > 88`; `k = 2`, `|S| = 5`, `deg = 16`
gives `80 > 78`.  Both thresholds are the exact ones for this method
(`|S| = 5`, `deg = 15` gives only `75 ≤ 78`, and Section 2 of the report of
member m3 of swarm smx4dwl25 exhibits an explicit family of five 15-sets in a
58-point universe with pairwise intersections at most two, so the counting
method genuinely cannot be pushed to five vertices of degree 15).

No new axiom, no `native_decide`; standard Lean/Mathlib axioms only.
-/
import K58.CAT58

set_option linter.unusedSectionVars false

namespace K58

variable {V : Type*} [Fintype V] [DecidableEq V]

/-- Union bound with an arbitrary (possibly unequal) family of set sizes:
if all pairwise intersections have at most `k` elements, then the total
cardinality is at most the size of the union plus `k * |S|.choose 2`. -/
theorem sum_card_le_biUnion_add (S : Finset V) (f : V → Finset V) (k : ℕ)
    (hpair : ∀ i ∈ S, ∀ j ∈ S, i ≠ j → (f i ∩ f j).card ≤ k) :
    ∑ i ∈ S, (f i).card ≤ (S.biUnion f).card + k * S.card.choose 2 := by
  classical
  induction S using Finset.induction_on with
  | empty => simp
  | insert a T ha ih =>
      have hpairT : ∀ i ∈ T, ∀ j ∈ T, i ≠ j → (f i ∩ f j).card ≤ k :=
        fun i hi j hj hij => hpair i (Finset.mem_insert_of_mem hi) j
          (Finset.mem_insert_of_mem hj) hij
      have ih' := ih hpairT
      have hsea : ∀ i ∈ T, (f a ∩ f i).card ≤ k := fun i hi =>
        hpair a (Finset.mem_insert_self a T) i (Finset.mem_insert_of_mem hi)
          (fun h => ha (h ▸ hi))
      -- the new set meets the old union only inside the old union of intersections
      have hsub : f a ∩ (T.biUnion f) ⊆ T.biUnion (fun i => f a ∩ f i) := by
        intro x hx
        obtain ⟨hx1, hx2⟩ := Finset.mem_inter.mp hx
        obtain ⟨i, hi, hx3⟩ := Finset.mem_biUnion.mp hx2
        exact Finset.mem_biUnion.mpr ⟨i, hi, Finset.mem_inter.mpr ⟨hx1, hx3⟩⟩
      have hinter : (f a ∩ (T.biUnion f)).card ≤ k * T.card := by
        refine (Finset.card_le_card hsub).trans ?_
        refine (Finset.card_biUnion_le).trans ?_
        calc ∑ i ∈ T, (f a ∩ f i).card ≤ ∑ _i ∈ T, k := Finset.sum_le_sum hsea
          _ = k * T.card := by rw [Finset.sum_const, smul_eq_mul, Nat.mul_comm]
      have hunion := Finset.card_union_add_card_inter (f a) (T.biUnion f)
      have hbiU : (insert a T).biUnion f = f a ∪ T.biUnion f := Finset.biUnion_insert ..
      have hsum_insert : ∑ i ∈ insert a T, (f i).card
          = (f a).card + ∑ i ∈ T, (f i).card := Finset.sum_insert ha
      have hcard_insert : (insert a T).card = T.card + 1 :=
        Finset.card_insert_of_notMem ha
      have hchoose : k * (T.card + 1).choose 2 = k * T.card.choose 2 + k * T.card := by
        rw [Nat.choose_succ_succ', Nat.choose_one_right, Nat.mul_add, Nat.add_comm]
      rw [hsum_insert, hbiU, hcard_insert, hchoose]
      omega

/-- **Localised overlap lemma (mixed degrees, arbitrary overlap threshold).**
For a 4-colouring `G` of `K_58`, a colour `c` and any finite set `S` of
vertices, if `∑_{v ∈ S} deg v c` exceeds `58 + k * |S|.choose 2` then some two
vertices of `S` share at least `k + 1` neighbours of colour `c`.  Triangle
freeness is *not* used here; it is used only to bound the individual degrees by
16, which is what makes the hypothesis satisfiable. -/
theorem exists_pair_large_inter_of_sum (G : EdgeCol V 4) (hV : Fintype.card V = 58)
    (c : Fin 4) (S : Finset V) (k : ℕ)
    (hsum : 58 + k * S.card.choose 2 < ∑ v ∈ S, deg G v c) :
    ∃ u ∈ S, ∃ v ∈ S, u ≠ v ∧ k + 1 ≤ (nbrs G u c ∩ nbrs G v c).card := by
  classical
  by_contra hcon
  simp only [not_exists, not_and, not_le] at hcon
  have hpair : ∀ i ∈ S, ∀ j ∈ S, i ≠ j → (nbrs G i c ∩ nbrs G j c).card ≤ k := by
    intro i hi j hj hij
    have := hcon i hi j hj hij
    omega
  have hb := sum_card_le_biUnion_add S (fun v => nbrs G v c) k hpair
  have hdeg : ∑ v ∈ S, (nbrs G v c).card = ∑ v ∈ S, deg G v c :=
    Finset.sum_congr rfl (fun v _ => deg_eq_card_nbrs G v c)
  have hunion : (S.biUnion (fun v => nbrs G v c)).card ≤ 58 := by
    have := Finset.card_le_univ (S.biUnion (fun v => nbrs G v c))
    simpa [hV] using this
  rw [hdeg] at hb
  omega

/-- **Six-vertex form.**  Any six vertices with `c`-degree at least 15 contain a
pair whose `c`-neighbourhoods meet in at least three points. -/
theorem local_six (G : EdgeCol V 4) (hV : Fintype.card V = 58) (c : Fin 4)
    (S : Finset V) (hcard : S.card = 6) (hdeg : ∀ v ∈ S, 15 ≤ deg G v c) :
    ∃ u ∈ S, ∃ v ∈ S, u ≠ v ∧ 3 ≤ (nbrs G u c ∩ nbrs G v c).card := by
  refine exists_pair_large_inter_of_sum G hV c S 2 ?_
  have hsum : ∑ v ∈ S, (15 : ℕ) ≤ ∑ v ∈ S, deg G v c :=
    Finset.sum_le_sum hdeg
  rw [Finset.sum_const, hcard, smul_eq_mul] at hsum
  have h2 : (6 : ℕ).choose 2 = 15 := by decide
  rw [hcard, h2]
  omega

/-- **Five-vertex, degree-16 form.** -/
theorem local_five (G : EdgeCol V 4) (hV : Fintype.card V = 58) (c : Fin 4)
    (S : Finset V) (hcard : S.card = 5) (hdeg : ∀ v ∈ S, 16 ≤ deg G v c) :
    ∃ u ∈ S, ∃ v ∈ S, u ≠ v ∧ 3 ≤ (nbrs G u c ∩ nbrs G v c).card := by
  refine exists_pair_large_inter_of_sum G hV c S 2 ?_
  have hsum : ∑ v ∈ S, (16 : ℕ) ≤ ∑ v ∈ S, deg G v c :=
    Finset.sum_le_sum hdeg
  rw [Finset.sum_const, hcard, smul_eq_mul] at hsum
  have h2 : (5 : ℕ).choose 2 = 10 := by decide
  rw [hcard, h2]
  omega

/-- **Mixed-degree form**: five vertices of `c`-degree at least 15 together with
one further vertex of `c`-degree at least 14 already force the pair, since
`14 + 5 * 15 = 89 > 88`.  This is the shape of hypothesis a case-local argument
supplies; `K58.local_six` needs all six degrees to be at least 15. -/
theorem local_six_mixed (G : EdgeCol V 4) (hV : Fintype.card V = 58) (c : Fin 4)
    (S : Finset V) (w : V) (hw : w ∈ S) (hcard : S.card = 6)
    (hdeg : ∀ v ∈ S.erase w, 15 ≤ deg G v c) (hw14 : 14 ≤ deg G w c) :
    ∃ u ∈ S, ∃ v ∈ S, u ≠ v ∧ 3 ≤ (nbrs G u c ∩ nbrs G v c).card := by
  refine exists_pair_large_inter_of_sum G hV c S 2 ?_
  have hsplit : ∑ v ∈ S, deg G v c = deg G w c + ∑ v ∈ S.erase w, deg G v c :=
    (Finset.add_sum_erase S _ hw).symm
  have hrest : ∑ v ∈ S.erase w, (15 : ℕ) ≤ ∑ v ∈ S.erase w, deg G v c :=
    Finset.sum_le_sum hdeg
  rw [Finset.sum_const, Finset.card_erase_of_mem hw, hcard, smul_eq_mul] at hrest
  have h2 : (6 : ℕ).choose 2 = 15 := by decide
  rw [hcard, h2, hsplit]
  omega

end K58
