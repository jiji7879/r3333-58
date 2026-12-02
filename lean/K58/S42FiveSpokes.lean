import Std

set_option maxRecDepth 8192
set_option maxHeartbeats 0

namespace K58.S42

abbrev Edge := Fin 58 → Fin 58 → Fin 4

/-- Only increasing pairs are read. -/
def Good (E : Edge) : Prop :=
  ∀ (i j k : Fin 58) (c : Fin 4), i < j → j < k →
    E i j = c → E i k = c → E j k = c → False

def templateEdges : List (Fin 58 × Fin 58 × Fin 4) :=
  [(0, 16, 1),
   (0, 17, 1),
   (0, 18, 1),
   (0, 19, 1),
   (0, 30, 2),
   (0, 31, 2),
   (0, 32, 2),
   (0, 33, 2),
   (0, 34, 2),
   (0, 44, 3),
   (0, 45, 3),
   (0, 46, 3),
   (0, 47, 3),
   (0, 48, 3),
   (16, 17, 3),
   (16, 18, 2),
   (16, 19, 3),
   (16, 30, 2),
   (16, 31, 2),
   (16, 32, 3),
   (16, 33, 1),
   (16, 34, 1),
   (16, 44, 3),
   (16, 45, 2),
   (16, 46, 3),
   (16, 47, 1),
   (16, 48, 1),
   (17, 18, 2),
   (17, 19, 2),
   (17, 30, 1),
   (17, 31, 2),
   (17, 32, 1),
   (17, 33, 2),
   (17, 34, 3),
   (17, 44, 1),
   (17, 45, 3),
   (17, 46, 2),
   (17, 47, 1),
   (17, 48, 3),
   (18, 19, 3),
   (18, 30, 1),
   (18, 31, 3),
   (18, 32, 2),
   (18, 33, 1),
   (18, 34, 2),
   (18, 44, 3),
   (18, 45, 1),
   (18, 46, 1),
   (18, 47, 2),
   (18, 48, 3),
   (19, 30, 2),
   (19, 31, 1),
   (19, 32, 2),
   (19, 33, 3),
   (19, 34, 1),
   (19, 44, 1),
   (19, 45, 3),
   (19, 46, 1),
   (19, 47, 3),
   (19, 48, 2),
   (30, 31, 1),
   (30, 32, 3),
   (30, 33, 3),
   (30, 34, 1),
   (30, 44, 3),
   (30, 45, 3),
   (30, 46, 2),
   (30, 47, 2),
   (30, 48, 1),
   (31, 32, 3),
   (31, 33, 1),
   (31, 34, 3),
   (31, 44, 2),
   (31, 45, 3),
   (31, 46, 3),
   (31, 47, 1),
   (31, 48, 2),
   (32, 33, 1),
   (32, 34, 1),
   (32, 44, 2),
   (32, 45, 2),
   (32, 46, 1),
   (32, 47, 3),
   (32, 48, 3),
   (33, 34, 3),
   (33, 44, 1),
   (33, 45, 2),
   (33, 46, 3),
   (33, 47, 2),
   (33, 48, 3),
   (34, 44, 3),
   (34, 45, 1),
   (34, 46, 2),
   (34, 47, 3),
   (34, 48, 2),
   (44, 45, 1),
   (44, 46, 2),
   (44, 47, 2),
   (44, 48, 1),
   (45, 46, 2),
   (45, 47, 1),
   (45, 48, 2),
   (46, 47, 1),
   (46, 48, 1),
   (47, 48, 2)]

def bSupport : List (Fin 58) := [16, 17, 18, 20, 30, 31, 32, 33, 34, 44, 45, 46, 49, 50]
def cSupport : List (Fin 58) := [16, 17, 18, 19, 21, 30, 32, 33, 34, 35, 44, 45, 49, 51]

/-- Positive support facts and the two colour-1 spokes used by the local proof. -/
structure Inputs (E : Edge) : Prop where
  template : ∀ i j c, (i,j,c) ∈ templateEdges → E i j = c
  redB : ∀ j, j ∈ bSupport → E 2 j = 0
  redC : ∀ j, j ∈ cSupport → E 3 j = 0
  lastCell : ∀ j : Fin 58, 44 ≤ j → E 0 j = 3
  private49 : E 1 49 = 1
  private50 : E 1 50 = 1

private theorem palette : ∀ t : Fin 4, t = 0 ∨ t = 1 ∨ t = 2 ∨ t = 3 := by decide

private theorem contradictionOfCap (E : Edge) (g : Good E) (d : Inputs E)
    (cap : E 17 51 = 2 → E 30 51 = 2 → E 34 51 = 2 → E 44 51 = 2 → E 45 51 = 2 → False) : False := by
  have p1 : (¬ E 1 49 = 1) → False := by
    intro h0
    exact h0 (d.private49)
  have p2 : (¬ E 1 50 = 1) → False := by
    intro h0
    exact h0 (d.private50)
  have p3 : (¬ E 16 17 = 3) → False := by
    intro h0
    exact h0 (d.template 16 17 3 (by decide))
  have p4 : (¬ E 16 30 = 2) → False := by
    intro h0
    exact h0 (d.template 16 30 2 (by decide))
  have p5 : (¬ E 16 32 = 3) → False := by
    intro h0
    exact h0 (d.template 16 32 3 (by decide))
  have p6 : (¬ E 16 33 = 1) → False := by
    intro h0
    exact h0 (d.template 16 33 1 (by decide))
  have p7 : (¬ E 16 34 = 1) → False := by
    intro h0
    exact h0 (d.template 16 34 1 (by decide))
  have p8 : (¬ E 16 45 = 2) → False := by
    intro h0
    exact h0 (d.template 16 45 2 (by decide))
  have p9 : (¬ E 16 47 = 1) → False := by
    intro h0
    exact h0 (d.template 16 47 1 (by decide))
  have p10 : (¬ E 16 48 = 1) → False := by
    intro h0
    exact h0 (d.template 16 48 1 (by decide))
  have p11 : (¬ E 16 49 = 1) → (¬ E 16 49 = 2) → (¬ E 16 49 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 16 49 = 0 := g 2 16 49 0 (by decide) (by decide) (d.redB 16 (by decide)) (d.redB 49 (by decide))
    rcases palette (E 16 49) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p12 : (¬ E 16 50 = 1) → (¬ E 16 50 = 2) → (¬ E 16 50 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 16 50 = 0 := g 2 16 50 0 (by decide) (by decide) (d.redB 16 (by decide)) (d.redB 50 (by decide))
    rcases palette (E 16 50) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p13 : (¬ E 16 51 = 1) → (¬ E 16 51 = 2) → (¬ E 16 51 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 16 51 = 0 := g 3 16 51 0 (by decide) (by decide) (d.redC 16 (by decide)) (d.redC 51 (by decide))
    rcases palette (E 16 51) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p14 : (¬ E 17 32 = 1) → False := by
    intro h0
    exact h0 (d.template 17 32 1 (by decide))
  have p15 : (¬ E 17 51 = 1) → (¬ E 17 51 = 2) → (¬ E 17 51 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 17 51 = 0 := g 3 17 51 0 (by decide) (by decide) (d.redC 17 (by decide)) (d.redC 51 (by decide))
    rcases palette (E 17 51) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p16 : (¬ E 30 31 = 1) → False := by
    intro h0
    exact h0 (d.template 30 31 1 (by decide))
  have p17 : (¬ E 30 32 = 3) → False := by
    intro h0
    exact h0 (d.template 30 32 3 (by decide))
  have p18 : (¬ E 30 33 = 3) → False := by
    intro h0
    exact h0 (d.template 30 33 3 (by decide))
  have p19 : (¬ E 30 48 = 1) → False := by
    intro h0
    exact h0 (d.template 30 48 1 (by decide))
  have p20 : (¬ E 30 49 = 1) → (¬ E 30 49 = 2) → (¬ E 30 49 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 30 49 = 0 := g 2 30 49 0 (by decide) (by decide) (d.redB 30 (by decide)) (d.redB 49 (by decide))
    rcases palette (E 30 49) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p21 : (¬ E 30 50 = 1) → (¬ E 30 50 = 2) → (¬ E 30 50 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 30 50 = 0 := g 2 30 50 0 (by decide) (by decide) (d.redB 30 (by decide)) (d.redB 50 (by decide))
    rcases palette (E 30 50) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p22 : (¬ E 30 51 = 1) → (¬ E 30 51 = 2) → (¬ E 30 51 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 30 51 = 0 := g 3 30 51 0 (by decide) (by decide) (d.redC 30 (by decide)) (d.redC 51 (by decide))
    rcases palette (E 30 51) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p23 : (¬ E 31 32 = 3) → False := by
    intro h0
    exact h0 (d.template 31 32 3 (by decide))
  have p24 : (¬ E 31 34 = 3) → False := by
    intro h0
    exact h0 (d.template 31 34 3 (by decide))
  have p25 : (¬ E 31 44 = 2) → False := by
    intro h0
    exact h0 (d.template 31 44 2 (by decide))
  have p26 : (¬ E 31 49 = 1) → (¬ E 31 49 = 2) → (¬ E 31 49 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 31 49 = 0 := g 2 31 49 0 (by decide) (by decide) (d.redB 31 (by decide)) (d.redB 49 (by decide))
    rcases palette (E 31 49) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p27 : (¬ E 31 50 = 1) → (¬ E 31 50 = 2) → (¬ E 31 50 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 31 50 = 0 := g 2 31 50 0 (by decide) (by decide) (d.redB 31 (by decide)) (d.redB 50 (by decide))
    rcases palette (E 31 50) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p28 : (¬ E 32 33 = 1) → False := by
    intro h0
    exact h0 (d.template 32 33 1 (by decide))
  have p29 : (¬ E 32 34 = 1) → False := by
    intro h0
    exact h0 (d.template 32 34 1 (by decide))
  have p30 : (¬ E 32 44 = 2) → False := by
    intro h0
    exact h0 (d.template 32 44 2 (by decide))
  have p31 : (¬ E 32 45 = 2) → False := by
    intro h0
    exact h0 (d.template 32 45 2 (by decide))
  have p32 : (¬ E 32 46 = 1) → False := by
    intro h0
    exact h0 (d.template 32 46 1 (by decide))
  have p33 : (¬ E 32 49 = 1) → (¬ E 32 49 = 2) → (¬ E 32 49 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 32 49 = 0 := g 2 32 49 0 (by decide) (by decide) (d.redB 32 (by decide)) (d.redB 49 (by decide))
    rcases palette (E 32 49) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p34 : (¬ E 32 50 = 1) → (¬ E 32 50 = 2) → (¬ E 32 50 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 32 50 = 0 := g 2 32 50 0 (by decide) (by decide) (d.redB 32 (by decide)) (d.redB 50 (by decide))
    rcases palette (E 32 50) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p35 : (¬ E 32 51 = 1) → (¬ E 32 51 = 2) → (¬ E 32 51 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 32 51 = 0 := g 3 32 51 0 (by decide) (by decide) (d.redC 32 (by decide)) (d.redC 51 (by decide))
    rcases palette (E 32 51) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p36 : (¬ E 33 34 = 3) → False := by
    intro h0
    exact h0 (d.template 33 34 3 (by decide))
  have p37 : (¬ E 33 44 = 1) → False := by
    intro h0
    exact h0 (d.template 33 44 1 (by decide))
  have p38 : (¬ E 33 45 = 2) → False := by
    intro h0
    exact h0 (d.template 33 45 2 (by decide))
  have p39 : (¬ E 33 49 = 1) → (¬ E 33 49 = 2) → (¬ E 33 49 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 33 49 = 0 := g 2 33 49 0 (by decide) (by decide) (d.redB 33 (by decide)) (d.redB 49 (by decide))
    rcases palette (E 33 49) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p40 : (¬ E 33 50 = 1) → (¬ E 33 50 = 2) → (¬ E 33 50 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 33 50 = 0 := g 2 33 50 0 (by decide) (by decide) (d.redB 33 (by decide)) (d.redB 50 (by decide))
    rcases palette (E 33 50) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p41 : (¬ E 33 51 = 1) → (¬ E 33 51 = 2) → (¬ E 33 51 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 33 51 = 0 := g 3 33 51 0 (by decide) (by decide) (d.redC 33 (by decide)) (d.redC 51 (by decide))
    rcases palette (E 33 51) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p42 : (¬ E 34 45 = 1) → False := by
    intro h0
    exact h0 (d.template 34 45 1 (by decide))
  have p43 : (¬ E 34 49 = 1) → (¬ E 34 49 = 2) → (¬ E 34 49 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 34 49 = 0 := g 2 34 49 0 (by decide) (by decide) (d.redB 34 (by decide)) (d.redB 49 (by decide))
    rcases palette (E 34 49) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p44 : (¬ E 34 50 = 1) → (¬ E 34 50 = 2) → (¬ E 34 50 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 34 50 = 0 := g 2 34 50 0 (by decide) (by decide) (d.redB 34 (by decide)) (d.redB 50 (by decide))
    rcases palette (E 34 50) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p45 : (¬ E 34 51 = 1) → (¬ E 34 51 = 2) → (¬ E 34 51 = 3) → False := by
    intro h0 h1 h2
    have no0 : ¬ E 34 51 = 0 := g 3 34 51 0 (by decide) (by decide) (d.redC 34 (by decide)) (d.redC 51 (by decide))
    rcases palette (E 34 51) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
  have p46 : (¬ E 44 45 = 1) → False := by
    intro h0
    exact h0 (d.template 44 45 1 (by decide))
  have p47 : (¬ E 44 46 = 2) → False := by
    intro h0
    exact h0 (d.template 44 46 2 (by decide))
  have p48 : (¬ E 44 47 = 2) → False := by
    intro h0
    exact h0 (d.template 44 47 2 (by decide))
  have p49 : (¬ E 44 48 = 1) → False := by
    intro h0
    exact h0 (d.template 44 48 1 (by decide))
  have p50 : (¬ E 44 49 = 1) → (¬ E 44 49 = 2) → False := by
    intro h0 h1
    have no0 : ¬ E 44 49 = 0 := g 2 44 49 0 (by decide) (by decide) (d.redB 44 (by decide)) (d.redB 49 (by decide))
    have no3 : ¬ E 44 49 = 3 := g 0 44 49 3 (by decide) (by decide) (d.lastCell 44 (by decide)) (d.lastCell 49 (by decide))
    rcases palette (E 44 49) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact no3 hz
  have p51 : (¬ E 44 50 = 1) → (¬ E 44 50 = 2) → False := by
    intro h0 h1
    have no0 : ¬ E 44 50 = 0 := g 2 44 50 0 (by decide) (by decide) (d.redB 44 (by decide)) (d.redB 50 (by decide))
    have no3 : ¬ E 44 50 = 3 := g 0 44 50 3 (by decide) (by decide) (d.lastCell 44 (by decide)) (d.lastCell 50 (by decide))
    rcases palette (E 44 50) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact no3 hz
  have p52 : (¬ E 44 51 = 1) → (¬ E 44 51 = 2) → False := by
    intro h0 h1
    have no0 : ¬ E 44 51 = 0 := g 3 44 51 0 (by decide) (by decide) (d.redC 44 (by decide)) (d.redC 51 (by decide))
    have no3 : ¬ E 44 51 = 3 := g 0 44 51 3 (by decide) (by decide) (d.lastCell 44 (by decide)) (d.lastCell 51 (by decide))
    rcases palette (E 44 51) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact no3 hz
  have p53 : (¬ E 45 46 = 2) → False := by
    intro h0
    exact h0 (d.template 45 46 2 (by decide))
  have p54 : (¬ E 45 47 = 1) → False := by
    intro h0
    exact h0 (d.template 45 47 1 (by decide))
  have p55 : (¬ E 45 48 = 2) → False := by
    intro h0
    exact h0 (d.template 45 48 2 (by decide))
  have p56 : (¬ E 45 49 = 1) → (¬ E 45 49 = 2) → False := by
    intro h0 h1
    have no0 : ¬ E 45 49 = 0 := g 2 45 49 0 (by decide) (by decide) (d.redB 45 (by decide)) (d.redB 49 (by decide))
    have no3 : ¬ E 45 49 = 3 := g 0 45 49 3 (by decide) (by decide) (d.lastCell 45 (by decide)) (d.lastCell 49 (by decide))
    rcases palette (E 45 49) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact no3 hz
  have p57 : (¬ E 45 50 = 1) → (¬ E 45 50 = 2) → False := by
    intro h0 h1
    have no0 : ¬ E 45 50 = 0 := g 2 45 50 0 (by decide) (by decide) (d.redB 45 (by decide)) (d.redB 50 (by decide))
    have no3 : ¬ E 45 50 = 3 := g 0 45 50 3 (by decide) (by decide) (d.lastCell 45 (by decide)) (d.lastCell 50 (by decide))
    rcases palette (E 45 50) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact no3 hz
  have p58 : (¬ E 45 51 = 1) → (¬ E 45 51 = 2) → False := by
    intro h0 h1
    have no0 : ¬ E 45 51 = 0 := g 3 45 51 0 (by decide) (by decide) (d.redC 45 (by decide)) (d.redC 51 (by decide))
    have no3 : ¬ E 45 51 = 3 := g 0 45 51 3 (by decide) (by decide) (d.lastCell 45 (by decide)) (d.lastCell 51 (by decide))
    rcases palette (E 45 51) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact no3 hz
  have p59 : (¬ E 46 49 = 1) → (¬ E 46 49 = 2) → False := by
    intro h0 h1
    have no0 : ¬ E 46 49 = 0 := g 2 46 49 0 (by decide) (by decide) (d.redB 46 (by decide)) (d.redB 49 (by decide))
    have no3 : ¬ E 46 49 = 3 := g 0 46 49 3 (by decide) (by decide) (d.lastCell 46 (by decide)) (d.lastCell 49 (by decide))
    rcases palette (E 46 49) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact no3 hz
  have p60 : (¬ E 46 50 = 1) → (¬ E 46 50 = 2) → False := by
    intro h0 h1
    have no0 : ¬ E 46 50 = 0 := g 2 46 50 0 (by decide) (by decide) (d.redB 46 (by decide)) (d.redB 50 (by decide))
    have no3 : ¬ E 46 50 = 3 := g 0 46 50 3 (by decide) (by decide) (d.lastCell 46 (by decide)) (d.lastCell 50 (by decide))
    rcases palette (E 46 50) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact no3 hz
  have p61 : (¬ E 47 50 = 0) → (¬ E 47 50 = 1) → (¬ E 47 50 = 2) → False := by
    intro h0 h1 h2
    have no3 : ¬ E 47 50 = 3 := g 0 47 50 3 (by decide) (by decide) (d.lastCell 47 (by decide)) (d.lastCell 50 (by decide))
    rcases palette (E 47 50) with hz | hz | hz | hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
    · exact no3 hz
  have p62 : (¬ E 47 51 = 0) → (¬ E 47 51 = 1) → (¬ E 47 51 = 2) → False := by
    intro h0 h1 h2
    have no3 : ¬ E 47 51 = 3 := g 0 47 51 3 (by decide) (by decide) (d.lastCell 47 (by decide)) (d.lastCell 51 (by decide))
    rcases palette (E 47 51) with hz | hz | hz | hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
    · exact no3 hz
  have p63 : (¬ E 48 50 = 0) → (¬ E 48 50 = 1) → (¬ E 48 50 = 2) → False := by
    intro h0 h1 h2
    have no3 : ¬ E 48 50 = 3 := g 0 48 50 3 (by decide) (by decide) (d.lastCell 48 (by decide)) (d.lastCell 50 (by decide))
    rcases palette (E 48 50) with hz | hz | hz | hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
    · exact no3 hz
  have p64 : (¬ E 48 51 = 0) → (¬ E 48 51 = 1) → (¬ E 48 51 = 2) → False := by
    intro h0 h1 h2
    have no3 : ¬ E 48 51 = 3 := g 0 48 51 3 (by decide) (by decide) (d.lastCell 48 (by decide)) (d.lastCell 51 (by decide))
    rcases palette (E 48 51) with hz | hz | hz | hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
    · exact no3 hz
  have p65 : (¬ E 49 50 = 1) → (¬ E 49 50 = 2) → False := by
    intro h0 h1
    have no0 : ¬ E 49 50 = 0 := g 2 49 50 0 (by decide) (by decide) (d.redB 49 (by decide)) (d.redB 50 (by decide))
    have no3 : ¬ E 49 50 = 3 := g 0 49 50 3 (by decide) (by decide) (d.lastCell 49 (by decide)) (d.lastCell 50 (by decide))
    rcases palette (E 49 50) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact no3 hz
  have p66 : (¬ E 49 51 = 1) → (¬ E 49 51 = 2) → False := by
    intro h0 h1
    have no0 : ¬ E 49 51 = 0 := g 3 49 51 0 (by decide) (by decide) (d.redC 49 (by decide)) (d.redC 51 (by decide))
    have no3 : ¬ E 49 51 = 3 := g 0 49 51 3 (by decide) (by decide) (d.lastCell 49 (by decide)) (d.lastCell 51 (by decide))
    rcases palette (E 49 51) with hz | hz | hz | hz
    · exact no0 hz
    · exact h0 hz
    · exact h1 hz
    · exact no3 hz
  have p67 : (¬ E 50 51 = 0) → (¬ E 50 51 = 1) → (¬ E 50 51 = 2) → False := by
    intro h0 h1 h2
    have no3 : ¬ E 50 51 = 3 := g 0 50 51 3 (by decide) (by decide) (d.lastCell 50 (by decide)) (d.lastCell 51 (by decide))
    rcases palette (E 50 51) with hz | hz | hz | hz
    · exact h0 hz
    · exact h1 hz
    · exact h2 hz
    · exact no3 hz
  have p68 : (E 1 49 = 1) → (E 1 50 = 1) → (E 49 50 = 1) → False := by
    intro h0 h1 h2
    exact g 1 49 50 1 (by decide) (by decide) h0 h1 h2
  have p69 : (E 16 17 = 3) → (E 16 51 = 3) → (E 17 51 = 3) → False := by
    intro h0 h1 h2
    exact g 16 17 51 3 (by decide) (by decide) h0 h1 h2
  have p70 : (E 16 30 = 2) → (E 16 49 = 2) → (E 30 49 = 2) → False := by
    intro h0 h1 h2
    exact g 16 30 49 2 (by decide) (by decide) h0 h1 h2
  have p71 : (E 16 30 = 2) → (E 16 50 = 2) → (E 30 50 = 2) → False := by
    intro h0 h1 h2
    exact g 16 30 50 2 (by decide) (by decide) h0 h1 h2
  have p72 : (E 16 32 = 3) → (E 16 49 = 3) → (E 32 49 = 3) → False := by
    intro h0 h1 h2
    exact g 16 32 49 3 (by decide) (by decide) h0 h1 h2
  have p73 : (E 16 32 = 3) → (E 16 50 = 3) → (E 32 50 = 3) → False := by
    intro h0 h1 h2
    exact g 16 32 50 3 (by decide) (by decide) h0 h1 h2
  have p74 : (E 16 32 = 3) → (E 16 51 = 3) → (E 32 51 = 3) → False := by
    intro h0 h1 h2
    exact g 16 32 51 3 (by decide) (by decide) h0 h1 h2
  have p75 : (E 16 33 = 1) → (E 16 50 = 1) → (E 33 50 = 1) → False := by
    intro h0 h1 h2
    exact g 16 33 50 1 (by decide) (by decide) h0 h1 h2
  have p76 : (E 16 34 = 1) → (E 16 50 = 1) → (E 34 50 = 1) → False := by
    intro h0 h1 h2
    exact g 16 34 50 1 (by decide) (by decide) h0 h1 h2
  have p77 : (E 16 45 = 2) → (E 16 50 = 2) → (E 45 50 = 2) → False := by
    intro h0 h1 h2
    exact g 16 45 50 2 (by decide) (by decide) h0 h1 h2
  have p78 : (E 16 45 = 2) → (E 16 51 = 2) → (E 45 51 = 2) → False := by
    intro h0 h1 h2
    exact g 16 45 51 2 (by decide) (by decide) h0 h1 h2
  have p79 : (E 16 47 = 1) → (E 16 51 = 1) → (E 47 51 = 1) → False := by
    intro h0 h1 h2
    exact g 16 47 51 1 (by decide) (by decide) h0 h1 h2
  have p80 : (E 16 48 = 1) → (E 16 50 = 1) → (E 48 50 = 1) → False := by
    intro h0 h1 h2
    exact g 16 48 50 1 (by decide) (by decide) h0 h1 h2
  have p81 : (E 16 49 = 1) → (E 16 51 = 1) → (E 49 51 = 1) → False := by
    intro h0 h1 h2
    exact g 16 49 51 1 (by decide) (by decide) h0 h1 h2
  have p82 : (E 16 50 = 1) → (E 16 51 = 1) → (E 50 51 = 1) → False := by
    intro h0 h1 h2
    exact g 16 50 51 1 (by decide) (by decide) h0 h1 h2
  have p83 : (E 17 32 = 1) → (E 17 51 = 1) → (E 32 51 = 1) → False := by
    intro h0 h1 h2
    exact g 17 32 51 1 (by decide) (by decide) h0 h1 h2
  have p84 : (E 30 31 = 1) → (E 30 49 = 1) → (E 31 49 = 1) → False := by
    intro h0 h1 h2
    exact g 30 31 49 1 (by decide) (by decide) h0 h1 h2
  have p85 : (E 30 31 = 1) → (E 30 50 = 1) → (E 31 50 = 1) → False := by
    intro h0 h1 h2
    exact g 30 31 50 1 (by decide) (by decide) h0 h1 h2
  have p86 : (E 30 32 = 3) → (E 30 49 = 3) → (E 32 49 = 3) → False := by
    intro h0 h1 h2
    exact g 30 32 49 3 (by decide) (by decide) h0 h1 h2
  have p87 : (E 30 32 = 3) → (E 30 50 = 3) → (E 32 50 = 3) → False := by
    intro h0 h1 h2
    exact g 30 32 50 3 (by decide) (by decide) h0 h1 h2
  have p88 : (E 30 33 = 3) → (E 30 49 = 3) → (E 33 49 = 3) → False := by
    intro h0 h1 h2
    exact g 30 33 49 3 (by decide) (by decide) h0 h1 h2
  have p89 : (E 30 33 = 3) → (E 30 51 = 3) → (E 33 51 = 3) → False := by
    intro h0 h1 h2
    exact g 30 33 51 3 (by decide) (by decide) h0 h1 h2
  have p90 : (E 30 48 = 1) → (E 30 51 = 1) → (E 48 51 = 1) → False := by
    intro h0 h1 h2
    exact g 30 48 51 1 (by decide) (by decide) h0 h1 h2
  have p91 : (E 30 49 = 2) → (E 30 50 = 2) → (E 49 50 = 2) → False := by
    intro h0 h1 h2
    exact g 30 49 50 2 (by decide) (by decide) h0 h1 h2
  have p92 : (E 30 49 = 1) → (E 30 51 = 1) → (E 49 51 = 1) → False := by
    intro h0 h1 h2
    exact g 30 49 51 1 (by decide) (by decide) h0 h1 h2
  have p93 : (E 30 50 = 1) → (E 30 51 = 1) → (E 50 51 = 1) → False := by
    intro h0 h1 h2
    exact g 30 50 51 1 (by decide) (by decide) h0 h1 h2
  have p94 : (E 31 32 = 3) → (E 31 50 = 3) → (E 32 50 = 3) → False := by
    intro h0 h1 h2
    exact g 31 32 50 3 (by decide) (by decide) h0 h1 h2
  have p95 : (E 31 34 = 3) → (E 31 49 = 3) → (E 34 49 = 3) → False := by
    intro h0 h1 h2
    exact g 31 34 49 3 (by decide) (by decide) h0 h1 h2
  have p96 : (E 31 44 = 2) → (E 31 49 = 2) → (E 44 49 = 2) → False := by
    intro h0 h1 h2
    exact g 31 44 49 2 (by decide) (by decide) h0 h1 h2
  have p97 : (E 31 44 = 2) → (E 31 50 = 2) → (E 44 50 = 2) → False := by
    intro h0 h1 h2
    exact g 31 44 50 2 (by decide) (by decide) h0 h1 h2
  have p98 : (E 32 33 = 1) → (E 32 51 = 1) → (E 33 51 = 1) → False := by
    intro h0 h1 h2
    exact g 32 33 51 1 (by decide) (by decide) h0 h1 h2
  have p99 : (E 32 34 = 1) → (E 32 51 = 1) → (E 34 51 = 1) → False := by
    intro h0 h1 h2
    exact g 32 34 51 1 (by decide) (by decide) h0 h1 h2
  have p100 : (E 32 44 = 2) → (E 32 49 = 2) → (E 44 49 = 2) → False := by
    intro h0 h1 h2
    exact g 32 44 49 2 (by decide) (by decide) h0 h1 h2
  have p101 : (E 32 44 = 2) → (E 32 50 = 2) → (E 44 50 = 2) → False := by
    intro h0 h1 h2
    exact g 32 44 50 2 (by decide) (by decide) h0 h1 h2
  have p102 : (E 32 45 = 2) → (E 32 50 = 2) → (E 45 50 = 2) → False := by
    intro h0 h1 h2
    exact g 32 45 50 2 (by decide) (by decide) h0 h1 h2
  have p103 : (E 32 45 = 2) → (E 32 51 = 2) → (E 45 51 = 2) → False := by
    intro h0 h1 h2
    exact g 32 45 51 2 (by decide) (by decide) h0 h1 h2
  have p104 : (E 32 46 = 1) → (E 32 49 = 1) → (E 46 49 = 1) → False := by
    intro h0 h1 h2
    exact g 32 46 49 1 (by decide) (by decide) h0 h1 h2
  have p105 : (E 32 46 = 1) → (E 32 50 = 1) → (E 46 50 = 1) → False := by
    intro h0 h1 h2
    exact g 32 46 50 1 (by decide) (by decide) h0 h1 h2
  have p106 : (E 33 34 = 3) → (E 33 50 = 3) → (E 34 50 = 3) → False := by
    intro h0 h1 h2
    exact g 33 34 50 3 (by decide) (by decide) h0 h1 h2
  have p107 : (E 33 34 = 3) → (E 33 51 = 3) → (E 34 51 = 3) → False := by
    intro h0 h1 h2
    exact g 33 34 51 3 (by decide) (by decide) h0 h1 h2
  have p108 : (E 33 44 = 1) → (E 33 49 = 1) → (E 44 49 = 1) → False := by
    intro h0 h1 h2
    exact g 33 44 49 1 (by decide) (by decide) h0 h1 h2
  have p109 : (E 33 45 = 2) → (E 33 49 = 2) → (E 45 49 = 2) → False := by
    intro h0 h1 h2
    exact g 33 45 49 2 (by decide) (by decide) h0 h1 h2
  have p110 : (E 33 45 = 2) → (E 33 50 = 2) → (E 45 50 = 2) → False := by
    intro h0 h1 h2
    exact g 33 45 50 2 (by decide) (by decide) h0 h1 h2
  have p111 : (E 33 45 = 2) → (E 33 51 = 2) → (E 45 51 = 2) → False := by
    intro h0 h1 h2
    exact g 33 45 51 2 (by decide) (by decide) h0 h1 h2
  have p112 : (E 34 45 = 1) → (E 34 49 = 1) → (E 45 49 = 1) → False := by
    intro h0 h1 h2
    exact g 34 45 49 1 (by decide) (by decide) h0 h1 h2
  have p113 : (E 34 49 = 2) → (E 34 50 = 2) → (E 49 50 = 2) → False := by
    intro h0 h1 h2
    exact g 34 49 50 2 (by decide) (by decide) h0 h1 h2
  have p114 : (E 44 45 = 1) → (E 44 49 = 1) → (E 45 49 = 1) → False := by
    intro h0 h1 h2
    exact g 44 45 49 1 (by decide) (by decide) h0 h1 h2
  have p115 : (E 44 45 = 1) → (E 44 50 = 1) → (E 45 50 = 1) → False := by
    intro h0 h1 h2
    exact g 44 45 50 1 (by decide) (by decide) h0 h1 h2
  have p116 : (E 44 45 = 1) → (E 44 51 = 1) → (E 45 51 = 1) → False := by
    intro h0 h1 h2
    exact g 44 45 51 1 (by decide) (by decide) h0 h1 h2
  have p117 : (E 44 46 = 2) → (E 44 49 = 2) → (E 46 49 = 2) → False := by
    intro h0 h1 h2
    exact g 44 46 49 2 (by decide) (by decide) h0 h1 h2
  have p118 : (E 44 46 = 2) → (E 44 50 = 2) → (E 46 50 = 2) → False := by
    intro h0 h1 h2
    exact g 44 46 50 2 (by decide) (by decide) h0 h1 h2
  have p119 : (E 44 47 = 2) → (E 44 50 = 2) → (E 47 50 = 2) → False := by
    intro h0 h1 h2
    exact g 44 47 50 2 (by decide) (by decide) h0 h1 h2
  have p120 : (E 44 47 = 2) → (E 44 51 = 2) → (E 47 51 = 2) → False := by
    intro h0 h1 h2
    exact g 44 47 51 2 (by decide) (by decide) h0 h1 h2
  have p121 : (E 44 48 = 1) → (E 44 51 = 1) → (E 48 51 = 1) → False := by
    intro h0 h1 h2
    exact g 44 48 51 1 (by decide) (by decide) h0 h1 h2
  have p122 : (E 44 49 = 2) → (E 44 50 = 2) → (E 49 50 = 2) → False := by
    intro h0 h1 h2
    exact g 44 49 50 2 (by decide) (by decide) h0 h1 h2
  have p123 : (E 44 49 = 1) → (E 44 51 = 1) → (E 49 51 = 1) → False := by
    intro h0 h1 h2
    exact g 44 49 51 1 (by decide) (by decide) h0 h1 h2
  have p124 : (E 44 49 = 2) → (E 44 51 = 2) → (E 49 51 = 2) → False := by
    intro h0 h1 h2
    exact g 44 49 51 2 (by decide) (by decide) h0 h1 h2
  have p125 : (E 44 50 = 1) → (E 44 51 = 1) → (E 50 51 = 1) → False := by
    intro h0 h1 h2
    exact g 44 50 51 1 (by decide) (by decide) h0 h1 h2
  have p126 : (E 44 50 = 2) → (E 44 51 = 2) → (E 50 51 = 2) → False := by
    intro h0 h1 h2
    exact g 44 50 51 2 (by decide) (by decide) h0 h1 h2
  have p127 : (E 45 46 = 2) → (E 45 50 = 2) → (E 46 50 = 2) → False := by
    intro h0 h1 h2
    exact g 45 46 50 2 (by decide) (by decide) h0 h1 h2
  have p128 : (E 45 47 = 1) → (E 45 50 = 1) → (E 47 50 = 1) → False := by
    intro h0 h1 h2
    exact g 45 47 50 1 (by decide) (by decide) h0 h1 h2
  have p129 : (E 45 47 = 1) → (E 45 51 = 1) → (E 47 51 = 1) → False := by
    intro h0 h1 h2
    exact g 45 47 51 1 (by decide) (by decide) h0 h1 h2
  have p130 : (E 45 48 = 2) → (E 45 50 = 2) → (E 48 50 = 2) → False := by
    intro h0 h1 h2
    exact g 45 48 50 2 (by decide) (by decide) h0 h1 h2
  have p131 : (E 45 48 = 2) → (E 45 51 = 2) → (E 48 51 = 2) → False := by
    intro h0 h1 h2
    exact g 45 48 51 2 (by decide) (by decide) h0 h1 h2
  have p132 : (E 45 49 = 2) → (E 45 50 = 2) → (E 49 50 = 2) → False := by
    intro h0 h1 h2
    exact g 45 49 50 2 (by decide) (by decide) h0 h1 h2
  have p133 : (E 45 49 = 1) → (E 45 51 = 1) → (E 49 51 = 1) → False := by
    intro h0 h1 h2
    exact g 45 49 51 1 (by decide) (by decide) h0 h1 h2
  have p134 : (E 45 49 = 2) → (E 45 51 = 2) → (E 49 51 = 2) → False := by
    intro h0 h1 h2
    exact g 45 49 51 2 (by decide) (by decide) h0 h1 h2
  have p135 : (E 45 50 = 1) → (E 45 51 = 1) → (E 50 51 = 1) → False := by
    intro h0 h1 h2
    exact g 45 50 51 1 (by decide) (by decide) h0 h1 h2
  have p136 : (E 45 50 = 2) → (E 45 51 = 2) → (E 50 51 = 2) → False := by
    intro h0 h1 h2
    exact g 45 50 51 2 (by decide) (by decide) h0 h1 h2
  have p137 : (E 47 50 = 0) → (E 47 51 = 0) → (E 50 51 = 0) → False := by
    intro h0 h1 h2
    exact g 47 50 51 0 (by decide) (by decide) h0 h1 h2
  have p138 : (E 48 50 = 0) → (E 48 51 = 0) → (E 50 51 = 0) → False := by
    intro h0 h1 h2
    exact g 48 50 51 0 (by decide) (by decide) h0 h1 h2
  have p139 : (E 17 51 = 2) → (E 30 51 = 2) → (E 34 51 = 2) → (E 44 51 = 2) → (E 45 51 = 2) → False := by
    intro h0 h1 h2 h3 h4
    exact cap h0 h1 h2 h3 h4
  have p140 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (E 34 49 = 1) → (E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v1 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v2 : ¬ E 45 49 = 1 := (fun hx => p112 v0 a4 hx)
    have v3 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v2 hx)
    have v4 : ¬ E 45 51 = 1 := (fun hx => p116 v1 a5 hx)
    have v5 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v4 hx)
    have v6 : ¬ E 49 51 = 1 := (fun hx => p123 a0 a5 hx)
    have v7 : E 49 51 = 2 := Classical.byContradiction (fun hx => p66 v6 hx)
    exact p134 v3 v5 v7
  have p141 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (E 34 49 = 1) → (¬ E 44 51 = 1) → (E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v1 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v2 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v3 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v4 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v5 : ¬ E 45 50 = 2 := (fun hx => p110 v0 a2 hx)
    have v6 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v5)
    have v7 : ¬ E 44 50 = 1 := (fun hx => p115 v1 hx v6)
    have v8 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v7 hx)
    have v9 : ¬ E 47 50 = 2 := (fun hx => p119 v2 v8 hx)
    have v10 : ¬ E 47 51 = 2 := (fun hx => p120 v2 v3 hx)
    have v11 : ¬ E 50 51 = 2 := (fun hx => p126 v8 v3 hx)
    have v12 : ¬ E 47 50 = 1 := (fun hx => p128 v4 v6 hx)
    have v13 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v12 v9)
    have v14 : ¬ E 47 51 = 1 := (fun hx => p129 v4 a6 hx)
    have v15 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v14 v10)
    have v16 : ¬ E 50 51 = 1 := (fun hx => p135 v6 a6 hx)
    have v17 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v16 v11)
    exact p137 v13 v15 v17
  have p142 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6 a7
    have v0 : E 16 30 = 2 := Classical.byContradiction (fun hx => p4 hx)
    have v1 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v2 : E 16 47 = 1 := Classical.byContradiction (fun hx => p9 hx)
    have v3 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v4 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v5 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v6 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v7 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v8 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v9 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v10 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v11 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v12 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v13 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v14 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v15 : ¬ E 47 51 = 1 := (fun hx => p79 v2 a7 hx)
    have v16 : ¬ E 45 50 = 2 := (fun hx => p110 v9 a2 hx)
    have v17 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v16)
    have v18 : ¬ E 44 50 = 1 := (fun hx => p115 v10 hx v17)
    have v19 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v18 hx)
    have v20 : ¬ E 31 50 = 2 := (fun hx => p97 v6 hx v19)
    have v21 : ¬ E 32 50 = 2 := (fun hx => p101 v7 hx v19)
    have v22 : ¬ E 46 50 = 2 := (fun hx => p118 v11 v19 hx)
    have v23 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v22)
    have v24 : ¬ E 32 50 = 1 := (fun hx => p105 v8 hx v23)
    have v25 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v24 v21 hx)
    have v26 : ¬ E 16 50 = 3 := (fun hx => p73 v1 hx v25)
    have v27 : ¬ E 30 50 = 3 := (fun hx => p87 v4 hx v25)
    have v28 : ¬ E 31 50 = 3 := (fun hx => p94 v5 hx v25)
    have v29 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v20 v28)
    have v30 : ¬ E 30 50 = 1 := (fun hx => p85 v3 hx v29)
    have v31 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v30 hx v27)
    have v32 : ¬ E 16 50 = 2 := (fun hx => p71 v0 hx v31)
    have v33 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v32 v26)
    have v34 : ¬ E 50 51 = 1 := (fun hx => p82 v33 a7 hx)
    have v35 : ¬ E 47 50 = 2 := (fun hx => p119 v12 v19 hx)
    have v36 : ¬ E 47 51 = 2 := (fun hx => p120 v12 v13 hx)
    have v37 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v15 v36)
    have v38 : ¬ E 50 51 = 2 := (fun hx => p126 v19 v13 hx)
    have v39 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v34 v38)
    have v40 : ¬ E 47 50 = 1 := (fun hx => p128 v14 v17 hx)
    have v41 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v40 v35)
    exact p137 v41 v37 v39
  have p143 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (¬ E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6 a7
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 17 = 3 := Classical.byContradiction (fun hx => p3 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v5 : E 17 32 = 1 := Classical.byContradiction (fun hx => p14 hx)
    have v6 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v7 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v8 : E 30 33 = 3 := Classical.byContradiction (fun hx => p18 hx)
    have v9 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v10 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v11 : E 32 33 = 1 := Classical.byContradiction (fun hx => p28 hx)
    have v12 : E 32 34 = 1 := Classical.byContradiction (fun hx => p29 hx)
    have v13 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v14 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v15 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v16 : E 33 34 = 3 := Classical.byContradiction (fun hx => p36 hx)
    have v17 : E 33 44 = 1 := Classical.byContradiction (fun hx => p37 hx)
    have v18 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v19 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v20 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v21 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v22 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v23 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 a6 hx)
    have v24 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v25 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v24 hx)
    have v26 : ¬ E 16 51 = 2 := (fun hx => p78 v4 hx v23)
    have v27 : E 16 51 = 3 := Classical.byContradiction (fun hx => p13 a7 v26 hx)
    have v28 : ¬ E 17 51 = 3 := (fun hx => p69 v2 v27 hx)
    have v29 : ¬ E 32 51 = 3 := (fun hx => p74 v3 v27 hx)
    have v30 : ¬ E 32 51 = 2 := (fun hx => p103 v14 hx v23)
    have v31 : E 32 51 = 1 := Classical.byContradiction (fun hx => p35 hx v30 v29)
    have v32 : ¬ E 17 51 = 1 := (fun hx => p83 v5 hx v31)
    have v33 : E 17 51 = 2 := Classical.byContradiction (fun hx => p15 v32 hx v28)
    have v34 : ¬ E 33 51 = 1 := (fun hx => p98 v11 v31 hx)
    have v35 : ¬ E 34 51 = 1 := (fun hx => p99 v12 v31 hx)
    have v36 : ¬ E 33 49 = 1 := (fun hx => p108 v17 hx a0)
    have v37 : ¬ E 45 50 = 2 := (fun hx => p110 v18 a2 hx)
    have v38 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v37)
    have v39 : ¬ E 33 51 = 2 := (fun hx => p111 v18 hx v23)
    have v40 : E 33 51 = 3 := Classical.byContradiction (fun hx => p41 v34 v39 hx)
    have v41 : ¬ E 30 51 = 3 := (fun hx => p89 v8 hx v40)
    have v42 : ¬ E 34 51 = 3 := (fun hx => p107 v16 v40 hx)
    have v43 : E 34 51 = 2 := Classical.byContradiction (fun hx => p45 v35 hx v42)
    have v44 : ¬ E 45 49 = 1 := (fun hx => p112 v19 a4 hx)
    have v45 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v44 hx)
    have v46 : ¬ E 33 49 = 2 := (fun hx => p109 v18 hx v45)
    have v47 : E 33 49 = 3 := Classical.byContradiction (fun hx => p39 v36 v46 hx)
    have v48 : ¬ E 30 49 = 3 := (fun hx => p88 v8 hx v47)
    have v49 : ¬ E 44 50 = 1 := (fun hx => p115 v20 hx v38)
    have v50 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v49 hx)
    have v51 : ¬ E 31 50 = 2 := (fun hx => p97 v10 hx v50)
    have v52 : ¬ E 32 50 = 2 := (fun hx => p101 v13 hx v50)
    have v53 : ¬ E 46 50 = 2 := (fun hx => p118 v21 v50 hx)
    have v54 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v53)
    have v55 : ¬ E 32 50 = 1 := (fun hx => p105 v15 hx v54)
    have v56 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v55 v52 hx)
    have v57 : ¬ E 30 50 = 3 := (fun hx => p87 v7 hx v56)
    have v58 : ¬ E 31 50 = 3 := (fun hx => p94 v9 hx v56)
    have v59 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v51 v58)
    have v60 : ¬ E 30 50 = 1 := (fun hx => p85 v6 hx v59)
    have v61 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v60 hx v57)
    have v62 : ¬ E 30 49 = 2 := (fun hx => p91 hx v61 v25)
    have v63 : E 30 49 = 1 := Classical.byContradiction (fun hx => p20 hx v62 v48)
    have v64 : ¬ E 49 51 = 2 := (fun hx => p134 v45 v23 hx)
    have v65 : E 49 51 = 1 := Classical.byContradiction (fun hx => p66 hx v64)
    have v66 : ¬ E 30 51 = 1 := (fun hx => p92 v63 hx v65)
    have v67 : E 30 51 = 2 := Classical.byContradiction (fun hx => p22 v66 hx v41)
    exact p139 v33 v67 v43 v22 v23
  have p144 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : ¬ E 16 51 = 1 := (fun hx => p142 a0 a1 a2 a3 a4 a5 a6 hx)
    exact p143 a0 a1 a2 a3 a4 a5 a6 v0
  have p145 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (E 34 49 = 1) → (¬ E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : ¬ E 45 51 = 1 := (fun hx => p141 a0 a1 a2 a3 a4 a5 hx)
    exact p144 a0 a1 a2 a3 a4 a5 v0
  have p146 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (E 34 49 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : ¬ E 44 51 = 1 := (fun hx => p140 a0 a1 a2 a3 a4 hx)
    exact p145 a0 a1 a2 a3 a4 v0
  have p147 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (¬ E 34 49 = 1) → (E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v1 : ¬ E 45 49 = 1 := (fun hx => p114 v0 a0 hx)
    have v2 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v1 hx)
    have v3 : ¬ E 45 51 = 1 := (fun hx => p116 v0 a5 hx)
    have v4 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v3 hx)
    have v5 : ¬ E 49 51 = 1 := (fun hx => p123 a0 a5 hx)
    have v6 : E 49 51 = 2 := Classical.byContradiction (fun hx => p66 v5 hx)
    exact p134 v2 v4 v6
  have p148 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v1 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v2 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v3 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v4 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v5 : ¬ E 45 50 = 2 := (fun hx => p110 v0 a2 hx)
    have v6 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v5)
    have v7 : ¬ E 44 50 = 1 := (fun hx => p115 v1 hx v6)
    have v8 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v7 hx)
    have v9 : ¬ E 47 50 = 2 := (fun hx => p119 v2 v8 hx)
    have v10 : ¬ E 47 51 = 2 := (fun hx => p120 v2 v3 hx)
    have v11 : ¬ E 50 51 = 2 := (fun hx => p126 v8 v3 hx)
    have v12 : ¬ E 47 50 = 1 := (fun hx => p128 v4 v6 hx)
    have v13 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v12 v9)
    have v14 : ¬ E 47 51 = 1 := (fun hx => p129 v4 a6 hx)
    have v15 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v14 v10)
    have v16 : ¬ E 50 51 = 1 := (fun hx => p135 v6 a6 hx)
    have v17 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v16 v11)
    exact p137 v13 v15 v17
  have p149 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6 a7
    have v0 : E 16 30 = 2 := Classical.byContradiction (fun hx => p4 hx)
    have v1 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v2 : E 16 47 = 1 := Classical.byContradiction (fun hx => p9 hx)
    have v3 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v4 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v5 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v6 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v7 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v8 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v9 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v10 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v11 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v12 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v13 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v14 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v15 : ¬ E 47 51 = 1 := (fun hx => p79 v2 a7 hx)
    have v16 : ¬ E 45 50 = 2 := (fun hx => p110 v9 a2 hx)
    have v17 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v16)
    have v18 : ¬ E 44 50 = 1 := (fun hx => p115 v10 hx v17)
    have v19 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v18 hx)
    have v20 : ¬ E 31 50 = 2 := (fun hx => p97 v6 hx v19)
    have v21 : ¬ E 32 50 = 2 := (fun hx => p101 v7 hx v19)
    have v22 : ¬ E 46 50 = 2 := (fun hx => p118 v11 v19 hx)
    have v23 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v22)
    have v24 : ¬ E 32 50 = 1 := (fun hx => p105 v8 hx v23)
    have v25 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v24 v21 hx)
    have v26 : ¬ E 16 50 = 3 := (fun hx => p73 v1 hx v25)
    have v27 : ¬ E 30 50 = 3 := (fun hx => p87 v4 hx v25)
    have v28 : ¬ E 31 50 = 3 := (fun hx => p94 v5 hx v25)
    have v29 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v20 v28)
    have v30 : ¬ E 30 50 = 1 := (fun hx => p85 v3 hx v29)
    have v31 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v30 hx v27)
    have v32 : ¬ E 16 50 = 2 := (fun hx => p71 v0 hx v31)
    have v33 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v32 v26)
    have v34 : ¬ E 50 51 = 1 := (fun hx => p82 v33 a7 hx)
    have v35 : ¬ E 47 50 = 2 := (fun hx => p119 v12 v19 hx)
    have v36 : ¬ E 47 51 = 2 := (fun hx => p120 v12 v13 hx)
    have v37 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v15 v36)
    have v38 : ¬ E 50 51 = 2 := (fun hx => p126 v19 v13 hx)
    have v39 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v34 v38)
    have v40 : ¬ E 47 50 = 1 := (fun hx => p128 v14 v17 hx)
    have v41 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v40 v35)
    exact p137 v41 v37 v39
  have p150 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (¬ E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6 a7
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 17 = 3 := Classical.byContradiction (fun hx => p3 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v5 : E 17 32 = 1 := Classical.byContradiction (fun hx => p14 hx)
    have v6 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v7 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v8 : E 30 33 = 3 := Classical.byContradiction (fun hx => p18 hx)
    have v9 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v10 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v11 : E 32 33 = 1 := Classical.byContradiction (fun hx => p28 hx)
    have v12 : E 32 34 = 1 := Classical.byContradiction (fun hx => p29 hx)
    have v13 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v14 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v15 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v16 : E 33 34 = 3 := Classical.byContradiction (fun hx => p36 hx)
    have v17 : E 33 44 = 1 := Classical.byContradiction (fun hx => p37 hx)
    have v18 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v19 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v20 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v21 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v22 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 a6 hx)
    have v23 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v24 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v23 hx)
    have v25 : ¬ E 16 51 = 2 := (fun hx => p78 v4 hx v22)
    have v26 : E 16 51 = 3 := Classical.byContradiction (fun hx => p13 a7 v25 hx)
    have v27 : ¬ E 17 51 = 3 := (fun hx => p69 v2 v26 hx)
    have v28 : ¬ E 32 51 = 3 := (fun hx => p74 v3 v26 hx)
    have v29 : ¬ E 32 51 = 2 := (fun hx => p103 v14 hx v22)
    have v30 : E 32 51 = 1 := Classical.byContradiction (fun hx => p35 hx v29 v28)
    have v31 : ¬ E 17 51 = 1 := (fun hx => p83 v5 hx v30)
    have v32 : E 17 51 = 2 := Classical.byContradiction (fun hx => p15 v31 hx v27)
    have v33 : ¬ E 33 51 = 1 := (fun hx => p98 v11 v30 hx)
    have v34 : ¬ E 34 51 = 1 := (fun hx => p99 v12 v30 hx)
    have v35 : ¬ E 33 49 = 1 := (fun hx => p108 v17 hx a0)
    have v36 : ¬ E 45 50 = 2 := (fun hx => p110 v18 a2 hx)
    have v37 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v36)
    have v38 : ¬ E 33 51 = 2 := (fun hx => p111 v18 hx v22)
    have v39 : E 33 51 = 3 := Classical.byContradiction (fun hx => p41 v33 v38 hx)
    have v40 : ¬ E 30 51 = 3 := (fun hx => p89 v8 hx v39)
    have v41 : ¬ E 34 51 = 3 := (fun hx => p107 v16 v39 hx)
    have v42 : E 34 51 = 2 := Classical.byContradiction (fun hx => p45 v34 hx v41)
    have v43 : ¬ E 45 49 = 1 := (fun hx => p114 v19 a0 hx)
    have v44 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v43 hx)
    have v45 : ¬ E 33 49 = 2 := (fun hx => p109 v18 hx v44)
    have v46 : E 33 49 = 3 := Classical.byContradiction (fun hx => p39 v35 v45 hx)
    have v47 : ¬ E 30 49 = 3 := (fun hx => p88 v8 hx v46)
    have v48 : ¬ E 44 50 = 1 := (fun hx => p115 v19 hx v37)
    have v49 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v48 hx)
    have v50 : ¬ E 31 50 = 2 := (fun hx => p97 v10 hx v49)
    have v51 : ¬ E 32 50 = 2 := (fun hx => p101 v13 hx v49)
    have v52 : ¬ E 46 50 = 2 := (fun hx => p118 v20 v49 hx)
    have v53 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v52)
    have v54 : ¬ E 32 50 = 1 := (fun hx => p105 v15 hx v53)
    have v55 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v54 v51 hx)
    have v56 : ¬ E 30 50 = 3 := (fun hx => p87 v7 hx v55)
    have v57 : ¬ E 31 50 = 3 := (fun hx => p94 v9 hx v55)
    have v58 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v50 v57)
    have v59 : ¬ E 30 50 = 1 := (fun hx => p85 v6 hx v58)
    have v60 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v59 hx v56)
    have v61 : ¬ E 30 49 = 2 := (fun hx => p91 hx v60 v24)
    have v62 : E 30 49 = 1 := Classical.byContradiction (fun hx => p20 hx v61 v47)
    have v63 : ¬ E 49 51 = 2 := (fun hx => p134 v44 v22 hx)
    have v64 : E 49 51 = 1 := Classical.byContradiction (fun hx => p66 hx v63)
    have v65 : ¬ E 30 51 = 1 := (fun hx => p92 v62 hx v64)
    have v66 : E 30 51 = 2 := Classical.byContradiction (fun hx => p22 v65 hx v40)
    exact p139 v32 v66 v42 v21 v22
  have p151 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : ¬ E 16 51 = 1 := (fun hx => p149 a0 a1 a2 a3 a4 a5 a6 hx)
    exact p150 a0 a1 a2 a3 a4 a5 a6 v0
  have p152 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : ¬ E 45 51 = 1 := (fun hx => p148 a0 a1 a2 a3 a4 a5 hx)
    exact p151 a0 a1 a2 a3 a4 a5 v0
  have p153 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → (¬ E 34 49 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : ¬ E 44 51 = 1 := (fun hx => p147 a0 a1 a2 a3 a4 hx)
    exact p152 a0 a1 a2 a3 a4 v0
  have p154 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (E 34 50 = 2) → False := by
    intro a0 a1 a2 a3
    have v0 : ¬ E 34 49 = 1 := (fun hx => p146 a0 a1 a2 a3 hx)
    exact p153 a0 a1 a2 a3 v0
  have p155 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 50 = 2) → (E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v1 : ¬ E 45 49 = 1 := (fun hx => p114 v0 a0 hx)
    have v2 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v1 hx)
    have v3 : ¬ E 45 51 = 1 := (fun hx => p116 v0 a4 hx)
    have v4 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v3 hx)
    have v5 : ¬ E 49 51 = 1 := (fun hx => p123 a0 a4 hx)
    have v6 : E 49 51 = 2 := Classical.byContradiction (fun hx => p66 v5 hx)
    exact p134 v2 v4 v6
  have p156 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 50 = 2) → (¬ E 44 51 = 1) → (E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v1 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v2 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v3 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v4 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v5 : ¬ E 45 50 = 2 := (fun hx => p110 v0 a2 hx)
    have v6 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v5)
    have v7 : ¬ E 44 50 = 1 := (fun hx => p115 v1 hx v6)
    have v8 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v7 hx)
    have v9 : ¬ E 47 50 = 2 := (fun hx => p119 v2 v8 hx)
    have v10 : ¬ E 47 51 = 2 := (fun hx => p120 v2 v3 hx)
    have v11 : ¬ E 50 51 = 2 := (fun hx => p126 v8 v3 hx)
    have v12 : ¬ E 47 50 = 1 := (fun hx => p128 v4 v6 hx)
    have v13 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v12 v9)
    have v14 : ¬ E 47 51 = 1 := (fun hx => p129 v4 a5 hx)
    have v15 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v14 v10)
    have v16 : ¬ E 50 51 = 1 := (fun hx => p135 v6 a5 hx)
    have v17 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v16 v11)
    exact p137 v13 v15 v17
  have p157 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 16 30 = 2 := Classical.byContradiction (fun hx => p4 hx)
    have v1 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v2 : E 16 47 = 1 := Classical.byContradiction (fun hx => p9 hx)
    have v3 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v4 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v5 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v6 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v7 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v8 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v9 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v10 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v11 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v12 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v13 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v14 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v15 : ¬ E 47 51 = 1 := (fun hx => p79 v2 a6 hx)
    have v16 : ¬ E 45 50 = 2 := (fun hx => p110 v9 a2 hx)
    have v17 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v16)
    have v18 : ¬ E 44 50 = 1 := (fun hx => p115 v10 hx v17)
    have v19 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v18 hx)
    have v20 : ¬ E 31 50 = 2 := (fun hx => p97 v6 hx v19)
    have v21 : ¬ E 32 50 = 2 := (fun hx => p101 v7 hx v19)
    have v22 : ¬ E 46 50 = 2 := (fun hx => p118 v11 v19 hx)
    have v23 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v22)
    have v24 : ¬ E 32 50 = 1 := (fun hx => p105 v8 hx v23)
    have v25 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v24 v21 hx)
    have v26 : ¬ E 16 50 = 3 := (fun hx => p73 v1 hx v25)
    have v27 : ¬ E 30 50 = 3 := (fun hx => p87 v4 hx v25)
    have v28 : ¬ E 31 50 = 3 := (fun hx => p94 v5 hx v25)
    have v29 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v20 v28)
    have v30 : ¬ E 30 50 = 1 := (fun hx => p85 v3 hx v29)
    have v31 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v30 hx v27)
    have v32 : ¬ E 16 50 = 2 := (fun hx => p71 v0 hx v31)
    have v33 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v32 v26)
    have v34 : ¬ E 50 51 = 1 := (fun hx => p82 v33 a6 hx)
    have v35 : ¬ E 47 50 = 2 := (fun hx => p119 v12 v19 hx)
    have v36 : ¬ E 47 51 = 2 := (fun hx => p120 v12 v13 hx)
    have v37 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v15 v36)
    have v38 : ¬ E 50 51 = 2 := (fun hx => p126 v19 v13 hx)
    have v39 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v34 v38)
    have v40 : ¬ E 47 50 = 1 := (fun hx => p128 v14 v17 hx)
    have v41 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v40 v35)
    exact p137 v41 v37 v39
  have p158 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (¬ E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 17 = 3 := Classical.byContradiction (fun hx => p3 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v5 : E 17 32 = 1 := Classical.byContradiction (fun hx => p14 hx)
    have v6 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v7 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v8 : E 30 33 = 3 := Classical.byContradiction (fun hx => p18 hx)
    have v9 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v10 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v11 : E 32 33 = 1 := Classical.byContradiction (fun hx => p28 hx)
    have v12 : E 32 34 = 1 := Classical.byContradiction (fun hx => p29 hx)
    have v13 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v14 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v15 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v16 : E 33 34 = 3 := Classical.byContradiction (fun hx => p36 hx)
    have v17 : E 33 44 = 1 := Classical.byContradiction (fun hx => p37 hx)
    have v18 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v19 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v20 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v21 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v22 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 a5 hx)
    have v23 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v24 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v23 hx)
    have v25 : ¬ E 16 51 = 2 := (fun hx => p78 v4 hx v22)
    have v26 : E 16 51 = 3 := Classical.byContradiction (fun hx => p13 a6 v25 hx)
    have v27 : ¬ E 17 51 = 3 := (fun hx => p69 v2 v26 hx)
    have v28 : ¬ E 32 51 = 3 := (fun hx => p74 v3 v26 hx)
    have v29 : ¬ E 32 51 = 2 := (fun hx => p103 v14 hx v22)
    have v30 : E 32 51 = 1 := Classical.byContradiction (fun hx => p35 hx v29 v28)
    have v31 : ¬ E 17 51 = 1 := (fun hx => p83 v5 hx v30)
    have v32 : E 17 51 = 2 := Classical.byContradiction (fun hx => p15 v31 hx v27)
    have v33 : ¬ E 33 51 = 1 := (fun hx => p98 v11 v30 hx)
    have v34 : ¬ E 34 51 = 1 := (fun hx => p99 v12 v30 hx)
    have v35 : ¬ E 33 49 = 1 := (fun hx => p108 v17 hx a0)
    have v36 : ¬ E 45 50 = 2 := (fun hx => p110 v18 a2 hx)
    have v37 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v36)
    have v38 : ¬ E 33 51 = 2 := (fun hx => p111 v18 hx v22)
    have v39 : E 33 51 = 3 := Classical.byContradiction (fun hx => p41 v33 v38 hx)
    have v40 : ¬ E 30 51 = 3 := (fun hx => p89 v8 hx v39)
    have v41 : ¬ E 34 51 = 3 := (fun hx => p107 v16 v39 hx)
    have v42 : E 34 51 = 2 := Classical.byContradiction (fun hx => p45 v34 hx v41)
    have v43 : ¬ E 45 49 = 1 := (fun hx => p114 v19 a0 hx)
    have v44 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v43 hx)
    have v45 : ¬ E 33 49 = 2 := (fun hx => p109 v18 hx v44)
    have v46 : E 33 49 = 3 := Classical.byContradiction (fun hx => p39 v35 v45 hx)
    have v47 : ¬ E 30 49 = 3 := (fun hx => p88 v8 hx v46)
    have v48 : ¬ E 44 50 = 1 := (fun hx => p115 v19 hx v37)
    have v49 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v48 hx)
    have v50 : ¬ E 31 50 = 2 := (fun hx => p97 v10 hx v49)
    have v51 : ¬ E 32 50 = 2 := (fun hx => p101 v13 hx v49)
    have v52 : ¬ E 46 50 = 2 := (fun hx => p118 v20 v49 hx)
    have v53 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v52)
    have v54 : ¬ E 32 50 = 1 := (fun hx => p105 v15 hx v53)
    have v55 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v54 v51 hx)
    have v56 : ¬ E 30 50 = 3 := (fun hx => p87 v7 hx v55)
    have v57 : ¬ E 31 50 = 3 := (fun hx => p94 v9 hx v55)
    have v58 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v50 v57)
    have v59 : ¬ E 30 50 = 1 := (fun hx => p85 v6 hx v58)
    have v60 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v59 hx v56)
    have v61 : ¬ E 30 49 = 2 := (fun hx => p91 hx v60 v24)
    have v62 : E 30 49 = 1 := Classical.byContradiction (fun hx => p20 hx v61 v47)
    have v63 : ¬ E 49 51 = 2 := (fun hx => p134 v44 v22 hx)
    have v64 : E 49 51 = 1 := Classical.byContradiction (fun hx => p66 hx v63)
    have v65 : ¬ E 30 51 = 1 := (fun hx => p92 v62 hx v64)
    have v66 : E 30 51 = 2 := Classical.byContradiction (fun hx => p22 v65 hx v40)
    exact p139 v32 v66 v42 v21 v22
  have p159 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : ¬ E 16 51 = 1 := (fun hx => p157 a0 a1 a2 a3 a4 a5 hx)
    exact p158 a0 a1 a2 a3 a4 a5 v0
  have p160 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 50 = 2) → (¬ E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : ¬ E 45 51 = 1 := (fun hx => p156 a0 a1 a2 a3 a4 hx)
    exact p159 a0 a1 a2 a3 a4 v0
  have p161 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 50 = 2) → False := by
    intro a0 a1 a2 a3
    have v0 : ¬ E 44 51 = 1 := (fun hx => p155 a0 a1 a2 a3 hx)
    exact p160 a0 a1 a2 a3 v0
  have p162 : (E 44 49 = 1) → (E 31 49 = 2) → (E 33 50 = 2) → False := by
    intro a0 a1 a2
    have v0 : ¬ E 34 50 = 2 := (fun hx => p154 a0 a1 a2 hx)
    exact p161 a0 a1 a2 v0
  have p163 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (E 34 49 = 1) → (E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v1 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v2 : ¬ E 45 49 = 1 := (fun hx => p112 v0 a3 hx)
    have v3 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v2 hx)
    have v4 : ¬ E 45 51 = 1 := (fun hx => p116 v1 a4 hx)
    have v5 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v4 hx)
    have v6 : ¬ E 49 51 = 1 := (fun hx => p123 a0 a4 hx)
    have v7 : E 49 51 = 2 := Classical.byContradiction (fun hx => p66 v6 hx)
    exact p134 v3 v5 v7
  have p164 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (E 34 49 = 1) → (¬ E 44 51 = 1) → (E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v3 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v4 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v5 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v6 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v7 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v8 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v7 hx)
    have v9 : ¬ E 45 49 = 1 := (fun hx => p112 v2 a3 hx)
    have v10 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v9 hx)
    have v11 : ¬ E 47 51 = 2 := (fun hx => p120 v4 v5 hx)
    have v12 : ¬ E 47 51 = 1 := (fun hx => p129 v6 a5 hx)
    have v13 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v12 v11)
    have v14 : ¬ E 45 50 = 2 := (fun hx => p132 v10 hx v8)
    have v15 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v14)
    have v16 : ¬ E 44 50 = 1 := (fun hx => p115 v3 hx v15)
    have v17 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v16 hx)
    have v18 : ¬ E 47 50 = 2 := (fun hx => p119 v4 v17 hx)
    have v19 : ¬ E 50 51 = 2 := (fun hx => p126 v17 v5 hx)
    have v20 : ¬ E 47 50 = 1 := (fun hx => p128 v6 v15 hx)
    have v21 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v20 v18)
    have v22 : ¬ E 50 51 = 1 := (fun hx => p135 v15 a5 hx)
    have v23 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v22 v19)
    exact p137 v21 v13 v23
  have p165 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 30 = 2 := Classical.byContradiction (fun hx => p4 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 47 = 1 := Classical.byContradiction (fun hx => p9 hx)
    have v5 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v6 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v7 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v8 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v9 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v10 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v11 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v12 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v13 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v14 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v15 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v16 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v17 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v18 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v17 hx)
    have v19 : ¬ E 47 51 = 1 := (fun hx => p79 v4 a6 hx)
    have v20 : ¬ E 45 49 = 1 := (fun hx => p112 v11 a3 hx)
    have v21 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v20 hx)
    have v22 : ¬ E 47 51 = 2 := (fun hx => p120 v14 v15 hx)
    have v23 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v19 v22)
    have v24 : ¬ E 45 50 = 2 := (fun hx => p132 v21 hx v18)
    have v25 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v24)
    have v26 : ¬ E 44 50 = 1 := (fun hx => p115 v12 hx v25)
    have v27 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v26 hx)
    have v28 : ¬ E 31 50 = 2 := (fun hx => p97 v8 hx v27)
    have v29 : ¬ E 32 50 = 2 := (fun hx => p101 v9 hx v27)
    have v30 : ¬ E 46 50 = 2 := (fun hx => p118 v13 v27 hx)
    have v31 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v30)
    have v32 : ¬ E 32 50 = 1 := (fun hx => p105 v10 hx v31)
    have v33 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v32 v29 hx)
    have v34 : ¬ E 16 50 = 3 := (fun hx => p73 v3 hx v33)
    have v35 : ¬ E 30 50 = 3 := (fun hx => p87 v6 hx v33)
    have v36 : ¬ E 31 50 = 3 := (fun hx => p94 v7 hx v33)
    have v37 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v28 v36)
    have v38 : ¬ E 30 50 = 1 := (fun hx => p85 v5 hx v37)
    have v39 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v38 hx v35)
    have v40 : ¬ E 16 50 = 2 := (fun hx => p71 v2 hx v39)
    have v41 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v40 v34)
    have v42 : ¬ E 50 51 = 1 := (fun hx => p82 v41 a6 hx)
    have v43 : ¬ E 47 50 = 2 := (fun hx => p119 v14 v27 hx)
    have v44 : ¬ E 50 51 = 2 := (fun hx => p126 v27 v15 hx)
    have v45 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v42 v44)
    have v46 : ¬ E 47 50 = 1 := (fun hx => p128 v16 v25 hx)
    have v47 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v46 v43)
    exact p137 v47 v23 v45
  have p166 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (¬ E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 17 = 3 := Classical.byContradiction (fun hx => p3 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v5 : E 17 32 = 1 := Classical.byContradiction (fun hx => p14 hx)
    have v6 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v7 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v8 : E 30 33 = 3 := Classical.byContradiction (fun hx => p18 hx)
    have v9 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v10 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v11 : E 32 33 = 1 := Classical.byContradiction (fun hx => p28 hx)
    have v12 : E 32 34 = 1 := Classical.byContradiction (fun hx => p29 hx)
    have v13 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v14 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v15 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v16 : E 33 34 = 3 := Classical.byContradiction (fun hx => p36 hx)
    have v17 : E 33 44 = 1 := Classical.byContradiction (fun hx => p37 hx)
    have v18 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v19 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v20 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v21 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v22 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v23 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 a5 hx)
    have v24 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v25 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v24 hx)
    have v26 : ¬ E 16 51 = 2 := (fun hx => p78 v4 hx v23)
    have v27 : E 16 51 = 3 := Classical.byContradiction (fun hx => p13 a6 v26 hx)
    have v28 : ¬ E 17 51 = 3 := (fun hx => p69 v2 v27 hx)
    have v29 : ¬ E 32 51 = 3 := (fun hx => p74 v3 v27 hx)
    have v30 : ¬ E 32 51 = 2 := (fun hx => p103 v14 hx v23)
    have v31 : E 32 51 = 1 := Classical.byContradiction (fun hx => p35 hx v30 v29)
    have v32 : ¬ E 17 51 = 1 := (fun hx => p83 v5 hx v31)
    have v33 : E 17 51 = 2 := Classical.byContradiction (fun hx => p15 v32 hx v28)
    have v34 : ¬ E 33 51 = 1 := (fun hx => p98 v11 v31 hx)
    have v35 : ¬ E 34 51 = 1 := (fun hx => p99 v12 v31 hx)
    have v36 : ¬ E 33 49 = 1 := (fun hx => p108 v17 hx a0)
    have v37 : ¬ E 33 51 = 2 := (fun hx => p111 v18 hx v23)
    have v38 : E 33 51 = 3 := Classical.byContradiction (fun hx => p41 v34 v37 hx)
    have v39 : ¬ E 30 51 = 3 := (fun hx => p89 v8 hx v38)
    have v40 : ¬ E 34 51 = 3 := (fun hx => p107 v16 v38 hx)
    have v41 : E 34 51 = 2 := Classical.byContradiction (fun hx => p45 v35 hx v40)
    have v42 : ¬ E 45 49 = 1 := (fun hx => p112 v19 a3 hx)
    have v43 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v42 hx)
    have v44 : ¬ E 33 49 = 2 := (fun hx => p109 v18 hx v43)
    have v45 : E 33 49 = 3 := Classical.byContradiction (fun hx => p39 v36 v44 hx)
    have v46 : ¬ E 30 49 = 3 := (fun hx => p88 v8 hx v45)
    have v47 : ¬ E 45 50 = 2 := (fun hx => p132 v43 hx v25)
    have v48 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v47)
    have v49 : ¬ E 44 50 = 1 := (fun hx => p115 v20 hx v48)
    have v50 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v49 hx)
    have v51 : ¬ E 31 50 = 2 := (fun hx => p97 v10 hx v50)
    have v52 : ¬ E 32 50 = 2 := (fun hx => p101 v13 hx v50)
    have v53 : ¬ E 46 50 = 2 := (fun hx => p118 v21 v50 hx)
    have v54 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v53)
    have v55 : ¬ E 32 50 = 1 := (fun hx => p105 v15 hx v54)
    have v56 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v55 v52 hx)
    have v57 : ¬ E 30 50 = 3 := (fun hx => p87 v7 hx v56)
    have v58 : ¬ E 31 50 = 3 := (fun hx => p94 v9 hx v56)
    have v59 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v51 v58)
    have v60 : ¬ E 30 50 = 1 := (fun hx => p85 v6 hx v59)
    have v61 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v60 hx v57)
    have v62 : ¬ E 30 49 = 2 := (fun hx => p91 hx v61 v25)
    have v63 : E 30 49 = 1 := Classical.byContradiction (fun hx => p20 hx v62 v46)
    have v64 : ¬ E 49 51 = 2 := (fun hx => p134 v43 v23 hx)
    have v65 : E 49 51 = 1 := Classical.byContradiction (fun hx => p66 hx v64)
    have v66 : ¬ E 30 51 = 1 := (fun hx => p92 v63 hx v65)
    have v67 : E 30 51 = 2 := Classical.byContradiction (fun hx => p22 v66 hx v39)
    exact p139 v33 v67 v41 v22 v23
  have p167 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : ¬ E 16 51 = 1 := (fun hx => p165 a0 a1 a2 a3 a4 a5 hx)
    exact p166 a0 a1 a2 a3 a4 a5 v0
  have p168 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (E 34 49 = 1) → (¬ E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : ¬ E 45 51 = 1 := (fun hx => p164 a0 a1 a2 a3 a4 hx)
    exact p167 a0 a1 a2 a3 a4 v0
  have p169 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (E 34 49 = 1) → False := by
    intro a0 a1 a2 a3
    have v0 : ¬ E 44 51 = 1 := (fun hx => p163 a0 a1 a2 a3 hx)
    exact p168 a0 a1 a2 a3 v0
  have p170 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 34 49 = 1) → (E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v1 : ¬ E 45 49 = 1 := (fun hx => p114 v0 a0 hx)
    have v2 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v1 hx)
    have v3 : ¬ E 45 51 = 1 := (fun hx => p116 v0 a4 hx)
    have v4 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v3 hx)
    have v5 : ¬ E 49 51 = 1 := (fun hx => p123 a0 a4 hx)
    have v6 : E 49 51 = 2 := Classical.byContradiction (fun hx => p66 v5 hx)
    exact p134 v2 v4 v6
  have p171 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v3 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v4 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v5 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v6 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v7 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v6 hx)
    have v8 : ¬ E 45 49 = 1 := (fun hx => p114 v2 a0 hx)
    have v9 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v8 hx)
    have v10 : ¬ E 47 51 = 2 := (fun hx => p120 v3 v4 hx)
    have v11 : ¬ E 47 51 = 1 := (fun hx => p129 v5 a5 hx)
    have v12 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v11 v10)
    have v13 : ¬ E 45 50 = 2 := (fun hx => p132 v9 hx v7)
    have v14 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v13)
    have v15 : ¬ E 44 50 = 1 := (fun hx => p115 v2 hx v14)
    have v16 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v15 hx)
    have v17 : ¬ E 47 50 = 2 := (fun hx => p119 v3 v16 hx)
    have v18 : ¬ E 50 51 = 2 := (fun hx => p126 v16 v4 hx)
    have v19 : ¬ E 47 50 = 1 := (fun hx => p128 v5 v14 hx)
    have v20 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v19 v17)
    have v21 : ¬ E 50 51 = 1 := (fun hx => p135 v14 a5 hx)
    have v22 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v21 v18)
    exact p137 v20 v12 v22
  have p172 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 30 = 2 := Classical.byContradiction (fun hx => p4 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 47 = 1 := Classical.byContradiction (fun hx => p9 hx)
    have v5 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v6 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v7 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v8 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v9 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v10 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v11 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v12 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v13 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v14 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v15 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v16 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v17 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v16 hx)
    have v18 : ¬ E 47 51 = 1 := (fun hx => p79 v4 a6 hx)
    have v19 : ¬ E 45 49 = 1 := (fun hx => p114 v11 a0 hx)
    have v20 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v19 hx)
    have v21 : ¬ E 47 51 = 2 := (fun hx => p120 v13 v14 hx)
    have v22 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v18 v21)
    have v23 : ¬ E 45 50 = 2 := (fun hx => p132 v20 hx v17)
    have v24 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v23)
    have v25 : ¬ E 44 50 = 1 := (fun hx => p115 v11 hx v24)
    have v26 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v25 hx)
    have v27 : ¬ E 31 50 = 2 := (fun hx => p97 v8 hx v26)
    have v28 : ¬ E 32 50 = 2 := (fun hx => p101 v9 hx v26)
    have v29 : ¬ E 46 50 = 2 := (fun hx => p118 v12 v26 hx)
    have v30 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v29)
    have v31 : ¬ E 32 50 = 1 := (fun hx => p105 v10 hx v30)
    have v32 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v31 v28 hx)
    have v33 : ¬ E 16 50 = 3 := (fun hx => p73 v3 hx v32)
    have v34 : ¬ E 30 50 = 3 := (fun hx => p87 v6 hx v32)
    have v35 : ¬ E 31 50 = 3 := (fun hx => p94 v7 hx v32)
    have v36 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v27 v35)
    have v37 : ¬ E 30 50 = 1 := (fun hx => p85 v5 hx v36)
    have v38 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v37 hx v34)
    have v39 : ¬ E 16 50 = 2 := (fun hx => p71 v2 hx v38)
    have v40 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v39 v33)
    have v41 : ¬ E 50 51 = 1 := (fun hx => p82 v40 a6 hx)
    have v42 : ¬ E 47 50 = 2 := (fun hx => p119 v13 v26 hx)
    have v43 : ¬ E 50 51 = 2 := (fun hx => p126 v26 v14 hx)
    have v44 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v41 v43)
    have v45 : ¬ E 47 50 = 1 := (fun hx => p128 v15 v24 hx)
    have v46 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v45 v42)
    exact p137 v46 v22 v44
  have p173 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (¬ E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 17 = 3 := Classical.byContradiction (fun hx => p3 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v5 : E 17 32 = 1 := Classical.byContradiction (fun hx => p14 hx)
    have v6 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v7 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v8 : E 30 33 = 3 := Classical.byContradiction (fun hx => p18 hx)
    have v9 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v10 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v11 : E 32 33 = 1 := Classical.byContradiction (fun hx => p28 hx)
    have v12 : E 32 34 = 1 := Classical.byContradiction (fun hx => p29 hx)
    have v13 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v14 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v15 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v16 : E 33 34 = 3 := Classical.byContradiction (fun hx => p36 hx)
    have v17 : E 33 44 = 1 := Classical.byContradiction (fun hx => p37 hx)
    have v18 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v19 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v20 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v21 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v22 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 a5 hx)
    have v23 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v24 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v23 hx)
    have v25 : ¬ E 16 51 = 2 := (fun hx => p78 v4 hx v22)
    have v26 : E 16 51 = 3 := Classical.byContradiction (fun hx => p13 a6 v25 hx)
    have v27 : ¬ E 17 51 = 3 := (fun hx => p69 v2 v26 hx)
    have v28 : ¬ E 32 51 = 3 := (fun hx => p74 v3 v26 hx)
    have v29 : ¬ E 32 51 = 2 := (fun hx => p103 v14 hx v22)
    have v30 : E 32 51 = 1 := Classical.byContradiction (fun hx => p35 hx v29 v28)
    have v31 : ¬ E 17 51 = 1 := (fun hx => p83 v5 hx v30)
    have v32 : E 17 51 = 2 := Classical.byContradiction (fun hx => p15 v31 hx v27)
    have v33 : ¬ E 33 51 = 1 := (fun hx => p98 v11 v30 hx)
    have v34 : ¬ E 34 51 = 1 := (fun hx => p99 v12 v30 hx)
    have v35 : ¬ E 33 49 = 1 := (fun hx => p108 v17 hx a0)
    have v36 : ¬ E 33 51 = 2 := (fun hx => p111 v18 hx v22)
    have v37 : E 33 51 = 3 := Classical.byContradiction (fun hx => p41 v33 v36 hx)
    have v38 : ¬ E 30 51 = 3 := (fun hx => p89 v8 hx v37)
    have v39 : ¬ E 34 51 = 3 := (fun hx => p107 v16 v37 hx)
    have v40 : E 34 51 = 2 := Classical.byContradiction (fun hx => p45 v34 hx v39)
    have v41 : ¬ E 45 49 = 1 := (fun hx => p114 v19 a0 hx)
    have v42 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v41 hx)
    have v43 : ¬ E 33 49 = 2 := (fun hx => p109 v18 hx v42)
    have v44 : E 33 49 = 3 := Classical.byContradiction (fun hx => p39 v35 v43 hx)
    have v45 : ¬ E 30 49 = 3 := (fun hx => p88 v8 hx v44)
    have v46 : ¬ E 45 50 = 2 := (fun hx => p132 v42 hx v24)
    have v47 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v46)
    have v48 : ¬ E 44 50 = 1 := (fun hx => p115 v19 hx v47)
    have v49 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v48 hx)
    have v50 : ¬ E 31 50 = 2 := (fun hx => p97 v10 hx v49)
    have v51 : ¬ E 32 50 = 2 := (fun hx => p101 v13 hx v49)
    have v52 : ¬ E 46 50 = 2 := (fun hx => p118 v20 v49 hx)
    have v53 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v52)
    have v54 : ¬ E 32 50 = 1 := (fun hx => p105 v15 hx v53)
    have v55 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v54 v51 hx)
    have v56 : ¬ E 30 50 = 3 := (fun hx => p87 v7 hx v55)
    have v57 : ¬ E 31 50 = 3 := (fun hx => p94 v9 hx v55)
    have v58 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v50 v57)
    have v59 : ¬ E 30 50 = 1 := (fun hx => p85 v6 hx v58)
    have v60 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v59 hx v56)
    have v61 : ¬ E 30 49 = 2 := (fun hx => p91 hx v60 v24)
    have v62 : E 30 49 = 1 := Classical.byContradiction (fun hx => p20 hx v61 v45)
    have v63 : ¬ E 49 51 = 2 := (fun hx => p134 v42 v22 hx)
    have v64 : E 49 51 = 1 := Classical.byContradiction (fun hx => p66 hx v63)
    have v65 : ¬ E 30 51 = 1 := (fun hx => p92 v62 hx v64)
    have v66 : E 30 51 = 2 := Classical.byContradiction (fun hx => p22 v65 hx v38)
    exact p139 v32 v66 v40 v21 v22
  have p174 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : ¬ E 16 51 = 1 := (fun hx => p172 a0 a1 a2 a3 a4 a5 hx)
    exact p173 a0 a1 a2 a3 a4 a5 v0
  have p175 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : ¬ E 45 51 = 1 := (fun hx => p171 a0 a1 a2 a3 a4 hx)
    exact p174 a0 a1 a2 a3 a4 v0
  have p176 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 34 49 = 1) → False := by
    intro a0 a1 a2 a3
    have v0 : ¬ E 44 51 = 1 := (fun hx => p170 a0 a1 a2 a3 hx)
    exact p175 a0 a1 a2 a3 v0
  have p177 : (E 44 49 = 1) → (E 31 49 = 2) → (¬ E 33 50 = 2) → False := by
    intro a0 a1 a2
    have v0 : ¬ E 34 49 = 1 := (fun hx => p169 a0 a1 a2 hx)
    exact p176 a0 a1 a2 v0
  have p178 : (E 44 49 = 1) → (E 31 49 = 2) → False := by
    intro a0 a1
    have v0 : ¬ E 33 50 = 2 := (fun hx => p162 a0 a1 hx)
    exact p177 a0 a1 v0
  have p179 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (E 34 50 = 2) → (E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v1 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v2 : ¬ E 45 49 = 1 := (fun hx => p112 v0 a3 hx)
    have v3 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v2 hx)
    have v4 : ¬ E 45 51 = 1 := (fun hx => p116 v1 a5 hx)
    have v5 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v4 hx)
    have v6 : ¬ E 49 51 = 1 := (fun hx => p123 a0 a5 hx)
    have v7 : E 49 51 = 2 := Classical.byContradiction (fun hx => p66 v6 hx)
    exact p134 v3 v5 v7
  have p180 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (E 34 50 = 2) → (¬ E 44 51 = 1) → (E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v1 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v2 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v3 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v4 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v5 : ¬ E 45 50 = 2 := (fun hx => p110 v0 a2 hx)
    have v6 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v5)
    have v7 : ¬ E 44 50 = 1 := (fun hx => p115 v1 hx v6)
    have v8 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v7 hx)
    have v9 : ¬ E 47 50 = 2 := (fun hx => p119 v2 v8 hx)
    have v10 : ¬ E 47 51 = 2 := (fun hx => p120 v2 v3 hx)
    have v11 : ¬ E 50 51 = 2 := (fun hx => p126 v8 v3 hx)
    have v12 : ¬ E 47 50 = 1 := (fun hx => p128 v4 v6 hx)
    have v13 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v12 v9)
    have v14 : ¬ E 47 51 = 1 := (fun hx => p129 v4 a6 hx)
    have v15 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v14 v10)
    have v16 : ¬ E 50 51 = 1 := (fun hx => p135 v6 a6 hx)
    have v17 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v16 v11)
    exact p137 v13 v15 v17
  have p181 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (E 34 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6 a7
    have v0 : E 16 30 = 2 := Classical.byContradiction (fun hx => p4 hx)
    have v1 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v2 : E 16 47 = 1 := Classical.byContradiction (fun hx => p9 hx)
    have v3 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v4 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v5 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v6 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v7 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v8 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v9 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v10 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v11 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v12 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v13 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v14 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v15 : ¬ E 47 51 = 1 := (fun hx => p79 v2 a7 hx)
    have v16 : ¬ E 45 50 = 2 := (fun hx => p110 v9 a2 hx)
    have v17 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v16)
    have v18 : ¬ E 44 50 = 1 := (fun hx => p115 v10 hx v17)
    have v19 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v18 hx)
    have v20 : ¬ E 31 50 = 2 := (fun hx => p97 v6 hx v19)
    have v21 : ¬ E 32 50 = 2 := (fun hx => p101 v7 hx v19)
    have v22 : ¬ E 46 50 = 2 := (fun hx => p118 v11 v19 hx)
    have v23 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v22)
    have v24 : ¬ E 32 50 = 1 := (fun hx => p105 v8 hx v23)
    have v25 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v24 v21 hx)
    have v26 : ¬ E 16 50 = 3 := (fun hx => p73 v1 hx v25)
    have v27 : ¬ E 30 50 = 3 := (fun hx => p87 v4 hx v25)
    have v28 : ¬ E 31 50 = 3 := (fun hx => p94 v5 hx v25)
    have v29 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v20 v28)
    have v30 : ¬ E 30 50 = 1 := (fun hx => p85 v3 hx v29)
    have v31 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v30 hx v27)
    have v32 : ¬ E 16 50 = 2 := (fun hx => p71 v0 hx v31)
    have v33 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v32 v26)
    have v34 : ¬ E 50 51 = 1 := (fun hx => p82 v33 a7 hx)
    have v35 : ¬ E 47 50 = 2 := (fun hx => p119 v12 v19 hx)
    have v36 : ¬ E 47 51 = 2 := (fun hx => p120 v12 v13 hx)
    have v37 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v15 v36)
    have v38 : ¬ E 50 51 = 2 := (fun hx => p126 v19 v13 hx)
    have v39 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v34 v38)
    have v40 : ¬ E 47 50 = 1 := (fun hx => p128 v14 v17 hx)
    have v41 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v40 v35)
    exact p137 v41 v37 v39
  have p182 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (E 34 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (¬ E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6 a7
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 17 = 3 := Classical.byContradiction (fun hx => p3 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v5 : E 17 32 = 1 := Classical.byContradiction (fun hx => p14 hx)
    have v6 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v7 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v8 : E 30 33 = 3 := Classical.byContradiction (fun hx => p18 hx)
    have v9 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v10 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v11 : E 32 33 = 1 := Classical.byContradiction (fun hx => p28 hx)
    have v12 : E 32 34 = 1 := Classical.byContradiction (fun hx => p29 hx)
    have v13 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v14 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v15 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v16 : E 33 34 = 3 := Classical.byContradiction (fun hx => p36 hx)
    have v17 : E 33 44 = 1 := Classical.byContradiction (fun hx => p37 hx)
    have v18 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v19 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v20 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v21 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v22 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v23 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 a6 hx)
    have v24 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v25 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v24 hx)
    have v26 : ¬ E 16 51 = 2 := (fun hx => p78 v4 hx v23)
    have v27 : E 16 51 = 3 := Classical.byContradiction (fun hx => p13 a7 v26 hx)
    have v28 : ¬ E 17 51 = 3 := (fun hx => p69 v2 v27 hx)
    have v29 : ¬ E 32 51 = 3 := (fun hx => p74 v3 v27 hx)
    have v30 : ¬ E 32 51 = 2 := (fun hx => p103 v14 hx v23)
    have v31 : E 32 51 = 1 := Classical.byContradiction (fun hx => p35 hx v30 v29)
    have v32 : ¬ E 17 51 = 1 := (fun hx => p83 v5 hx v31)
    have v33 : E 17 51 = 2 := Classical.byContradiction (fun hx => p15 v32 hx v28)
    have v34 : ¬ E 33 51 = 1 := (fun hx => p98 v11 v31 hx)
    have v35 : ¬ E 34 51 = 1 := (fun hx => p99 v12 v31 hx)
    have v36 : ¬ E 33 49 = 1 := (fun hx => p108 v17 hx a0)
    have v37 : ¬ E 45 50 = 2 := (fun hx => p110 v18 a2 hx)
    have v38 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v37)
    have v39 : ¬ E 33 51 = 2 := (fun hx => p111 v18 hx v23)
    have v40 : E 33 51 = 3 := Classical.byContradiction (fun hx => p41 v34 v39 hx)
    have v41 : ¬ E 30 51 = 3 := (fun hx => p89 v8 hx v40)
    have v42 : ¬ E 34 51 = 3 := (fun hx => p107 v16 v40 hx)
    have v43 : E 34 51 = 2 := Classical.byContradiction (fun hx => p45 v35 hx v42)
    have v44 : ¬ E 45 49 = 1 := (fun hx => p112 v19 a3 hx)
    have v45 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v44 hx)
    have v46 : ¬ E 33 49 = 2 := (fun hx => p109 v18 hx v45)
    have v47 : E 33 49 = 3 := Classical.byContradiction (fun hx => p39 v36 v46 hx)
    have v48 : ¬ E 30 49 = 3 := (fun hx => p88 v8 hx v47)
    have v49 : ¬ E 44 50 = 1 := (fun hx => p115 v20 hx v38)
    have v50 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v49 hx)
    have v51 : ¬ E 31 50 = 2 := (fun hx => p97 v10 hx v50)
    have v52 : ¬ E 32 50 = 2 := (fun hx => p101 v13 hx v50)
    have v53 : ¬ E 46 50 = 2 := (fun hx => p118 v21 v50 hx)
    have v54 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v53)
    have v55 : ¬ E 32 50 = 1 := (fun hx => p105 v15 hx v54)
    have v56 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v55 v52 hx)
    have v57 : ¬ E 30 50 = 3 := (fun hx => p87 v7 hx v56)
    have v58 : ¬ E 31 50 = 3 := (fun hx => p94 v9 hx v56)
    have v59 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v51 v58)
    have v60 : ¬ E 30 50 = 1 := (fun hx => p85 v6 hx v59)
    have v61 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v60 hx v57)
    have v62 : ¬ E 30 49 = 2 := (fun hx => p91 hx v61 v25)
    have v63 : E 30 49 = 1 := Classical.byContradiction (fun hx => p20 hx v62 v48)
    have v64 : ¬ E 49 51 = 2 := (fun hx => p134 v45 v23 hx)
    have v65 : E 49 51 = 1 := Classical.byContradiction (fun hx => p66 hx v64)
    have v66 : ¬ E 30 51 = 1 := (fun hx => p92 v63 hx v65)
    have v67 : E 30 51 = 2 := Classical.byContradiction (fun hx => p22 v66 hx v41)
    exact p139 v33 v67 v43 v22 v23
  have p183 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (E 34 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : ¬ E 16 51 = 1 := (fun hx => p181 a0 a1 a2 a3 a4 a5 a6 hx)
    exact p182 a0 a1 a2 a3 a4 a5 a6 v0
  have p184 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (E 34 50 = 2) → (¬ E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : ¬ E 45 51 = 1 := (fun hx => p180 a0 a1 a2 a3 a4 a5 hx)
    exact p183 a0 a1 a2 a3 a4 a5 v0
  have p185 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (E 34 50 = 2) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : ¬ E 44 51 = 1 := (fun hx => p179 a0 a1 a2 a3 a4 hx)
    exact p184 a0 a1 a2 a3 a4 v0
  have p186 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (¬ E 34 50 = 2) → (E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v1 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v2 : ¬ E 45 49 = 1 := (fun hx => p112 v0 a3 hx)
    have v3 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v2 hx)
    have v4 : ¬ E 45 51 = 1 := (fun hx => p116 v1 a5 hx)
    have v5 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v4 hx)
    have v6 : ¬ E 49 51 = 1 := (fun hx => p123 a0 a5 hx)
    have v7 : E 49 51 = 2 := Classical.byContradiction (fun hx => p66 v6 hx)
    exact p134 v3 v5 v7
  have p187 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (¬ E 34 50 = 2) → (¬ E 44 51 = 1) → (E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v1 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v2 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v3 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v4 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v5 : ¬ E 45 50 = 2 := (fun hx => p110 v0 a2 hx)
    have v6 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v5)
    have v7 : ¬ E 44 50 = 1 := (fun hx => p115 v1 hx v6)
    have v8 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v7 hx)
    have v9 : ¬ E 47 50 = 2 := (fun hx => p119 v2 v8 hx)
    have v10 : ¬ E 47 51 = 2 := (fun hx => p120 v2 v3 hx)
    have v11 : ¬ E 50 51 = 2 := (fun hx => p126 v8 v3 hx)
    have v12 : ¬ E 47 50 = 1 := (fun hx => p128 v4 v6 hx)
    have v13 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v12 v9)
    have v14 : ¬ E 47 51 = 1 := (fun hx => p129 v4 a6 hx)
    have v15 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v14 v10)
    have v16 : ¬ E 50 51 = 1 := (fun hx => p135 v6 a6 hx)
    have v17 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v16 v11)
    exact p137 v13 v15 v17
  have p188 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (¬ E 34 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6 a7
    have v0 : E 16 30 = 2 := Classical.byContradiction (fun hx => p4 hx)
    have v1 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v2 : E 16 47 = 1 := Classical.byContradiction (fun hx => p9 hx)
    have v3 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v4 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v5 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v6 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v7 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v8 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v9 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v10 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v11 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v12 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v13 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v14 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v15 : ¬ E 47 51 = 1 := (fun hx => p79 v2 a7 hx)
    have v16 : ¬ E 45 50 = 2 := (fun hx => p110 v9 a2 hx)
    have v17 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v16)
    have v18 : ¬ E 44 50 = 1 := (fun hx => p115 v10 hx v17)
    have v19 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v18 hx)
    have v20 : ¬ E 31 50 = 2 := (fun hx => p97 v6 hx v19)
    have v21 : ¬ E 32 50 = 2 := (fun hx => p101 v7 hx v19)
    have v22 : ¬ E 46 50 = 2 := (fun hx => p118 v11 v19 hx)
    have v23 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v22)
    have v24 : ¬ E 32 50 = 1 := (fun hx => p105 v8 hx v23)
    have v25 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v24 v21 hx)
    have v26 : ¬ E 16 50 = 3 := (fun hx => p73 v1 hx v25)
    have v27 : ¬ E 30 50 = 3 := (fun hx => p87 v4 hx v25)
    have v28 : ¬ E 31 50 = 3 := (fun hx => p94 v5 hx v25)
    have v29 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v20 v28)
    have v30 : ¬ E 30 50 = 1 := (fun hx => p85 v3 hx v29)
    have v31 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v30 hx v27)
    have v32 : ¬ E 16 50 = 2 := (fun hx => p71 v0 hx v31)
    have v33 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v32 v26)
    have v34 : ¬ E 50 51 = 1 := (fun hx => p82 v33 a7 hx)
    have v35 : ¬ E 47 50 = 2 := (fun hx => p119 v12 v19 hx)
    have v36 : ¬ E 47 51 = 2 := (fun hx => p120 v12 v13 hx)
    have v37 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v15 v36)
    have v38 : ¬ E 50 51 = 2 := (fun hx => p126 v19 v13 hx)
    have v39 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v34 v38)
    have v40 : ¬ E 47 50 = 1 := (fun hx => p128 v14 v17 hx)
    have v41 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v40 v35)
    exact p137 v41 v37 v39
  have p189 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (¬ E 34 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (¬ E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6 a7
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 17 = 3 := Classical.byContradiction (fun hx => p3 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v5 : E 17 32 = 1 := Classical.byContradiction (fun hx => p14 hx)
    have v6 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v7 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v8 : E 30 33 = 3 := Classical.byContradiction (fun hx => p18 hx)
    have v9 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v10 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v11 : E 32 33 = 1 := Classical.byContradiction (fun hx => p28 hx)
    have v12 : E 32 34 = 1 := Classical.byContradiction (fun hx => p29 hx)
    have v13 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v14 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v15 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v16 : E 33 34 = 3 := Classical.byContradiction (fun hx => p36 hx)
    have v17 : E 33 44 = 1 := Classical.byContradiction (fun hx => p37 hx)
    have v18 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v19 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v20 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v21 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v22 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a5 hx)
    have v23 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 a6 hx)
    have v24 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v25 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v24 hx)
    have v26 : ¬ E 16 51 = 2 := (fun hx => p78 v4 hx v23)
    have v27 : E 16 51 = 3 := Classical.byContradiction (fun hx => p13 a7 v26 hx)
    have v28 : ¬ E 17 51 = 3 := (fun hx => p69 v2 v27 hx)
    have v29 : ¬ E 32 51 = 3 := (fun hx => p74 v3 v27 hx)
    have v30 : ¬ E 32 51 = 2 := (fun hx => p103 v14 hx v23)
    have v31 : E 32 51 = 1 := Classical.byContradiction (fun hx => p35 hx v30 v29)
    have v32 : ¬ E 17 51 = 1 := (fun hx => p83 v5 hx v31)
    have v33 : E 17 51 = 2 := Classical.byContradiction (fun hx => p15 v32 hx v28)
    have v34 : ¬ E 33 51 = 1 := (fun hx => p98 v11 v31 hx)
    have v35 : ¬ E 34 51 = 1 := (fun hx => p99 v12 v31 hx)
    have v36 : ¬ E 33 49 = 1 := (fun hx => p108 v17 hx a0)
    have v37 : ¬ E 45 50 = 2 := (fun hx => p110 v18 a2 hx)
    have v38 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v37)
    have v39 : ¬ E 33 51 = 2 := (fun hx => p111 v18 hx v23)
    have v40 : E 33 51 = 3 := Classical.byContradiction (fun hx => p41 v34 v39 hx)
    have v41 : ¬ E 30 51 = 3 := (fun hx => p89 v8 hx v40)
    have v42 : ¬ E 34 51 = 3 := (fun hx => p107 v16 v40 hx)
    have v43 : E 34 51 = 2 := Classical.byContradiction (fun hx => p45 v35 hx v42)
    have v44 : ¬ E 45 49 = 1 := (fun hx => p112 v19 a3 hx)
    have v45 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v44 hx)
    have v46 : ¬ E 33 49 = 2 := (fun hx => p109 v18 hx v45)
    have v47 : E 33 49 = 3 := Classical.byContradiction (fun hx => p39 v36 v46 hx)
    have v48 : ¬ E 30 49 = 3 := (fun hx => p88 v8 hx v47)
    have v49 : ¬ E 44 50 = 1 := (fun hx => p115 v20 hx v38)
    have v50 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v49 hx)
    have v51 : ¬ E 31 50 = 2 := (fun hx => p97 v10 hx v50)
    have v52 : ¬ E 32 50 = 2 := (fun hx => p101 v13 hx v50)
    have v53 : ¬ E 46 50 = 2 := (fun hx => p118 v21 v50 hx)
    have v54 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v53)
    have v55 : ¬ E 32 50 = 1 := (fun hx => p105 v15 hx v54)
    have v56 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v55 v52 hx)
    have v57 : ¬ E 30 50 = 3 := (fun hx => p87 v7 hx v56)
    have v58 : ¬ E 31 50 = 3 := (fun hx => p94 v9 hx v56)
    have v59 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v51 v58)
    have v60 : ¬ E 30 50 = 1 := (fun hx => p85 v6 hx v59)
    have v61 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v60 hx v57)
    have v62 : ¬ E 30 49 = 2 := (fun hx => p91 hx v61 v25)
    have v63 : E 30 49 = 1 := Classical.byContradiction (fun hx => p20 hx v62 v48)
    have v64 : ¬ E 49 51 = 2 := (fun hx => p134 v45 v23 hx)
    have v65 : E 49 51 = 1 := Classical.byContradiction (fun hx => p66 hx v64)
    have v66 : ¬ E 30 51 = 1 := (fun hx => p92 v63 hx v65)
    have v67 : E 30 51 = 2 := Classical.byContradiction (fun hx => p22 v66 hx v41)
    exact p139 v33 v67 v43 v22 v23
  have p190 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (¬ E 34 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : ¬ E 16 51 = 1 := (fun hx => p188 a0 a1 a2 a3 a4 a5 a6 hx)
    exact p189 a0 a1 a2 a3 a4 a5 a6 v0
  have p191 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (¬ E 34 50 = 2) → (¬ E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : ¬ E 45 51 = 1 := (fun hx => p187 a0 a1 a2 a3 a4 a5 hx)
    exact p190 a0 a1 a2 a3 a4 a5 v0
  have p192 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → (¬ E 34 50 = 2) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : ¬ E 44 51 = 1 := (fun hx => p186 a0 a1 a2 a3 a4 hx)
    exact p191 a0 a1 a2 a3 a4 v0
  have p193 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (E 34 49 = 1) → False := by
    intro a0 a1 a2 a3
    have v0 : ¬ E 34 50 = 2 := (fun hx => p185 a0 a1 a2 a3 hx)
    exact p192 a0 a1 a2 a3 v0
  have p194 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 49 = 1) → (E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v1 : ¬ E 45 49 = 1 := (fun hx => p114 v0 a0 hx)
    have v2 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v1 hx)
    have v3 : ¬ E 45 51 = 1 := (fun hx => p116 v0 a4 hx)
    have v4 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v3 hx)
    have v5 : ¬ E 49 51 = 1 := (fun hx => p123 a0 a4 hx)
    have v6 : E 49 51 = 2 := Classical.byContradiction (fun hx => p66 v5 hx)
    exact p134 v2 v4 v6
  have p195 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v1 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v2 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v3 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v4 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v5 : ¬ E 45 50 = 2 := (fun hx => p110 v0 a2 hx)
    have v6 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v5)
    have v7 : ¬ E 44 50 = 1 := (fun hx => p115 v1 hx v6)
    have v8 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v7 hx)
    have v9 : ¬ E 47 50 = 2 := (fun hx => p119 v2 v8 hx)
    have v10 : ¬ E 47 51 = 2 := (fun hx => p120 v2 v3 hx)
    have v11 : ¬ E 50 51 = 2 := (fun hx => p126 v8 v3 hx)
    have v12 : ¬ E 47 50 = 1 := (fun hx => p128 v4 v6 hx)
    have v13 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v12 v9)
    have v14 : ¬ E 47 51 = 1 := (fun hx => p129 v4 a5 hx)
    have v15 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v14 v10)
    have v16 : ¬ E 50 51 = 1 := (fun hx => p135 v6 a5 hx)
    have v17 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v16 v11)
    exact p137 v13 v15 v17
  have p196 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 16 30 = 2 := Classical.byContradiction (fun hx => p4 hx)
    have v1 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v2 : E 16 47 = 1 := Classical.byContradiction (fun hx => p9 hx)
    have v3 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v4 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v5 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v6 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v7 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v8 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v9 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v10 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v11 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v12 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v13 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v14 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v15 : ¬ E 47 51 = 1 := (fun hx => p79 v2 a6 hx)
    have v16 : ¬ E 45 50 = 2 := (fun hx => p110 v9 a2 hx)
    have v17 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v16)
    have v18 : ¬ E 44 50 = 1 := (fun hx => p115 v10 hx v17)
    have v19 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v18 hx)
    have v20 : ¬ E 31 50 = 2 := (fun hx => p97 v6 hx v19)
    have v21 : ¬ E 32 50 = 2 := (fun hx => p101 v7 hx v19)
    have v22 : ¬ E 46 50 = 2 := (fun hx => p118 v11 v19 hx)
    have v23 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v22)
    have v24 : ¬ E 32 50 = 1 := (fun hx => p105 v8 hx v23)
    have v25 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v24 v21 hx)
    have v26 : ¬ E 16 50 = 3 := (fun hx => p73 v1 hx v25)
    have v27 : ¬ E 30 50 = 3 := (fun hx => p87 v4 hx v25)
    have v28 : ¬ E 31 50 = 3 := (fun hx => p94 v5 hx v25)
    have v29 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v20 v28)
    have v30 : ¬ E 30 50 = 1 := (fun hx => p85 v3 hx v29)
    have v31 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v30 hx v27)
    have v32 : ¬ E 16 50 = 2 := (fun hx => p71 v0 hx v31)
    have v33 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v32 v26)
    have v34 : ¬ E 50 51 = 1 := (fun hx => p82 v33 a6 hx)
    have v35 : ¬ E 47 50 = 2 := (fun hx => p119 v12 v19 hx)
    have v36 : ¬ E 47 51 = 2 := (fun hx => p120 v12 v13 hx)
    have v37 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v15 v36)
    have v38 : ¬ E 50 51 = 2 := (fun hx => p126 v19 v13 hx)
    have v39 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v34 v38)
    have v40 : ¬ E 47 50 = 1 := (fun hx => p128 v14 v17 hx)
    have v41 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v40 v35)
    exact p137 v41 v37 v39
  have p197 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (¬ E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5 a6
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 17 = 3 := Classical.byContradiction (fun hx => p3 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v5 : E 17 32 = 1 := Classical.byContradiction (fun hx => p14 hx)
    have v6 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v7 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v8 : E 30 33 = 3 := Classical.byContradiction (fun hx => p18 hx)
    have v9 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v10 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v11 : E 32 33 = 1 := Classical.byContradiction (fun hx => p28 hx)
    have v12 : E 32 34 = 1 := Classical.byContradiction (fun hx => p29 hx)
    have v13 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v14 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v15 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v16 : E 33 34 = 3 := Classical.byContradiction (fun hx => p36 hx)
    have v17 : E 33 44 = 1 := Classical.byContradiction (fun hx => p37 hx)
    have v18 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v19 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v20 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v21 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a4 hx)
    have v22 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 a5 hx)
    have v23 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v24 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v23 hx)
    have v25 : ¬ E 16 51 = 2 := (fun hx => p78 v4 hx v22)
    have v26 : E 16 51 = 3 := Classical.byContradiction (fun hx => p13 a6 v25 hx)
    have v27 : ¬ E 17 51 = 3 := (fun hx => p69 v2 v26 hx)
    have v28 : ¬ E 32 51 = 3 := (fun hx => p74 v3 v26 hx)
    have v29 : ¬ E 32 51 = 2 := (fun hx => p103 v14 hx v22)
    have v30 : E 32 51 = 1 := Classical.byContradiction (fun hx => p35 hx v29 v28)
    have v31 : ¬ E 17 51 = 1 := (fun hx => p83 v5 hx v30)
    have v32 : E 17 51 = 2 := Classical.byContradiction (fun hx => p15 v31 hx v27)
    have v33 : ¬ E 33 51 = 1 := (fun hx => p98 v11 v30 hx)
    have v34 : ¬ E 34 51 = 1 := (fun hx => p99 v12 v30 hx)
    have v35 : ¬ E 33 49 = 1 := (fun hx => p108 v17 hx a0)
    have v36 : ¬ E 45 50 = 2 := (fun hx => p110 v18 a2 hx)
    have v37 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v36)
    have v38 : ¬ E 33 51 = 2 := (fun hx => p111 v18 hx v22)
    have v39 : E 33 51 = 3 := Classical.byContradiction (fun hx => p41 v33 v38 hx)
    have v40 : ¬ E 30 51 = 3 := (fun hx => p89 v8 hx v39)
    have v41 : ¬ E 34 51 = 3 := (fun hx => p107 v16 v39 hx)
    have v42 : E 34 51 = 2 := Classical.byContradiction (fun hx => p45 v34 hx v41)
    have v43 : ¬ E 45 49 = 1 := (fun hx => p114 v19 a0 hx)
    have v44 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v43 hx)
    have v45 : ¬ E 33 49 = 2 := (fun hx => p109 v18 hx v44)
    have v46 : E 33 49 = 3 := Classical.byContradiction (fun hx => p39 v35 v45 hx)
    have v47 : ¬ E 30 49 = 3 := (fun hx => p88 v8 hx v46)
    have v48 : ¬ E 44 50 = 1 := (fun hx => p115 v19 hx v37)
    have v49 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v48 hx)
    have v50 : ¬ E 31 50 = 2 := (fun hx => p97 v10 hx v49)
    have v51 : ¬ E 32 50 = 2 := (fun hx => p101 v13 hx v49)
    have v52 : ¬ E 46 50 = 2 := (fun hx => p118 v20 v49 hx)
    have v53 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v52)
    have v54 : ¬ E 32 50 = 1 := (fun hx => p105 v15 hx v53)
    have v55 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v54 v51 hx)
    have v56 : ¬ E 30 50 = 3 := (fun hx => p87 v7 hx v55)
    have v57 : ¬ E 31 50 = 3 := (fun hx => p94 v9 hx v55)
    have v58 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v50 v57)
    have v59 : ¬ E 30 50 = 1 := (fun hx => p85 v6 hx v58)
    have v60 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v59 hx v56)
    have v61 : ¬ E 30 49 = 2 := (fun hx => p91 hx v60 v24)
    have v62 : E 30 49 = 1 := Classical.byContradiction (fun hx => p20 hx v61 v47)
    have v63 : ¬ E 49 51 = 2 := (fun hx => p134 v44 v22 hx)
    have v64 : E 49 51 = 1 := Classical.byContradiction (fun hx => p66 hx v63)
    have v65 : ¬ E 30 51 = 1 := (fun hx => p92 v62 hx v64)
    have v66 : E 30 51 = 2 := Classical.byContradiction (fun hx => p22 v65 hx v40)
    exact p139 v32 v66 v42 v21 v22
  have p198 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : ¬ E 16 51 = 1 := (fun hx => p196 a0 a1 a2 a3 a4 a5 hx)
    exact p197 a0 a1 a2 a3 a4 a5 v0
  have p199 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 49 = 1) → (¬ E 44 51 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : ¬ E 45 51 = 1 := (fun hx => p195 a0 a1 a2 a3 a4 hx)
    exact p198 a0 a1 a2 a3 a4 v0
  have p200 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → (¬ E 34 49 = 1) → False := by
    intro a0 a1 a2 a3
    have v0 : ¬ E 44 51 = 1 := (fun hx => p194 a0 a1 a2 a3 hx)
    exact p199 a0 a1 a2 a3 v0
  have p201 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (E 33 50 = 2) → False := by
    intro a0 a1 a2
    have v0 : ¬ E 34 49 = 1 := (fun hx => p193 a0 a1 a2 hx)
    exact p200 a0 a1 a2 v0
  have p202 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (¬ E 33 50 = 2) → (E 44 51 = 1) → False := by
    intro a0 a1 a2 a3
    have v0 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v1 : ¬ E 45 49 = 1 := (fun hx => p114 v0 a0 hx)
    have v2 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v1 hx)
    have v3 : ¬ E 45 51 = 1 := (fun hx => p116 v0 a3 hx)
    have v4 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v3 hx)
    have v5 : ¬ E 49 51 = 1 := (fun hx => p123 a0 a3 hx)
    have v6 : E 49 51 = 2 := Classical.byContradiction (fun hx => p66 v5 hx)
    exact p134 v2 v4 v6
  have p203 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 44 51 = 1) → (E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v3 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v4 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a3 hx)
    have v5 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v6 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v7 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v6 hx)
    have v8 : ¬ E 45 49 = 1 := (fun hx => p114 v2 a0 hx)
    have v9 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v8 hx)
    have v10 : ¬ E 47 51 = 2 := (fun hx => p120 v3 v4 hx)
    have v11 : ¬ E 47 51 = 1 := (fun hx => p129 v5 a4 hx)
    have v12 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v11 v10)
    have v13 : ¬ E 45 50 = 2 := (fun hx => p132 v9 hx v7)
    have v14 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v13)
    have v15 : ¬ E 44 50 = 1 := (fun hx => p115 v2 hx v14)
    have v16 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v15 hx)
    have v17 : ¬ E 47 50 = 2 := (fun hx => p119 v3 v16 hx)
    have v18 : ¬ E 50 51 = 2 := (fun hx => p126 v16 v4 hx)
    have v19 : ¬ E 47 50 = 1 := (fun hx => p128 v5 v14 hx)
    have v20 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v19 v17)
    have v21 : ¬ E 50 51 = 1 := (fun hx => p135 v14 a4 hx)
    have v22 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v21 v18)
    exact p137 v20 v12 v22
  have p204 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 30 = 2 := Classical.byContradiction (fun hx => p4 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 47 = 1 := Classical.byContradiction (fun hx => p9 hx)
    have v5 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v6 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v7 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v8 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v9 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v10 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v11 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v12 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v13 : E 44 47 = 2 := Classical.byContradiction (fun hx => p48 hx)
    have v14 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a3 hx)
    have v15 : E 45 47 = 1 := Classical.byContradiction (fun hx => p54 hx)
    have v16 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v17 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v16 hx)
    have v18 : ¬ E 47 51 = 1 := (fun hx => p79 v4 a5 hx)
    have v19 : ¬ E 45 49 = 1 := (fun hx => p114 v11 a0 hx)
    have v20 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v19 hx)
    have v21 : ¬ E 47 51 = 2 := (fun hx => p120 v13 v14 hx)
    have v22 : E 47 51 = 0 := Classical.byContradiction (fun hx => p62 hx v18 v21)
    have v23 : ¬ E 45 50 = 2 := (fun hx => p132 v20 hx v17)
    have v24 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v23)
    have v25 : ¬ E 44 50 = 1 := (fun hx => p115 v11 hx v24)
    have v26 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v25 hx)
    have v27 : ¬ E 31 50 = 2 := (fun hx => p97 v8 hx v26)
    have v28 : ¬ E 32 50 = 2 := (fun hx => p101 v9 hx v26)
    have v29 : ¬ E 46 50 = 2 := (fun hx => p118 v12 v26 hx)
    have v30 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v29)
    have v31 : ¬ E 32 50 = 1 := (fun hx => p105 v10 hx v30)
    have v32 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v31 v28 hx)
    have v33 : ¬ E 16 50 = 3 := (fun hx => p73 v3 hx v32)
    have v34 : ¬ E 30 50 = 3 := (fun hx => p87 v6 hx v32)
    have v35 : ¬ E 31 50 = 3 := (fun hx => p94 v7 hx v32)
    have v36 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v27 v35)
    have v37 : ¬ E 30 50 = 1 := (fun hx => p85 v5 hx v36)
    have v38 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v37 hx v34)
    have v39 : ¬ E 16 50 = 2 := (fun hx => p71 v2 hx v38)
    have v40 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v39 v33)
    have v41 : ¬ E 50 51 = 1 := (fun hx => p82 v40 a5 hx)
    have v42 : ¬ E 47 50 = 2 := (fun hx => p119 v13 v26 hx)
    have v43 : ¬ E 50 51 = 2 := (fun hx => p126 v26 v14 hx)
    have v44 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v41 v43)
    have v45 : ¬ E 47 50 = 1 := (fun hx => p128 v15 v24 hx)
    have v46 : E 47 50 = 0 := Classical.byContradiction (fun hx => p61 hx v45 v42)
    exact p137 v46 v22 v44
  have p205 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → (¬ E 16 51 = 1) → False := by
    intro a0 a1 a2 a3 a4 a5
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 17 = 3 := Classical.byContradiction (fun hx => p3 hx)
    have v3 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v4 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v5 : E 17 32 = 1 := Classical.byContradiction (fun hx => p14 hx)
    have v6 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v7 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v8 : E 30 33 = 3 := Classical.byContradiction (fun hx => p18 hx)
    have v9 : E 31 32 = 3 := Classical.byContradiction (fun hx => p23 hx)
    have v10 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v11 : E 32 33 = 1 := Classical.byContradiction (fun hx => p28 hx)
    have v12 : E 32 34 = 1 := Classical.byContradiction (fun hx => p29 hx)
    have v13 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v14 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v15 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v16 : E 33 34 = 3 := Classical.byContradiction (fun hx => p36 hx)
    have v17 : E 33 44 = 1 := Classical.byContradiction (fun hx => p37 hx)
    have v18 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v19 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v20 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v21 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a3 hx)
    have v22 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 a4 hx)
    have v23 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v24 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v23 hx)
    have v25 : ¬ E 16 51 = 2 := (fun hx => p78 v4 hx v22)
    have v26 : E 16 51 = 3 := Classical.byContradiction (fun hx => p13 a5 v25 hx)
    have v27 : ¬ E 17 51 = 3 := (fun hx => p69 v2 v26 hx)
    have v28 : ¬ E 32 51 = 3 := (fun hx => p74 v3 v26 hx)
    have v29 : ¬ E 32 51 = 2 := (fun hx => p103 v14 hx v22)
    have v30 : E 32 51 = 1 := Classical.byContradiction (fun hx => p35 hx v29 v28)
    have v31 : ¬ E 17 51 = 1 := (fun hx => p83 v5 hx v30)
    have v32 : E 17 51 = 2 := Classical.byContradiction (fun hx => p15 v31 hx v27)
    have v33 : ¬ E 33 51 = 1 := (fun hx => p98 v11 v30 hx)
    have v34 : ¬ E 34 51 = 1 := (fun hx => p99 v12 v30 hx)
    have v35 : ¬ E 33 49 = 1 := (fun hx => p108 v17 hx a0)
    have v36 : ¬ E 33 51 = 2 := (fun hx => p111 v18 hx v22)
    have v37 : E 33 51 = 3 := Classical.byContradiction (fun hx => p41 v33 v36 hx)
    have v38 : ¬ E 30 51 = 3 := (fun hx => p89 v8 hx v37)
    have v39 : ¬ E 34 51 = 3 := (fun hx => p107 v16 v37 hx)
    have v40 : E 34 51 = 2 := Classical.byContradiction (fun hx => p45 v34 hx v39)
    have v41 : ¬ E 45 49 = 1 := (fun hx => p114 v19 a0 hx)
    have v42 : E 45 49 = 2 := Classical.byContradiction (fun hx => p56 v41 hx)
    have v43 : ¬ E 33 49 = 2 := (fun hx => p109 v18 hx v42)
    have v44 : E 33 49 = 3 := Classical.byContradiction (fun hx => p39 v35 v43 hx)
    have v45 : ¬ E 30 49 = 3 := (fun hx => p88 v8 hx v44)
    have v46 : ¬ E 45 50 = 2 := (fun hx => p132 v42 hx v24)
    have v47 : E 45 50 = 1 := Classical.byContradiction (fun hx => p57 hx v46)
    have v48 : ¬ E 44 50 = 1 := (fun hx => p115 v19 hx v47)
    have v49 : E 44 50 = 2 := Classical.byContradiction (fun hx => p51 v48 hx)
    have v50 : ¬ E 31 50 = 2 := (fun hx => p97 v10 hx v49)
    have v51 : ¬ E 32 50 = 2 := (fun hx => p101 v13 hx v49)
    have v52 : ¬ E 46 50 = 2 := (fun hx => p118 v20 v49 hx)
    have v53 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v52)
    have v54 : ¬ E 32 50 = 1 := (fun hx => p105 v15 hx v53)
    have v55 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v54 v51 hx)
    have v56 : ¬ E 30 50 = 3 := (fun hx => p87 v7 hx v55)
    have v57 : ¬ E 31 50 = 3 := (fun hx => p94 v9 hx v55)
    have v58 : E 31 50 = 1 := Classical.byContradiction (fun hx => p27 hx v50 v57)
    have v59 : ¬ E 30 50 = 1 := (fun hx => p85 v6 hx v58)
    have v60 : E 30 50 = 2 := Classical.byContradiction (fun hx => p21 v59 hx v56)
    have v61 : ¬ E 30 49 = 2 := (fun hx => p91 hx v60 v24)
    have v62 : E 30 49 = 1 := Classical.byContradiction (fun hx => p20 hx v61 v45)
    have v63 : ¬ E 49 51 = 2 := (fun hx => p134 v42 v22 hx)
    have v64 : E 49 51 = 1 := Classical.byContradiction (fun hx => p66 hx v63)
    have v65 : ¬ E 30 51 = 1 := (fun hx => p92 v62 hx v64)
    have v66 : E 30 51 = 2 := Classical.byContradiction (fun hx => p22 v65 hx v38)
    exact p139 v32 v66 v40 v21 v22
  have p206 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 44 51 = 1) → (¬ E 45 51 = 1) → False := by
    intro a0 a1 a2 a3 a4
    have v0 : ¬ E 16 51 = 1 := (fun hx => p204 a0 a1 a2 a3 a4 hx)
    exact p205 a0 a1 a2 a3 a4 v0
  have p207 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (¬ E 33 50 = 2) → (¬ E 44 51 = 1) → False := by
    intro a0 a1 a2 a3
    have v0 : ¬ E 45 51 = 1 := (fun hx => p203 a0 a1 a2 a3 hx)
    exact p206 a0 a1 a2 a3 v0
  have p208 : (E 44 49 = 1) → (¬ E 31 49 = 2) → (¬ E 33 50 = 2) → False := by
    intro a0 a1 a2
    have v0 : ¬ E 44 51 = 1 := (fun hx => p202 a0 a1 a2 hx)
    exact p207 a0 a1 a2 v0
  have p209 : (E 44 49 = 1) → (¬ E 31 49 = 2) → False := by
    intro a0 a1
    have v0 : ¬ E 33 50 = 2 := (fun hx => p201 a0 a1 hx)
    exact p208 a0 a1 v0
  have p210 : (E 44 49 = 1) → False := by
    intro a0
    have v0 : ¬ E 31 49 = 2 := (fun hx => p178 a0 hx)
    exact p209 a0 v0
  have p211 : (¬ E 44 49 = 1) → (E 44 51 = 1) → False := by
    intro a0 a1
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v3 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v4 : E 16 48 = 1 := Classical.byContradiction (fun hx => p10 hx)
    have v5 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v6 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v7 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v8 : E 44 48 = 1 := Classical.byContradiction (fun hx => p49 hx)
    have v9 : E 44 49 = 2 := Classical.byContradiction (fun hx => p50 a0 hx)
    have v10 : E 45 46 = 2 := Classical.byContradiction (fun hx => p53 hx)
    have v11 : E 45 48 = 2 := Classical.byContradiction (fun hx => p55 hx)
    have v12 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v13 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v12 hx)
    have v14 : ¬ E 45 51 = 1 := (fun hx => p116 v7 a1 hx)
    have v15 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v14 hx)
    have v16 : ¬ E 48 51 = 1 := (fun hx => p121 v8 a1 hx)
    have v17 : ¬ E 44 50 = 2 := (fun hx => p122 v9 hx v13)
    have v18 : E 44 50 = 1 := Classical.byContradiction (fun hx => p51 hx v17)
    have v19 : ¬ E 45 50 = 1 := (fun hx => p115 v7 v18 hx)
    have v20 : E 45 50 = 2 := Classical.byContradiction (fun hx => p57 v19 hx)
    have v21 : ¬ E 16 50 = 2 := (fun hx => p77 v3 hx v20)
    have v22 : ¬ E 32 50 = 2 := (fun hx => p102 v5 hx v20)
    have v23 : ¬ E 50 51 = 1 := (fun hx => p125 v18 a1 hx)
    have v24 : ¬ E 46 50 = 2 := (fun hx => p127 v10 v20 hx)
    have v25 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v24)
    have v26 : ¬ E 32 50 = 1 := (fun hx => p105 v6 hx v25)
    have v27 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v26 v22 hx)
    have v28 : ¬ E 16 50 = 3 := (fun hx => p73 v2 hx v27)
    have v29 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v21 v28)
    have v30 : ¬ E 48 50 = 1 := (fun hx => p80 v4 v29 hx)
    have v31 : ¬ E 48 50 = 2 := (fun hx => p130 v11 v20 hx)
    have v32 : E 48 50 = 0 := Classical.byContradiction (fun hx => p63 hx v30 v31)
    have v33 : ¬ E 48 51 = 2 := (fun hx => p131 v11 v15 hx)
    have v34 : E 48 51 = 0 := Classical.byContradiction (fun hx => p64 hx v16 v33)
    have v35 : ¬ E 50 51 = 2 := (fun hx => p136 v20 v15 hx)
    have v36 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v23 v35)
    exact p138 v32 v34 v36
  have p212 : (¬ E 44 49 = 1) → (¬ E 44 51 = 1) → False := by
    intro a0 a1
    have v0 : E 1 49 = 1 := Classical.byContradiction (fun hx => p1 hx)
    have v1 : E 1 50 = 1 := Classical.byContradiction (fun hx => p2 hx)
    have v2 : E 16 17 = 3 := Classical.byContradiction (fun hx => p3 hx)
    have v3 : E 16 30 = 2 := Classical.byContradiction (fun hx => p4 hx)
    have v4 : E 16 32 = 3 := Classical.byContradiction (fun hx => p5 hx)
    have v5 : E 16 33 = 1 := Classical.byContradiction (fun hx => p6 hx)
    have v6 : E 16 34 = 1 := Classical.byContradiction (fun hx => p7 hx)
    have v7 : E 16 45 = 2 := Classical.byContradiction (fun hx => p8 hx)
    have v8 : E 16 48 = 1 := Classical.byContradiction (fun hx => p10 hx)
    have v9 : E 17 32 = 1 := Classical.byContradiction (fun hx => p14 hx)
    have v10 : E 30 31 = 1 := Classical.byContradiction (fun hx => p16 hx)
    have v11 : E 30 32 = 3 := Classical.byContradiction (fun hx => p17 hx)
    have v12 : E 30 33 = 3 := Classical.byContradiction (fun hx => p18 hx)
    have v13 : E 30 48 = 1 := Classical.byContradiction (fun hx => p19 hx)
    have v14 : E 31 34 = 3 := Classical.byContradiction (fun hx => p24 hx)
    have v15 : E 31 44 = 2 := Classical.byContradiction (fun hx => p25 hx)
    have v16 : E 32 33 = 1 := Classical.byContradiction (fun hx => p28 hx)
    have v17 : E 32 34 = 1 := Classical.byContradiction (fun hx => p29 hx)
    have v18 : E 32 44 = 2 := Classical.byContradiction (fun hx => p30 hx)
    have v19 : E 32 45 = 2 := Classical.byContradiction (fun hx => p31 hx)
    have v20 : E 32 46 = 1 := Classical.byContradiction (fun hx => p32 hx)
    have v21 : E 33 34 = 3 := Classical.byContradiction (fun hx => p36 hx)
    have v22 : E 33 45 = 2 := Classical.byContradiction (fun hx => p38 hx)
    have v23 : E 34 45 = 1 := Classical.byContradiction (fun hx => p42 hx)
    have v24 : E 44 45 = 1 := Classical.byContradiction (fun hx => p46 hx)
    have v25 : E 44 46 = 2 := Classical.byContradiction (fun hx => p47 hx)
    have v26 : E 44 49 = 2 := Classical.byContradiction (fun hx => p50 a0 hx)
    have v27 : E 44 51 = 2 := Classical.byContradiction (fun hx => p52 a1 hx)
    have v28 : E 45 46 = 2 := Classical.byContradiction (fun hx => p53 hx)
    have v29 : E 45 48 = 2 := Classical.byContradiction (fun hx => p55 hx)
    have v30 : ¬ E 49 50 = 1 := (fun hx => p68 v0 v1 hx)
    have v31 : E 49 50 = 2 := Classical.byContradiction (fun hx => p65 v30 hx)
    have v32 : ¬ E 31 49 = 2 := (fun hx => p96 v15 hx v26)
    have v33 : ¬ E 32 49 = 2 := (fun hx => p100 v18 hx v26)
    have v34 : ¬ E 46 49 = 2 := (fun hx => p117 v25 v26 hx)
    have v35 : E 46 49 = 1 := Classical.byContradiction (fun hx => p59 hx v34)
    have v36 : ¬ E 32 49 = 1 := (fun hx => p104 v20 hx v35)
    have v37 : E 32 49 = 3 := Classical.byContradiction (fun hx => p33 v36 v33 hx)
    have v38 : ¬ E 16 49 = 3 := (fun hx => p72 v4 hx v37)
    have v39 : ¬ E 30 49 = 3 := (fun hx => p86 v11 hx v37)
    have v40 : ¬ E 44 50 = 2 := (fun hx => p122 v26 hx v31)
    have v41 : E 44 50 = 1 := Classical.byContradiction (fun hx => p51 hx v40)
    have v42 : ¬ E 45 50 = 1 := (fun hx => p115 v24 v41 hx)
    have v43 : E 45 50 = 2 := Classical.byContradiction (fun hx => p57 v42 hx)
    have v44 : ¬ E 16 50 = 2 := (fun hx => p77 v7 hx v43)
    have v45 : ¬ E 32 50 = 2 := (fun hx => p102 v19 hx v43)
    have v46 : ¬ E 33 50 = 2 := (fun hx => p110 v22 hx v43)
    have v47 : ¬ E 49 51 = 2 := (fun hx => p124 v26 v27 hx)
    have v48 : E 49 51 = 1 := Classical.byContradiction (fun hx => p66 hx v47)
    have v49 : ¬ E 46 50 = 2 := (fun hx => p127 v28 v43 hx)
    have v50 : E 46 50 = 1 := Classical.byContradiction (fun hx => p60 hx v49)
    have v51 : ¬ E 32 50 = 1 := (fun hx => p105 v20 hx v50)
    have v52 : E 32 50 = 3 := Classical.byContradiction (fun hx => p34 v51 v45 hx)
    have v53 : ¬ E 16 50 = 3 := (fun hx => p73 v4 hx v52)
    have v54 : E 16 50 = 1 := Classical.byContradiction (fun hx => p12 hx v44 v53)
    have v55 : ¬ E 33 50 = 1 := (fun hx => p75 v5 v54 hx)
    have v56 : E 33 50 = 3 := Classical.byContradiction (fun hx => p40 v55 v46 hx)
    have v57 : ¬ E 34 50 = 1 := (fun hx => p76 v6 v54 hx)
    have v58 : ¬ E 48 50 = 1 := (fun hx => p80 v8 v54 hx)
    have v59 : ¬ E 30 50 = 3 := (fun hx => p87 v11 hx v52)
    have v60 : ¬ E 34 50 = 3 := (fun hx => p106 v21 v56 hx)
    have v61 : E 34 50 = 2 := Classical.byContradiction (fun hx => p44 v57 hx v60)
    have v62 : ¬ E 34 49 = 2 := (fun hx => p113 hx v61 v31)
    have v63 : ¬ E 48 50 = 2 := (fun hx => p130 v29 v43 hx)
    have v64 : E 48 50 = 0 := Classical.byContradiction (fun hx => p63 hx v58 v63)
    have v65 : ¬ E 45 49 = 2 := (fun hx => p132 hx v43 v31)
    have v66 : E 45 49 = 1 := Classical.byContradiction (fun hx => p56 hx v65)
    have v67 : ¬ E 34 49 = 1 := (fun hx => p112 v23 hx v66)
    have v68 : E 34 49 = 3 := Classical.byContradiction (fun hx => p43 v67 v62 hx)
    have v69 : ¬ E 31 49 = 3 := (fun hx => p95 v14 hx v68)
    have v70 : E 31 49 = 1 := Classical.byContradiction (fun hx => p26 hx v32 v69)
    have v71 : ¬ E 30 49 = 1 := (fun hx => p84 v10 hx v70)
    have v72 : E 30 49 = 2 := Classical.byContradiction (fun hx => p20 v71 hx v39)
    have v73 : ¬ E 16 49 = 2 := (fun hx => p70 v3 hx v72)
    have v74 : E 16 49 = 1 := Classical.byContradiction (fun hx => p11 hx v73 v38)
    have v75 : ¬ E 16 51 = 1 := (fun hx => p81 v74 hx v48)
    have v76 : ¬ E 30 50 = 2 := (fun hx => p91 v72 hx v31)
    have v77 : E 30 50 = 1 := Classical.byContradiction (fun hx => p21 hx v76 v59)
    have v78 : ¬ E 45 51 = 1 := (fun hx => p133 v66 hx v48)
    have v79 : E 45 51 = 2 := Classical.byContradiction (fun hx => p58 v78 hx)
    have v80 : ¬ E 16 51 = 2 := (fun hx => p78 v7 hx v79)
    have v81 : E 16 51 = 3 := Classical.byContradiction (fun hx => p13 v75 v80 hx)
    have v82 : ¬ E 17 51 = 3 := (fun hx => p69 v2 v81 hx)
    have v83 : ¬ E 32 51 = 3 := (fun hx => p74 v4 v81 hx)
    have v84 : ¬ E 32 51 = 2 := (fun hx => p103 v19 hx v79)
    have v85 : E 32 51 = 1 := Classical.byContradiction (fun hx => p35 hx v84 v83)
    have v86 : ¬ E 17 51 = 1 := (fun hx => p83 v9 hx v85)
    have v87 : E 17 51 = 2 := Classical.byContradiction (fun hx => p15 v86 hx v82)
    have v88 : ¬ E 33 51 = 1 := (fun hx => p98 v16 v85 hx)
    have v89 : ¬ E 34 51 = 1 := (fun hx => p99 v17 v85 hx)
    have v90 : ¬ E 33 51 = 2 := (fun hx => p111 v22 hx v79)
    have v91 : E 33 51 = 3 := Classical.byContradiction (fun hx => p41 v88 v90 hx)
    have v92 : ¬ E 30 51 = 3 := (fun hx => p89 v12 hx v91)
    have v93 : ¬ E 34 51 = 3 := (fun hx => p107 v21 v91 hx)
    have v94 : E 34 51 = 2 := Classical.byContradiction (fun hx => p45 v89 hx v93)
    have v95 : ¬ E 48 51 = 2 := (fun hx => p131 v29 v79 hx)
    have v96 : ¬ E 50 51 = 2 := (fun hx => p136 v43 v79 hx)
    have v97 : ¬ E 30 51 = 2 := (fun hx => p139 v87 hx v94 v27 v79)
    have v98 : E 30 51 = 1 := Classical.byContradiction (fun hx => p22 hx v97 v92)
    have v99 : ¬ E 48 51 = 1 := (fun hx => p90 v13 v98 hx)
    have v100 : E 48 51 = 0 := Classical.byContradiction (fun hx => p64 hx v99 v95)
    have v101 : ¬ E 50 51 = 1 := (fun hx => p93 v77 v98 hx)
    have v102 : E 50 51 = 0 := Classical.byContradiction (fun hx => p67 hx v101 v96)
    exact p138 v64 v100 v102
  have p213 : (¬ E 44 49 = 1) → False := by
    intro a0
    have v0 : ¬ E 44 51 = 1 := (fun hx => p211 a0 hx)
    exact p212 a0 v0
  have p214 : False := by
    have v0 : ¬ E 44 49 = 1 := (fun hx => p210 hx)
    exact p213 v0
  exact p214

/-- The local chart and triangle constraints force these five physical spokes. -/
theorem fiveSpokes (E : Edge) (g : Good E) (d : Inputs E) :
    E 17 51 = 2 ∧ E 30 51 = 2 ∧ E 34 51 = 2 ∧ E 44 51 = 2 ∧ E 45 51 = 2 := by
  apply Classical.byContradiction
  intro h
  exact contradictionOfCap E g d (fun a b c f k => h ⟨a, b, c, f, k⟩)

#print axioms fiveSpokes

end K58.S42
