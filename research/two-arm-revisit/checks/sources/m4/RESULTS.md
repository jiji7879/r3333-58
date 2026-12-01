# D4 — soundness and exactness audit of the two-arm instance L6 (14+14)

Member m4, swarm `smx4t4hl6`. No heavy solving: one 48,088-conflict CaDiCaL run as
an end-to-end control. Everything else is exact computation.

**Verdict in one line.** At 14+14 every one of the ten families of
`tools/enc.py` is implied by the branch, and the encoder is clause-for-clause
identical to a from-the-definitions encoder I wrote independently — so `L6` is a
genuine relaxation and its `UNSAT` does close what it is claimed to close. But the
reach is much smaller than the brief states, and one of the two templates is worth
nothing: **`L6` `UNSAT` on `T^-` closes the uniform child of 7 of the 381 rows;
`L6` `UNSAT` on `U^-` closes 0 of them.** "`U^-` corresponds to 73 of the 381 rows"
is a stratum count, not a reach.

---

## 1. Branch, hypotheses, and what the instance is a projection of

Branch (`review/PROFILE_15141414_STATE.md` §1): a triangle-free 4-edge-colouring of
`K_58` with a root `r` of colour-degree profile `(15,14,14,14)`;
`A = N_0(r)`, `|A| = 15`, `B = N_1(r)`, `C = N_2(r)`, `D = N_3(r)`, `|.| = 14`,
`X = B ∪ C ∪ D`, `m(x) = |N_0(x) ∩ A|`.

Two hypotheses, both *extra* to the profile (`WALL_..._SWARM.md` §33):

* **criticality** — all fifteen points of `A` are 0-critical, equivalently the
  charge `s_0 = 15`;
* **uniformity** — `m(x) ≤ 5` for every `x ∈ X`.

`K58.uniform_child` (kernel-checked in the repo) derives from those two and
`|V| = 58` that `d_0(a) = 15` for every `a ∈ A` and `m(x) = 5` for every `x ∈ X`.
I re-derived both directions of the arithmetic myself (`audit/covlaw.py`):

* all fifteen critical: `Σ_{a∈A}(d_0(a)-1) = 15·14 = 210 = 42·5`, and the
  interface identity `Σ_{x∈X} m(x) = Σ_{a∈A}(d_0(a)-1)` forces `m ≡ 5`;
* the two rows whose marked class has size 16 pin `d_0(q) = 16`, giving
  `Σ_a (d_0(a)-1) ≥ 15 + 14·14 = 211 > 210`, so such an object *must* have some
  `m(x) ≥ 6` — it has no uniform child.

`L6` is the restriction to `A ∪ B ∪ C` of the branch hypothesis, with `A`'s
internal 3-colouring fixed to one labelled representative of one template.

## 2. Independent encoder, and the exact differential

`audit/defs.py` is my own encoder, written from the branch definition (symbolic
variables `('w',x,a,f)`, `('q',x,y,f)`, no shared code with `enc.py`). It emits
each family together with the one-line reason it is true of a branch object.
`audit/diffenc.py` compares it with `tools/enc.py` at 14+14 with all families:

| check | result |
|---|---|
| interface (`p cnf 34846 114385`) | enc.py's integer numbering decoded through the `cell`/`pairs` dicts `build()` itself returns, so the decoding cannot be circular; 1680 cell + 1330 pair variables, all distinct |
| literal clause families (`onehot`, `I`, `pair`, `pairuniq`, `armT`, `crossT`, `C3`) | **55,776 clauses, all distinct, identical as multisets. 0 mismatches.** |
| cardinality families (`Z`, `C1`, `C1sum`, `C2`) | **202 bounds; identical multiset of (tag, literal list, k).** 7 gadget shapes: `(13,5) (14,5) (14,10) (15,5) (15,10) (28,10) (28,19)` |
| clause census vs `results/two-arm-interface/README.md` §2 | reproduces 2 940 / 12 964 / 2 940 / 37 665 / 22 050 / 7 980 / 2 184 / 7 644 / 18 018 = 114 385 |

The literal-clause identity is the whole structural content: it says the arm
module, the cross-arm module, the six-point clauses, the pair rule and the
word-family `I` are *literally* the ones the definitions give, for every pair,
triple and six-set — not "morally" the same.

`audit/cardaudit.py` then checks each of the 7 emitted cardinality gadgets against
the bound it encodes, in both directions, with the auxiliary numbering *discovered*
rather than assumed (a pass is therefore a proof):

* **completeness** (every assignment with at most `k` of the literals true extends
  to the gadget): exhaustive and symbolic — the candidate extension is
  `s[i][j] = "≥ j of the first i"`, and each clause is checked over *all*
  prefix-count trajectories consistent with `≤ k` true. 0 failures on all 7.
* **soundness** (no assignment with `k+1` true extends): by unit propagation from
  the violating set, **exhaustively over all `C(n,k+1)` violating sets** for
  `(13,5) 1716`, `(14,5) 3003`, `(14,10) 364`, `(15,5) 5005`, `(15,10) 1365`;
  for the two 28-literal shapes `(28,10)`, `(28,19)` over 3 000 random violating
  sets each (`C(28,11) = 21 474 180` is out of reach by enumeration). 0 failures.
  The general case is covered by the propagation lemma: from the clauses one gets
  `s[i][j] ⟹ (≥ j of the first i are true)` and `(≥ j of the first i)` forces
  `s[i][j]`, so the `(k+1)`-st true literal `l_i` has `s[i-1][k]` forced and the
  clause `(¬l_i ∨ ¬s[i-1][k])` is falsified.

`audit/control.py` is the end-to-end control (the "clause-by-clause check that a
known model behaves as the independent checker says"):

```
rebuilt L3 = {Z,I,C1,C1sum,pair,pairuniq,C2,C3} at 14+14
  p cnf 34846 104557   sha256 00d0ca95d6ab826220835905c4cbe7ac17ea3a2b493756520c1d40d5b594a7f7
  cadical 2.1.2 -t 240  ->  s SATISFIABLE, 48 088 conflicts, ~4 s
decoded through enc.py's own dicts: 28 words, 378 pair colours
(1) MY from-the-definitions constraint set:  0 of 43 008 clauses violated,
                                             0 of 202 bounds violated
(2) the two omitted families:                armT 116, crossT 338 violations
(3) m8's model.check_two_arm on the same model:
    "T: monochromatic triangle inside an arm" 116,
    "T: monochromatic cross-arm triangle"     338     -- exact agreement with (2)
```

So an actual model of the encoder's CNF is accepted by an encoder written only
from the definitions, and two independent checkers classify its defects
identically. (`README` §3 quotes 107 / 242 for the *earlier* witness
`wit/rung3.wit`; this is a different model of the same instance — the `wit/`
directory is now empty, so the recorded witness is not available for re-checking.)

## 3. The template

`audit/tpl.py` (`model.template_colours(15, twisted)`):

| | `T^-` (`twisted=True`) | `U^-` (`twisted=False`, never used by enc.py) |
|---|---|---|
| proper 3-colouring of `K_15`, monochromatic triangles | 0 | 0 |
| `|Aut|` | **2** | **10** |
| isomorphic to the frozen artifact (file colours `0,1,2` → campaign `1,2,3`) | `artifacts/k15_template_Tminus_aut2_m4.col` **yes** | `k15_template_Uminus_aut10_m4.col` **yes** |
| words (five zeros, each colour-`f` part `f`-independent) | **254 628** | **254 088** |
| part-size profile | `(4,3,3)×162306, (4,4,2)×63504, (5,3,2)×25020, (5,4,1)×3780, (5,5,0)×18` | `162090 / 63180 / 25020 / 3780 / 18` |

`T^-` is **not** isomorphic to the `U^-` artifact. The census and the profile match
`WALL_..._SWARM.md` exactly (254 628 / the five part sizes), by an independent
program, so `enc.py`'s hardcoded `twisted=True` really is the `T^-` template of the
record. The `WLOG` for fixing one labelled representative is labelling invariance of
the formula, not a transitivity statement: any automorphism of the whole colouring
carries `A`'s labelling to any other of the same isomorphism class.

I did **not** re-verify the classification `K58.Classified 15` ("exactly two
isomorphism classes of triangle-free 3-colourings of `K_15`"). What I verified is
that the two named ones exist, are non-isomorphic, and have the automorphism orders
their artifact names claim.

## 4. The coverage law, and the truncation caveat — one correction

`audit/covlaw.py`. Derivation (`Z`, `I`, `C1`, `C1sum`, `C2`, `C3`, `armT`,
`crossT` are all consequences of these steps):

1. no colour-0 edge inside `A` (`r,a,a'` would be a 0-triangle), so `K(A)` is
   3-coloured with colours `{1,2,3}` and `s_B(a) + s_C(a) + s_D(a) = 14`;
2. **mixture** `|N_f(x) ∩ N_g(u)| ≤ 5` for `f ≠ g`: on `S = N_f(x) ∩ N_g(u)` no
   edge has colour `f` (with `x`) or `g` (with `u`), so `S` is 2-coloured and
   `R(3,3) = 6` bounds it by 5. Machine-checked on all **15** verified triangle-free
   4-colourings in `artifacts/`: maximum exactly **5**, zero violations
   (`n = 15…50`) — the bound is tight but never exceeded, so it cannot cut a
   genuine object;
3. `s_P(a) ≤ 5` and `t_P(x) = |N_0(x) ∩ P| ≤ 5` (mixture with `u = r`, `f = 0`,
   `g = ` the arm colour) → `C1` upper bounds and `C2`;
4. with `d_0(a) = 15`: `s_P(a) ∈ {4,5}` and `s_B(a) + s_C(a) ∈ {9,10}`.

**Truncation.** For an `(nB, nC = k)` instance the modelled `C`-slots are a
`k`-subset `C' ⊂ C`, so with `s_P = s_P(a)`:

```
s_B + s_C' = 14 - s_D - s_{C\C'}  >= 14 - 5 - (14-k) = k - 5
s_C'       = 14 - s_D - s_{C\C'} - s_B >= 14 - 5 - (14-k) - 5 = k - 10
```

At `k = 14` this is exactly the complete-arm law (`sum ≥ 9`, each `≥ 4`). **For
`k < 14` the record's caveat is not the valid bound**: `WALL`/`README` state
`s_B + s_C ≥ 14 - min(5,k)`, which at `k = 12` is `9` while the valid bound is `7`.
The record's version is *stronger* than the truth and would be an over-constraint.

Counting guard: `Σ_a (s_B+s_C)(a) = 5(nB+nC)` over 15 positions, so demanding
`s_B+s_C ≥ 9` everywhere needs `nB+nC ≥ 27`. At `(14,12)` the available total is
`5·26 = 130 < 135` — UNSAT by arithmetic alone, no solving needed (this is m3's
"130 < 135"). `enc.py` guards `C1sum` to exactly `nB = nC = 14`, so it never emits
that contradiction. But **the per-column lower bound is emitted at every
`nC ≥ 4`, and it is not implied for `k < 14`** (`4 > k-10`). Consequence, stated
plainly: **any run of `enc.py` at `(nB,nC) ≠ (14,14)` is not a relaxation of the
branch** — it is strictly stronger than the true projection — so **no verdict at
`(14,12)`, including the recorded CaDiCaL 2.68 M-conflict/600 s run, says anything
about the branch**, in either direction. A `SAT` there is still informative
(it would satisfy the weaker true projection); an `UNSAT` there is worthless.

## 5. Scope: exactly which branch(es) an `L6` decision closes

Prefix the hypotheses: `H_X` = profile `(15,14,14,14)` at `r`, `A` a labelled
representative of template `X`, all fifteen points of `A` 0-critical, `m ≡ 5`.
`L6_X` `UNSAT` ⟹ `H_X` is empty (by §2, §4).

Census, re-computed by me directly from the frozen ledger
`.scratch/k58/case-ledger.jsonl.gz`, profile `[15,14,14,14]` — 381 rows, all `OPEN`
(`audit/ledger.txt`):

| stratum | arm | threshold / hypothesis | rows | marked class 15 / 16 |
|---|---|---|---|---|
| 15-arm is `T15` | 0 | 15 — `s_0 ≥ 15` | **9** | 7 / 2 |
| 15-arm is `T15` | 1 | 1 — `s_1 ≥ 1` | **299** | 280 / 19 |
| 15-arm is `U15` | 0 | 3 — `s_0 ≥ 3` | **9** | 7 / 2 |
| 15-arm is `U15` | 1 | 5 — `s_1 ≥ 5` | **64** | 58 / 6 |

`308 = 9 + 299` (`T---`, `(15,1,1,1)`) and `73 = 9 + 64` (`U---`, `(3,5,5,5)`),
matching `PROFILE_15141414_STATE.md` §1 and `smwrmwgf7/m11/w/obligations.md` §1.

A row is closed by refuting `H_X` only if the row's hypothesis **implies** `H_X`
(row ⟹ branch; refuting the stronger statement does not refute the weaker one).

* **`T^-`.** The 9 charge-15 rows impose `s_0 ≥ 15`, and `|A| = 15`, so `s_0 = 15`
  — all fifteen arm points critical — and their arm pin is `T15`. In the uniform
  child they therefore imply `H_{T15}`. Rows 0–6 (marked class 15) have a
  non-empty uniform child: **closed by `L6_{T^-}` UNSAT**. Rows 7–8 (marked class
  16) have *no* uniform child at all (`211 > 210`, §1): already empty on that
  side, so they close too. **7 rows closed, and 9 rows' uniform children end up
  closed; the `some-six` child of all 9 is untouched.**
  The other 299 `T15` rows impose only `s_1 ≥ 1`: the arithmetic admits
  `(s_0,s_1,s_2,s_3) = (0,1,14,14)`, so they do not imply `H_{T15}`. Not closed.
* **`U^-`.** The 9 `U15`/arm-0 rows impose only `s_0 ≥ 3`; `s_0 = 3` is not
  `s_0 = 15`, so they do **not** imply `H_{U15}`. The 64 `U15`/arm-1 rows impose
  `s_1 ≥ 5` and no lower bound on `s_0`. **`L6_{U^-}` UNSAT closes 0 of the 381
  rows.** It does close the `U15` half of the branch *statement* (which is what
  `WALL` §17 asks both templates for), but no emitted obligation.

So: "`U^-` corresponds to 73 of the 381 rows" is true only as a count of the
`U---` stratum. As a statement about what an `L6@U^-` decision decides it is
**false**: the touch set is empty. This agrees with `WALL` §33 correction 1 and
`obligations.md` §5b, which I re-derived from the ledger rather than taking on
trust. Note also that closing rows 0–6 requires only `T^-`: those rows pin the
15-arm as `T15`, so the `U^-` half of the branch is not needed for any row.

**Families that are NOT implied** (would void a closure): at 14+14 I found **none**.
Every one of `Z, I, pair, pairuniq, C1, C1sum, C2, C3, armT, crossT` is implied
under `H_X`, with three caveats that are caveats about *where* the formula may be
used, not about the formula itself:

1. `C1`'s lower bounds and `C1sum` need `d_0(a) = 15`, i.e. the criticality
   hypothesis. On the bare profile they are false. So `L6` closes the
   *uniform fully-sending* branch, not the profile.
2. the per-column lower bound is not implied at truncated sizes (§4), so
   `(nB,nC) ≠ (14,14)` runs are not relaxations;
3. `C3` is derivable from `armT` and `R(3,3) = 6`, so it is implied but redundant
   given `armT` (`README` §3 measures that it changes nothing).

What `L6` deliberately does **not** contain (harmless: a weaker formula can only
make `UNSAT` stronger): every constraint involving the third arm `D`, the
"one in each arm" triangles, and anything coupling `D`'s slots.

**What a `SAT` model of `L6` would and would not be.** It is not a `K_58`
colouring (the third arm is projected out), so `SAT` would kill the two-arm
argument only; it would not by itself produce an object.

## 6. Not verified here

* `K58.Classified 15` (the two-class classification of the `K_15` template) — not
  re-proved; only the two named classes and their `|Aut|` were checked (§3).
* The kernel lemmas themselves (`K58.uniform_child`, `K58.mixture`,
  `K58.interface_count`) — I re-derived their statements by hand and checked
  `mixture` numerically on 15 colourings; I did not rebuild the Lean development.
* The *semantics* of the 381 rows' pins: I read the census from the ledger's own
  fields (`root_kinds`, `arm`, `charge`, `marked_size`) and used the reading of
  `charge` as the arm threshold documented in `obligations.md` §1 / `PROFILE` §1.
  That the pins fix the root's four classes, the arm templates, one marked sender
  and one placement is taken from `obligations.md` §1, not machine-checked here.
* The `some-six` child: nothing in this audit speaks to it.

## 7. Files and exact commands

```
audit/defs.py        from-the-definitions encoder (families + reasons)
audit/diffenc.py     exact clause/bound differential vs tools/enc.py
audit/cardaudit.py   the 7 cardinality gadgets, both directions
audit/covlaw.py      coverage law, mixture calibration, truncation, counting guards
audit/tpl.py         template validity, |Aut|, artifact isomorphism, word census
audit/control.py     end-to-end control (rebuild L3, solve, check by both checkers)
audit/ledger.txt     the 381-row census, from the frozen ledger
audit/rung3_rebuilt.out   the CaDiCaL log (48 088 conflicts)
audit/control.json   sha256 of the rebuilt instance
```

```bash
A=.ultramath/smx4t4hl6/m4/audit; M=.ultramath/smwrmwgf7/m8/tools
cd $A
PYTHONPATH=../../../../$M python3 diffenc.py     # exact differential, 0 mismatches
PYTHONPATH=../../../../$M python3 cardaudit.py    # all 7 shapes exact, both ways
python3 covlaw.py                                 # law, mixture, truncation, counts
PYTHONPATH=../../../../$M python3 tpl.py          # 254628 / 254088, |Aut| 2 / 10
PYTHONPATH=../../../../$M python3 control.py      # one cadical run, 240 s cap
```
