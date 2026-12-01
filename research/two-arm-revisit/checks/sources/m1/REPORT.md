status: D2 done — the never-run U^- template is now encoded, verified, and measured;
L6 at 14+14 on U^- is still UNDECIDED (kissat, 25,297,108 conflicts / 1076.6 s CPU),
but a specific arm-B-pinned cube of L6 on U^- is UNSAT with a DRAT replayed here
to `s VERIFIED` (0 RAT lemmas).  No verdict on L6 either template.

# Member m1, swarm smx4t4hl6, direction D2: the U^- template

Direction as registered: port the two-arm encoder to take the template of `A` as
a parameter, verify the port independently, then run the ladder L3 -> L6 at
14+14 on `U^-` = `model.template_colours(15, twisted=False)` — the template that
`results/two-arm-interface/README.md` §7 records as never checked ("I did **not**
check `U^-` (73 of the 381 cases); my template is `T`").

Headline results:

| # | statement | status |
|---|---|---|
| 1 | the port `tools/enc2.py --template T` reproduces m8's `T^-` CNF **bit for bit** | verified, sha256 equal |
| 2 | `U^-` and `T^-` differ on exactly **12 pairs of A**, all a swap of colours 2/3; hence `L6@U^-` differs from `L6@T^-` in exactly **336 = 12 × 28** clauses (`G3_I_part` only) | verified |
| 3 | word census: `T^-` **254,628** words, `U^-` **254,088** | verified, independent enumeration |
| 4 | `L3@U^-` is **SAT** (30,340 conflicts / 1.79 s), witness `wit/L3_U.wit`, independently rechecked | decided |
| 5 | `L4@U^-` and `L5@U^-` are **UNKNOWN** at 51 s / 47 s (1.36M / 1.30M conflicts) | measured |
| 6 | `L6@U^-` is **UNKNOWN** at 1150 s CPU: 25,297,108 conflicts, 102,138,264 decisions | measured, **no verdict** |
| 7 | the cube `L6@U^-` + 301 arm-B pins is **UNSAT**, DRAT replayed here to `s VERIFIED`, 0 RAT | **certified** |
| 8 | `fixB_U` pin does **not** extend at U^-: 2,034,339 conflicts / 198.84 s; proof 223,173,519 B | **certified** |

**A timeout is not a verdict.** Item 6 is a budget, not evidence either way.

---

## 1. The port (`tools/enc2.py`)

`enc.py` hardcodes `template_colours(15, twisted=True)`. The only edit is a
`tpl` parameter on `build`:

```python
assert tpl in ("T", "U"), tpl
M = template_colours(15, twisted=(tpl == "T"))
```

plus `--template {T,U}` on the command line and the template name in the banner.
`diff` against the original shows only those lines. The clause census is
template-independent by construction: every family is a function of the edge
partition `E[1],E[2],E[3]` of the template and of `armour`, so both templates
give `p cnf 34846 114385` (L6) and both give the same per-family counts.

Verification actually performed:

```
python3 tools/enc2.py --selftest                       # cardinality selftest OK
python3 tools/enc.py  --nB 14 --nC 14 --out cnf/L6_T_orig.cnf
python3 tools/enc2.py --nB 14 --nC 14 --template T --out cnf/L6_T.cnf
sha256sum cnf/L6_T_orig.cnf cnf/L6_T.cnf
  3c266dc09b8582a128ab59be9b392ae61496074d2ba4618ee98f6afa03e28fd2  (both)
python3 tools/enc2.py --nB 14 --nC 14 --template U --out cnf/L6_U.cnf
  995e1219fee78da381a01bcfe97d75fc1a04c27e09a90938098f7df5c58f3026
diff cnf/L6_T.cnf cnf/L6_U.cnf | grep -c '^<'      # 336
```

So the port cannot have changed the T^- instance (bit-identical file), and the
U^- instance is a *one-parameter* variant of it.

**Where the two templates differ.** Both are proper 3-colourings of `K_15` with
35 edges of each colour and 0 monochromatic triangles (checked directly):

```
template T  failures: [] count 0   edges per colour [35, 35, 35]  mono triangles [0,0,0]
template U  failures: [] count 0   edges per colour [35, 35, 35]  mono triangles [0,0,0]
```

The colour of exactly these 12 pairs changes, and in every case 2 <-> 3:

```
(1,5) (1,6) (1,12) (2,5) (2,6) (2,12) (5,8) (5,11) (6,8) (6,11) (8,12) (11,12)
```

One clause per (changed pair, slot) changes, i.e. `(-x_{a,2} -x_{b,2})` becomes
`(-x_{a,3} -x_{b,3})`: 12 × 28 = 336 lines. Everything else — `G1`,`G2`,`G4`,
`G5`,`G6`,`G7`,`G8`,`G9` and the auxiliary variables — is untouched, so the
variable numbering is *identical* between the two instances. That is why the
same `decode`/`check` path works for both.

## 2. Independent checker and its calibration (`tools/indep.py`)

`tools/indep.py` is written from the definitions in `results/two-arm-interface/
README.md` §1 and `model.py`'s docstring; it imports neither `enc.py` nor
`model.py` (it re-derives the template from the published `_DC`/`_TRADE`
tables), and it additionally implements a from-scratch word census, a DIMACS
model decoder, and a clause-by-clause CNF evaluator.

Calibrations (all run):

1. **Against m8's own witness.** `check --template T --wit
   ../../../results/two-arm-interface/rung3.wit` gives
   `Counter({'crossT': 242, 'armT': 107})` — exactly the 107 + 242 in the
   README §3. My checker agrees with an independently written one on a
   non-model.
2. **Word census.** `census --template T` gives 254,628 words with profile
   `{(0,5,5):18, (1,4,5):3780, (2,3,5):25020, (2,4,4):63504, (3,3,4):162306}` —
   identical to m8's table. For `U^-`: **254,088** words with profile
   `{(0,5,5):18, (1,4,5):3780, (2,3,5):25020, (2,4,4):63180, (3,3,4):162090}`.
   The difference (254,628 - 254,088 = 540) is entirely in the two largest
   classes, as expected from moving 12 edges.
3. **Two-sided exactness control on a real solver model** (§4 below): the model
   satisfies all 104,557 clauses of the `L3@U^-` CNF *and* the independent
   from-the-definitions checker reports zero failures in exactly the seven
   families that CNF contains, and non-zero only in the two it omits. That
   pins down the encoder's meaning from both sides on this instance.

## 3. Instance sizes and sha256

| instance | families | file | `p cnf` | sha256 |
|---|---|---|---|---|
| `L6@T^-` | all | `cnf/L6_T.cnf` | 34846 114385 | `3c266dc0…e28fd2` |
| `L6@U^-` | all | `cnf/L6_U.cnf` | 34846 114385 | `995e1219…8f3026` |
| `L5@U^-` | all − crossT | `cnf/L5_U.cnf` | 34846 106741 | `c00d444c…5d065e` |
| `L4@U^-` | L5 − C3 | `cnf/L4_U.cnf` | 34846 88723 | `e4baa432…1d1e17` |
| `L3@U^-` | Z,I,C1,C1sum,pair,pairuniq,C2,C3 | `cnf/L3_U.cnf` | 34846 104557 | `f1286959…174e4` |
| `L6@U^-`+pin | + 301 units | `cnf/fixB_U.cnf` | 34846 114686 | `a258d63c…d692d0` |
| one-arm@U^- | Z,I,C1,pair,pairuniq,C2,armT,C3 | `cnf/one_arm_U.cnf` | — | `535b5b32…615cbd2` |

Census of `L6` (both templates): `G1_onehot 2940, G2_Z 12964, G3_I 2940,
G4_C1 37665, G5 22050, G6 7980, G7_armT 2184, G8_crossT 7644, G9_C3 18018`.

## 4. The ladder on U^-, L3 -> L6

Solver: kissat 4.0.4, `.scratch/satcheck/bin/kissat`, single-threaded, one at a
time, `--time=SECONDS`.

| rung | command | verdict | conflicts | time |
|---|---|---|---|---|
| **L3** | `kissat --time=240 cnf/L3_U.cnf` | **SATISFIABLE** | 30,340 | 1.79 s CPU |
| **L4** | `kissat --time=60 cnf/L4_U.cnf` | UNKNOWN | 1,358,682 | 50.8 s CPU |
| **L5** | `kissat --time=60 cnf/L5_U.cnf` | UNKNOWN | 1,297,866 | 47.4 s CPU |
| **L6** | `kissat --time=1150 cnf/L6_U.cnf PRF` | UNKNOWN | 25,297,108 | 1076.6 s CPU |

For comparison, m8's measurements on `T^-` were L3 SAT at 80,642 conflicts, L4
UNKNOWN at 1,657,480 / 120 s, L5 UNKNOWN at 1,344,564 / 120 s, L6 UNKNOWN at
1,999,507 / 120 s. The U^- rungs are at the same wall — the switch of template
does **not** make the two-arm instance easier, and the wall is still `armT`
(adding `armT` to a decided-SAT instance loses the decision immediately).

Logs: `log/L3_U.kissat.txt`, `log/L4_U.kissat.txt`, `log/L5_U.kissat.txt`,
`log/L6_U.kissat.full.txt`. The incomplete 7.94 GB kissat proof of the UNKNOWN
L6 run was deleted after hashing (`97579999fa9aca567185e6ea5e9730c027c0e6fd3dc6d1b8ab66e6f3b5ad7a68`);
an incomplete proof certifies nothing.

### The L3@U^- witness `wit/L3_U.wit`

```
python3 tools/enc2.py --nB 14 --nC 14 --template U \
        --families Z,I,C1,C1sum,pair,pairuniq,C2,C3 --out cnf/L3_U.cnf
kissat --time=240 cnf/L3_U.cnf > log/L3_U.kissat.txt      # s SATISFIABLE
python3 tools/indep.py decode --template U --model log/L3_U.kissat.txt --out wit/L3_U.wit
python3 tools/indep.py cnf --cnf cnf/L3_U.cnf --model log/L3_U.kissat.txt
   cnf cnf/L3_U.cnf: p cnf 34846 104557; clauses falsified by model: 0
python3 tools/indep.py check --template U --wit wit/L3_U.wit
   Counter({'crossT': 268, 'armT': 98})   # and nothing else
```

`wit/L3_U.wit` (sha256 `0f154877…548d8a4`): 28 distinct words, 378 pair colours,
coverage `s_B = [4,4,4,5,4,5,5,5,5,4,5,5,5,5,5]`,
`s_C = [5,5,5,4,5,4,5,5,5,5,5,4,5,4,4]`, sums in {9,10} everywhere. It is a model
of `L3` only: 98 monochromatic triangles inside an arm and 268 across the arms.
This is the expected outcome (m8: "everything up to and including the exact
interface is decided SAT in 40 seconds") and is **not** a result about L6.

## 5. A DRAT-certified UNSAT cube of L6 on U^-

Since L6 is not decided, the same restriction m8 certified on `T^-` was carried
over to `U^-`, to show the certification chain works on the new template and to
get one hard fact about U^-.

`tools/fixB_U.py 1 300`:

1. solve `build(14, 0, {Z,I,C1,pair,pairuniq,C2,armT,C3}, tpl="U")` with
   `kissat --seed=1 --time=120` -> an arm-B model: 14 words, coverage
   `s_B = [5,5,5,4,5,5,4,5,4,5,5,5,4,4,5]`, deficiency `{3,6,8,12,13}`,
   91 internal pair colours;
2. check that one-arm object **from the definitions** (`check_one_arm`: five
   zeros, `I`, `s_B ∈ {4,5}`, pair admissibility, no colour-1 internal edge,
   C2 caps, no monochromatic triangle inside the arm, no `f`-free six-set):
   **0 failures**;
3. append 210 cell units + 91 pair units to the 114,385 clauses of `L6@U^-`
   -> `cnf/fixB_U.cnf` (`p cnf 34846 114686`), pin stored in
   `cnf/fixB_U.pin.json`;
4. `cadical -t 300 cnf/fixB_U.cnf log/fixB_U.drat` -> `s UNSATISFIABLE`,
   **2,034,339 conflicts / 198.84 s**, proof 223,173,519 bytes,
   sha256 `a05eefd1aab3b9a26ff736a1245eb765229e6bf8812a264a130d984d916c9249`;
5. `drat-trim cnf/fixB_U.cnf log/fixB_U.drat` -> **`s VERIFIED`**,
   `6367 of 114686 clauses in core`, `968836 of 2385548 lemmas in core using
   47926725 resolution steps`, **`0 RAT lemmas in core`**, verification time
   218.8 s. Proof kept gzipped as `log/fixB_U.drat.gz`
   (101,810,474 B, sha256 `8e6b45ccbcec1ac37327316ad7ef90cd2753eb0f4f644c346f2fb156d498e621`);
   it is regenerable in 199 s from the stored CNF.

**What this says.** This particular arm-B model does not extend to a two-arm
model of `L6` on `U^-`. It is a *restriction* of `L6`, so it is a certified
sub-result and a coupling statistic, **not** a verdict on `L6` and nothing about
the branch. Note the contrast with `T^-`, where the cheapest certified pin cost
234,769 conflicts / 12 s: on `U^-` the first arm-B model (`seed=1`) already
costs 2.03M conflicts / 199 s, i.e. U^--pins are an order of magnitude more
expensive. (A first attempt with the same pin was killed by my own 400 s command
limit while `drat-trim` was still replaying; the refutation itself had already
finished. Recorded as a timeout, not as evidence.)

## 6. What a verdict on L6@U^- would and would not close

* `UNSAT` of `L6@U^-` would close the uniform fully-sending branch **on the
  U^- template**, i.e. the rows of the 381-row census whose `A`-template is
  `U^-` (the repo records this as 73 rows). *I did not re-count those rows —
  the count comes from the record, not from me.*
* `SAT` of `L6@U^-` would definitively kill the two-arm argument at `U^-`: an
  honest branch object would then have no two-arm projection obstruction.
* Neither happened. `L6@U^-` is **undecided**.

## 7. Verified here / not verified here

Verified by me in this directory: the port (bit-identical on T^-); the two
templates are genuine triangle-free 3-colourings; the exact 336-clause
difference; both word censuses; the independent checker (cross-validated on
m8's witness, 107+242, and on my own L3@U^- model, 98+268); `L3@U^-` SAT with a
rechecked witness and a 0-falsified-clause CNF evaluation; the ladder numbers;
the `fixB_U` cube UNSAT with a DRAT replayed here to `s VERIFIED` with 0 RAT.

**Not** verified by me — these are inherited from `results/two-arm-interface/`:
that each of the ten families `Z,I,pair,pairuniq,C1,C1sum,C2,C3,armT,crossT` is
implied by the branch (the hand proof in README §2; re-deriving it is direction
D4's job, not mine), the coverage law `s_B+s_C ∈ {9,10}`, and the count of 73
rows for `U^-`. If any of those is wrong, every closure claim here is void — my
UNSAT statement is about the CNF, and the step CNF-UNSAT => branch-closed is
exactly that hand argument.

Also not done: no attempt to decide `L6@T^-` beyond what m8 recorded; no
second engine on `L6@U^-` (the 1150 s budget was used by kissat, the faster
engine on these instances at ~23k conflicts/s).

## 8. Files

```
tools/enc2.py      the ported encoder (--template T|U); selftest included
tools/indep.py     independent template/word-census/checker/decoder/CNF evaluator
tools/fixB_U.py    the one-arm + 301-pin recipe and the DRAT replay on U^-
cnf/*.cnf          L3/L4/L5/L6 on U^-, L6 on T^- (regenerated), one_arm_U, fixB_U
cnf/fixB_U.pin.json
wit/L3_U.wit       the SAT model of L3@U^-
log/*.txt          solver outputs quoted above (conflict counts, verdicts)
log/fixB_U.drat.gz the replayed refutation of the fixB_U cube
.scratch/          empty (the 7.9 GB incomplete L6 proof was deleted)
```
