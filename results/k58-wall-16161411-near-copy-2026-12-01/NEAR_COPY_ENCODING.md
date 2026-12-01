# Row 06861a3d (16,16,14,11): exact decode, Theorem-C near-copy family, one 600 s run

## Outcome

**Row `06861a3df60c…` is still OPEN.** One controlled direct run of the strengthened formula at
600 s came back UNKNOWN (native CaDiCaL 2.1.2, seed 0, `-t 600`, no conflict cap). No truncated
trace was kept (the 918 MB partial DRAT was deleted). One **subcase** of the row is refuted with a
DRAT-verified proof: *no colouring consistent with this row can have three of the vertices
18…32 each colour‑1‑adjacent to all 15 vertices of the pinned set M* (see §4).

## 1. The parent is reproduced byte-exactly

```
gluing.host(58)  +  gluing.units(Family((16,16,14,11),("T","U","-","-"),
                       arm=1, mark_position=0, marked_size=15,
                       marked_kind="T", root_position=7), [0,0,0])
  + dense.marked_threshold(fam, fixed, bound=7, tables=True, total_critical=True, full_root=False)
```
serialised with `pysat.formula.CNF.to_file` gives
`90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae`, 3,493,016 bytes,
19,533 vars, 184,335 clauses — identical to the frozen first-tier parent. Composition:
134,995 host clauses + 438 units + 48,902 auxiliary (31 guard cards, 2 requirement cards).
`work/build_split.py` rebuilds it and asserts the SHA. Every auxiliary variable therefore has
exact provenance; nothing below is inferred from the row00457 family.

## 2. Exact structure (all of this is unit-pinned, no solving involved)

Vertices: root 0; colour classes A={1..16} (colour 0, T‑template), B={17..32} (colour 1,
U‑template), C={33..46} (colour 2, free), D={47..57} (colour 3, free).

* Root 0: `deg_0(0)=16` on A, `deg_1(0)=16` on B, `deg_2(0)=14` on C, `deg_3(0)=11` on D — all 57
  root edges pinned.
* **Marked set** `M = {0,1,3,7,12} ∪ {33,34,35,36,37} ∪ {47,48,49,50,51}`, |M| = 15, a T‑template
  in colours {0,2,3}. `N_1(17) = M` exactly, so **`deg_1(17) = 15`**: vertex 17 is colour‑1‑critical
  and *no other vertex has any pinned critical colour*.
* M's internal degree vector is (5,5,4) in {0,2,3} for every member; M has no colour‑1 internal edge.
* Free (undetermined) edges per class pair: A‑B 240/256, A‑C 204/224, A‑D 156/176, B‑C 219/224,
  B‑D 171/176, C‑C 81/91, C‑D 129/154, D‑D 45/55. Level‑0 propagation of the parent fixes 1,813
  variables; no auxiliary literal is decided.
* Guards: 31 of them (`g_x`, x ∈ A∪B∖{17}); `g_x → at least 14 of x`'s free same-colour edges to the
  other three classes. `bound = 14`, `|cand| = 41` for all x except **x ∈ {1,3,7,12}** (M∩A), which
  have `bound = 10, |cand| = 30` because 4 of their colour‑0 edges into C∪D are already pinned.
  Vertex 17 gets **no guard**: its ticket is automatic (`needed` drops to 0).
* Consequence: the ledger `charge = 7` is decremented twice by the encoder. The frozen first-tier
  parent actually asserts `atleast(6; {g_18..g_32})` **and** `atleast(6; all 31 guards)`, not 7.
  The dense threshold for this profile would be 4. Anyone comparing "charge 7" runs must use 6/6.
* Consequence: the row's demand is "≥ 6 of the 15 vertices 18…32 are colour‑1‑critical", i.e. each
  needs ≥14 colour‑1 edges into the 41 vertices A∪C∪D.

## 3. What Theorem C can and cannot do here

`K58.theoremC` (lean/K58/TheoremC.lean, axiom‑clean) needs four c‑critical vertices, pairwise
non‑c‑joined, three of which meet `N_c(x0)` in ≥15 points.

* The 16‑subset device of the row00457 family (`|Z|=16`, both neighbourhoods ≥15 inside Z, hence
  overlap ≥14, then the attachment bound caps the overlap at 14) has **no 16‑set to stand on here**:
  the only completely pinned critical neighbourhood in this row has size **15** (`N_1(17)=M`).
  "≥15 of a 15‑set" degenerates to full containment, so the family is `M ⊆ N_1(x)`, not 16
  fifteen‑subsets. That is the precise reason the row00457 near‑copy clause family does not transfer.
* It does transfer at the root: `N_1(0)=B` and `N_0(0)=A` are 16‑sets. But the pairwise‑non‑c
  hypothesis is only automatic inside B (the U‑template has **no** colour‑1 internal edge, so every
  4‑subset of B is admissible). Inside A the non‑1 graph has maximum clique **5** (e.g.
  {1,3,6,7,12}); C/D pairs are undetermined, so those instantiations need the extra edge literals.
* Sharp structural number for the second‑sender geometry: the maximum independent set of A's
  colour‑1 graph is **5**. A colour‑1‑critical x ∈ B therefore has at most 5 colour‑1 neighbours
  in A and needs ≥ 10 inside C∪D. In row00457 the second sender's neighbourhood sat mostly inside
  one 16‑class; here it provably cannot, which is why "copy the placement" has no analogue.
* Attachment bound (axiom‑clean) applied with u=17 (`deg_1(17)=15`) gives, for every x ∈ B∖{17} and
  γ = colour(17,x): `|M ∩ N_1(x)| ≤ deg_1(x) − deg_γ(17) + 11 ≤ 27 − deg_γ(17)`. Since
  `deg_0+deg_2+deg_3 = 42`, at least one γ has `deg_γ(17) ≥ 14`, so every x joined to 17 in such a
  colour is barred from being a full copy. This is a real but weak constraint; it is not encoded.

## 4. The encoded family and the one bounded run

`work/build_split.py` builds, from the reproduced parent, a **conservative extension**: 41+41+42
fresh indicators (`f ↔ |N_c(u) ∩ Z| ≥ 15`, both directions; Z = B with c=1, Z = A with c=0,
Z = M with c=1), 11,824 definition clauses, and 32,800 Theorem‑C at‑most‑two clauses
`¬f_u ∨ ¬f_v ∨ ¬f_w ∨ e(u,v,c) ∨ e(u,w,c) ∨ e(v,w,c)` (the three edge literals void the
instantiation when a pair *is* c‑coloured). Hashes:

| file | SHA-256 | clauses |
| --- | --- | --- |
| `work/P.cnf` (parent) | `90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae` | 184,335 |
| `work/PD.cnf` (parent+defs) | `3043ef08ebf4e6c9ddee6ee36ade36fac1162413f6b869e33c8d26fba9abec7f` | 196,159 |
| `work/PF.cnf` (parent+defs+family) | `4ac3ed5d0b48077f6216074ba0f7f11e9f9f447d8bc8a7ba485fea1ae83ce0a1` | 228,959 |

The family clauses are **not** propagation‑implied: UP on parent+defs with the negation of a
B‑triple clause finds no conflict (checked), so this family cannot be folded into a DRAT proof of the
bare parent. Composing it with Theorem C is a valid *mathematical* argument (definitions are a
conservative extension, at‑most‑two is Theorem C), but it is **not** a drat‑trim checkable proof of
the parent, and no ledger change follows from it.

**The one bounded run.** `cadical --seed=0 -t 600` on `work/PF.cnf`, wall 600.01 s, user 599.09 s,
max RSS 138 MB → `c UNKNOWN`, exit 0. OPEN. Not retried, not lengthened.

**Certified subcase.** `work/PF-subcase-B3.cnf` = `PF.cnf` + units `19628 19629 19630`
(= `f_18, f_19, f_20` true, i.e. 18, 19 and 20 each colour‑1‑adjacent to all of M;
SHA-256 `deb7398f0ed5aef40dd36268f179c0ba7bcda70c3cb4af82406dfa3e61341de4`).
CaDiCaL: `s UNSATISFIABLE` in 0.10 s. `drat-trim` (built here from
`results/joint-clause-case0-2026-11-27/package/tools/drat-trim.c`, `gcc -O2`) says
`s VERIFIED`, core = 10 of 228,962 clauses and 1 of 8,574 lemmas, 0.148 s, 0 RAT lemmas.
This is a genuine subcase refutation: it needs no Theorem C (the three indicators are exact
equivalences on fresh variables). It is **not** a row exclusion and must not be counted in the
ledger; the frozen cover (11,585 OPEN / 101,594 CERTIFIED) is untouched.

## 5. What a smarter next attempt should use

1. The row's real bound is **6/6**, not 7, and 17 contributes a free ticket — any independent
   re-derivation must reproduce `bound-1`.
2. The only fully pinned critical neighbourhood is `N_1(17)=M` (size 15). Any 16‑set argument must
   *extend* M by one vertex w and then treat the 16 fifteen‑subsets of M∪{w}; the useful derived
   clause is `|N_1(x) ∩ (M∪{w})| ≥ 15 → |N_1(x) ∩ M| ≥ 14`, and the attachment bound kills the
   case `deg_γ(17) ≥ 14`. Encoding degree indicators for 17 (3 cardinality guards over ~41
   literals) is the cheapest untried extension of this family.
3. The A‑side is the real bottleneck: max independent set 5 in A's colour‑1 graph forces ≥10
   colour‑1 edges from every critical B‑vertex into the 25 free vertices C∪D. A counting attack on
   the C∪D capacity (with the 6‑of‑15 and 6‑of‑31 requirements) is the natural next theorem, not
   another cap.

Files: `work/` (scripts `rebuild2.py`, `decode2.py`, `struct.py`, `build_split.py`, `up.py`,
`decodetab.py`; artefacts `P.cnf`, `PD.cnf`, `PF.cnf`, `PF-subcase-B3.cnf`, `subcase-B3.drat`,
`guards.json`, `units.json`, `hashes.json`, `PF.log`), `tools/drat-trim` (compiled here).
