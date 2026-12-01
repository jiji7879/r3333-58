# m2 / direction d4 (proof-first: hard necessary conditions) — results

Object: the (14,7)+XT rung of the two-arm ladder, T and U templates.
All work in `.ultramath/smx4ztpw5/m2/`.  Nothing in the repo, nothing in another member's dir, was modified.

## 0. Baseline re-verified by an independent rebuild

`tools/enc.py` with default arguments (xt=True, module=True, extra=False, no sort) at
`--template k15_template_Tminus_aut2_m4.col --slots 14,7` reproduces the coordinator's
instance byte for byte:

    cnf/MY_A_T_14_7.cnf  p cnf 8993 33597
    sha256 = 6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d

which is exactly the hash quoted in the task.  Same recipe on the U template gives

    cnf/MY_A_U_14_7.cnf  p cnf 8993 33597
    sha256 = b259eadb6fc8e41f970d68da1b847603d55fbfe16f701136c6ed255529f55897

(the coordinator only quoted the T hash; this is my rebuild of U, not a comparison).
Family counts of the T instance reproduce the recorded decomposition exactly:
(1) 6405 + (2) 2205 + (3) 2775 + (4) 11130 + (T) 1197 + (XT) 2793 + (E5) 3507 + (E6) 3585 = 33597.
Word universe (`tools/pairsearch.build_words`): |W| = 254628 (T), 254088 (U), matching
the baseline's wcount figures, so my reading of the word semantics agrees with m4's.

## 1. Main result: the relaxation lattice at k=7 (both templates)

Each instance below was built by the same encoder, and I checked by literal clause-set
inclusion that its clauses are a *subset* of the clauses of `MY_A_T_14_7.cnf` for the
three subset rows (so its satisfiability is a statement about a sub-instance of the
coordinator's exact instance — no soundness argument needed):

| instance | clauses | subset of base | result |
|---|---|---|---|
| R  = (1)+(2)+(3)+(4)+E5+E6      | 29607 | yes | **SAT** (kissat, 0.2 s) |
| S1 = base − (XT)                | 30804 | yes | **SAT** (kissat, ≤63 s) |
| S2 = base − (T)                 | 32400 | yes | **SAT** (kissat, ≤63 s) |
| base = (1)…(4)+(T)+(XT)+E5+E6   | 33597 | —   | unsolved (see §2) |
| RE = base+extras − (T)−(XT)     | 89481 | no (has E1,E2,E2b,E3,E4) | **SAT** |

Models: `out/R_{T,U}_14_7.kissat.out`, `out/S1T_{T,U}_14_7.kissat.out`,
`out/S2T_{T,U}_14_7.kissat.out`, `out/RE_T_14_7.kissat.out` (all from `kissat -q`).
CNFs: `cnf/R_*.cnf`, `cnf/S1T_*.cnf`, `cnf/S2T_*.cnf`, `cnf/RE_*.cnf` (+ sha256 in §5).

**Corollary 1 (structure of any possible proof).** At k=7 neither (T) nor (XT) is
redundant: dropping XT leaves a satisfiable instance (S1), dropping T leaves a satisfiable
instance (S2).  Therefore a proof of the rung has to use the two families *jointly*, and
any argument that only uses the words with their per-pair compatibility, the coverage
family (3) and even the branch-implied degree caps E1/E2/E2b/E3/E4 (that is RE) cannot
decide the rung: RE is satisfiable for T.  In particular a profile-orbit cover is only
sound if the pinned instances keep both (T) and (XT) — a "relaxed" profile cover that
drops either family would be proving a satisfiable statement.

**Corollary 2 (the obstruction is joint pair-colour consistency).** I fed each of the
seven SAT models above through `tools/check.py`, which decodes only the words and re-solves
the pair-colouring stage from scratch with its own encoding.  In *every* case the pair
stage is UNSAT:

    R_T, R_U, S1T_T, S1T_U, S2T_T, S2T_U, RE_T  ->  "PAIR STAGE UNSAT under my own
    from-scratch encoding" (each with exactly that one failure: W1, W2, C1, E5, E6 all
    hold for these models), i.e. the 21 words of each model admit no edge colouring of
    K_21 with no monochromatic triple (T+XT).

So the pairwise-necessary condition ("for every pair some colour with disjoint M-parts")
is easy and satisfied, while the *joint* condition is what fails, and it fails robustly
across both templates and three different relaxations.  This is the exact place where the
rung's difficulty sits, and it is why words-and-counting arguments (coverage columns,
deficiency profiles, degree caps) cannot close it.

**Witness sanity filter (my own third implementation).** I wrote `tools/defcheck.py`, a
definition-level checker that shares no code with `enc.py`/`check.py` and works directly on
the decoded witness files (words + pair colours), checking W1 (five 0s), W2 (f-independence
in the template), C1 (per-arm column counts: <= 5, and five 4s + ten 5s on a 14-arm),
P (pair colours present exactly once per pair, legal, disjoint M-parts), T+XT (no
monochromatic triple), E5, E6 — one pass over all pairs and triples of slots:

    python3 tools/defcheck.py wit/*.json      ->  12/12 witnesses, failures=0 each

So k <= 6 really is SAT at the definition level, under a checker that is independent of
both m4's `check.py` and the encoder, and E5/E6 hold on all 12 witnesses.

**Corollary 3 (E1 is redundant).** Exhaustive computation of the independence number of each
of the three colour graphs of both templates (all 2^15 vertex subsets) gives
alpha(colour 0) = alpha(colour 1) = alpha(colour 2) = 5, T and U alike.  Combined with
family (2) ("M_f(x) is f-independent in the template") this *implies* E1 (`|M_f(x)| <= 5`,
f = 1,2,3), so E1 adds no constraint to any instance that keeps (2); it only costs
encoding size.  The load-bearing extras are E2/E2b/E3 (`d_f <= 16`, which follows from
R(3,3,3) = 17: the colour-f neighbourhood of a vertex uses only the other three colours
and carries no monochromatic triangle, so it has at most 16 vertices) and E4 (vacuous at
k=7, see Corollary 4); E5/E6 are part of the base instance, not extras.

**Corollary 4 (E4 is vacuous at k=7).** E4 asks |N_0(a) ∩ B| + |N_0(a) ∩ C'| >= k−5 = 2 for
every a in A.  Family (3) already forces |N_0(a) ∩ B| >= 4 on the 14-slot arm, so every E4
clause is implied; the coordinator's note that the valid floor is k−5 (not the invalid
per-short-arm 4) is therefore not exploitable at this rung in either direction.

Related measurement from the baseline data (not mine): the exact compatible domain
S(B) of the 14 known pinned B arms has |S| = 11046…20195 words (`armset_*_*.json`),
so the 19/19 UNSAT results there are *not* an empty-domain effect either; they too come
from jointness.

## 2. Negative measurements on direct CDCL (no verdict, nothing claimed)

Instances and caps (one solver at a time; proofs deleted after the run as instructed):

| instance | solver | cap | outcome | proof size |
|---|---|---|---|---|
| `cnf/BS_T_14_7.cnf` (base + sound lex sort inside each arm; 9278 vars, 38423 cls) | kissat 4.x | 240 s | UNKNOWN (killed at cap) | binary DRAT 1.9 GB, deleted |
| same | cadical 2.1.2 `--no-binary` | 300 s | UNKNOWN (killed at cap) | text DRAT 3.8 GB, deleted |
| `cnf/XS_T_14_7.cnf` (base + extras E1,E2,E2b,E3,E4 + lex sort both arms; 39261 vars, 98297 cls) | kissat 4.x | 600 s | UNKNOWN (killed at cap) | binary DRAT 3.9 GB, deleted |
| `cnf/XS_U_14_7.cnf` (same recipe, U template; sha256 cb55b013…ef8757) | cadical 2.1.2 | 300 s | UNKNOWN (killed at cap) | binary DRAT 1.4 GB, deleted |
| `cnf/BS_U_14_7.cnf` (base + lex sort, U template) | kissat 4.x | 400 s | UNKNOWN (killed at cap) | no proof written |

None of these is a verdict.  They only say that the direct route does not fall to these
solvers at these caps on this 4-core shared VM, consistent with the baseline's
"k=7 direct UNKNOWN".

## 3. Exact residual statement

Residual gap, stated exactly: decide the satisfiability of

  * T: `A_T_14_7.cnf`, p cnf 8993 33597, sha256 6b7cdcd6…7b3a0d
  * U: `A_U_14_7.cnf`, p cnf 8993 33597, sha256 b259eadb…f55897 (my rebuild)

with a DRAT-verified UNSAT or an independently checked model.  Everything above pins the
remaining difficulty to one place: the joint pair-colouring (T)+(XT) over the 21 words.
A cover/pinning decomposition therefore must be *complete over the words* and must keep
both families; conversely no word-level or counting-level relaxation can be closed.

## 4. Reproduction

    PY=python3; K=.../.scratch/satcheck/bin/kissat; C=/opt/lean/bin/cadical
    cd tools
    $PY - <<'EOF'   # rebuild base + relaxation lattice
    import enc
    T='k15_template_Tminus_aut2_m4.col'; U='k15_template_Uminus_aut10_m4.col'
    for tag,tm in (('T',T),('U',U)):
        enc.build(tm,[14,7],xt=True,module=True,extra=False,out=f'../cnf/MY_A_{tag}_14_7.cnf')
        enc.build(tm,[14,7],xt=False,module=False,extra=False,out=f'../cnf/R_{tag}_14_7.cnf')
        enc.build(tm,[14,7],xt=False,module=True, extra=False,out=f'../cnf/S1T_{tag}_14_7.cnf')
        enc.build(tm,[14,7],xt=True, module=False,extra=False,out=f'../cnf/S2T_{tag}_14_7.cnf')
        enc.build(tm,[14,7],xt=False,module=False,extra=True, out=f'../cnf/RE_{tag}_14_7.cnf')
    enc.build(T,[14,7],xt=True,module=True,extra=False,sort_blocks=[(0,14),(14,21)],out='../cnf/BS_T_14_7.cnf')
    enc.build(T,[14,7],xt=True,module=True,extra=True,sort_blocks=[(0,14),(14,21)],out='../cnf/XS_T_14_7.cnf')
    EOF
    for f in R_T_14_7 R_U_14_7 S1T_T_14_7 S1T_U_14_7 S2T_T_14_7 S2T_U_14_7 RE_T_14_7; do
      timeout 200 $K -q ../cnf/$f.cnf > ../out/$f.kissat.out; done          # all rc=10
    for f in R_T_14_7 S1T_T_14_7 S2T_T_14_7 RE_T_14_7; do
      timeout 200 $PY check.py $T 14,7 ../out/$f.kissat.out; done            # PAIR STAGE UNSAT
    # clause-set inclusion: tools/subset_check.py (see §5)

## 5. Files and hashes

    cnf/MY_A_T_14_7.cnf   6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d
    cnf/MY_A_U_14_7.cnf   b259eadb6fc8e41f970d68da1b847603d55fbfe16f701136c6ed255529f55897
    cnf/R_T_14_7.cnf      9ec0eb5bda600ebe33fefeceadb2c4b2f7189af4f4e0f86ff8a05821e4ebfea6
## 5. Files and hashes

    cnf/MY_A_T_14_7.cnf   6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d
    cnf/MY_A_U_14_7.cnf   b259eadb6fc8e41f970d68da1b847603d55fbfe16f701136c6ed255529f55897
    cnf/R_T_14_7.cnf      9ec0eb5bda600ebe33fefeceadb2c4b2f7189af4f4e0f86ff8a05821e4ebfea6
    cnf/R_U_14_7.cnf      5314cfc2451e0cb5b94f72afc8de33642bf7df0975c4118c3145aef28280b9d0
    cnf/S1T_T_14_7.cnf    dbb342cc030308bf12ac6fed5c8103b708176ccdd3666fef12e5655fcf099ee6
    cnf/S2T_T_14_7.cnf    f489bfec6def8f6a4c343bb25d82d7b969aeee4bb9f0c603cc9ded293e58f7c5
    cnf/S1T_U_14_7.cnf    64261de960cddda7169131725ac608c86b9aef20250b878bacb03a7d3c0953e1
    cnf/S2T_U_14_7.cnf    581b5a697b935b22e8f234872e9b7a3573a1374060d39233c4048e073cb811e2
    cnf/BS_T_14_7.cnf     b8f598c953a8b5281d48ebf5aa9bf7da6e2d116bbf330c0f797469b60d5f56b4
    cnf/XS_T_14_7.cnf     22cd55f831d8180f791d02f44b073c6b8d0bcd24614cc96d0648a7f137b984ae
    cnf/XS_U_14_7.cnf     cb55b013eeb7bdf6686a68d96b3b854eb541ee91dd3f3f269585655308ef8757
    cnf/BS_U_14_7.cnf     12666dc189fd1a70ac06a60a7593ba923cde6dceb64c626002e481db4557dacd
    out/*.kissat.out      solver logs (models for the SAT rows)

Clause-set inclusions checked mechanically (`tools/subset_check.py`):
`R_T ⊆ MY_A_T`, `S1T_T ⊆ MY_A_T`, `S2T_T ⊆ MY_A_T`, `S1T_U ⊆ MY_A_U` — all True.

## 6. What this implies for the other routes (board-useful)

* d1 (countermodel search): word-space search alone is hopeless — the pair stage must be
  re-solved after each word change, and `check.py`'s from-scratch pair stage (336 vars for
  a fixed word set) is the natural exact filter.  Every relaxation model I produced is
  pair-stage UNSAT, so "a few words away from a model" is not the situation at k=7 as far
  as these seven models show.
* d2 (U profile-orbit cover): pinning D keeps (T) and (XT), which is essential (S1, S2 are
  satisfiable).  Also note E4 is vacuous at k=7 — for every a, family (3) already forces
  |N_0(a) ∩ B| ≥ 4 = 4 > k−5 = 2 — and E1 is implied by family (2) and alpha = 5.
* Any "profile/arm class dies by arithmetic alone" claim must be checked against R/RE being
  satisfiable: coverage columns, the deficiency-|D| = 5 identity and the degree caps
  E1–E4 together do not refute k=7 at word level (RE is SAT), so a class kill that says
  otherwise is wrong unless it uses (T) and (XT) jointly.

