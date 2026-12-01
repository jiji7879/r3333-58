# `(14,7)+XT` is SAT: the rung is decided, and the two-arm UNSAT route is dead

**Answer to the target: the first undecided rung of the two-arm ladder, `(14,7)+XT`, is
SATISFIABLE on the `T` template. Its negation is false, so no UNSAT cover of the 14-arm
space can exist, and the uniform fully-sending branch is *not* closed by this projection.**

This is a countermodel, verified three ways, one of them encoder-free. It is not a timeout
and not a sample: the object below *is* a model of the definition every other claim in this
programme is measured against (W1, W2, C1, the pair rule with the root-colour ban, `T`,
`XT`, and moreover `E5`/`E6` and the optional `E1`/`E2`/`E3`/`E4`).

---

## 1. The instance and the run

| item | value |
| --- | --- |
| file | `cnf/rebuild_T_14_7.cnf` |
| sha256 | `6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d` |
| identical to | `.ultramath/smwrmwgf7/m4/cnf/A_T_14_7.cnf`, byte for byte (`log/hashes.txt`) |
| header | `p cnf 8993 33597` |
| template | `k15_template_Tminus_aut2_m4.col` |
| pins / restrictions | none, no domain restriction, no optional family |

Command, one solver, exit code 10 = SAT, 168 s of a 460 s cap (`log/run_T_plain.log`):

```
cadical -q -t 460 --binary=false --checkproof=1 cnf/rebuild_T_14_7.cnf out/proof_T_plain.drat
```

`s SATISFIABLE`, 659 `v`-lines, **all 8993 variables assigned**, model kept as
`wit/plain_T_14_7.model`. The 2.65 GB proof file is meaningless for a SAT answer and was
deleted. That the 0-pinned instance is SAT in 168 s is the whole point: the campaign's
"UNKNOWN at 300 s" on this exact object was a search failure, not a sign of UNSAT.

## 2. What the model is

21 words over the 15 base positions (`wit/MODEL_Tminus_14_k7.json`; digits are colours,
position index `a = 0..14`); arm B = slots 0..13, short arm C' = slots 14..20.

```
arm B (14 words)
031000032111132  211113230000230  122002002131302  100123131002032
200231320102301  200003221131201  211110003213020  331220030110130
213000001311223  012230321010310  300112210010323  101131303103002
020312310010112  032002201311033
arm C' (7 words)
230321010322003  313210023032010  102230132003220  020002233223101
023001102230233  203220113032020  320032101220301
```

* W1: every word has exactly five `0`s.
* W2: `M_f(x) = {a : w_x(a) = f}` is independent in template colour `f-1`, `f = 1,2,3`.
* C1: arm B column counts are exactly five 4s and ten 5s
  (`[4,4,4,4,4,5,5,5,5,5,5,5,5,5,5]`); arm C' counts are
  `1,1,2,2,2,2,2,2,3,3,3,3,3,3,3`, all `<= 5`.
* a pair colouring exists on all 210 pairs (recorded in the JSON); usage
  `{0: 45, 1: 50, 2: 53, 3: 62}`; all 1330 triples are non-monochromatic.

## 3. Three independent verifications

1. **Encoder-free decode** — `tools/vsat_words.py`. Words are recovered from the DIMACS text
   alone: a cell clause is the 4-literal positive clause immediately followed by its six
   pairwise negatives in the fixed order, a fingerprint that occurs only in family (1); the
   first `21*15` of them are the cells in slot-major order. No `enc.py` pool, no `pysat`,
   nothing shared with the encoder. It first checks the model satisfies **all 33597
   clauses**, then W1, W2, C1 and the exact profile. **0 failures.**
2. **Exhibited pair colouring, checked from the definition** — `tools/vsat_pairs.py`. Every
   one of the 210 pairs gets a colour inside its allowed set (root colour banned inside an
   arm), every colour's `M`-parts are disjoint at all 15 positions, all 1330 triples are
   non-monochromatic, and `E5`, `E6` hold. **0 failures.**
3. **m4's independent checker**, copied unmodified to `tools/check.py`: it decodes the words
   only and **re-solves the pair stage from scratch in its own CNF** (357 variables, no
   clause, variable or cardinality gadget shared with `enc.py`). Output:
   `failures: 0` / `ALL FAMILIES HOLD`.

In addition `tools/e23check.py` shows the model also satisfies `E1`, `E2`, `E2b`, `E3`,
`E4` — **0 violations**. So those optional families are not refuted here either; they were
simply never enough, because the target is SAT.

## 4. Consequences

* **The rung is decided: `(14,7)+XT` is SAT** — on a genuinely new arm, not one of the 19
  samples. Since a `(14,7)` model restricts to a `(14,6)` model by deleting one short-arm
  word (every family is hereditary), this arm also carries a `k = 6` model, so "19 of 19
  sampled arms are UNSAT at `k = 7`" is a corner of the arm space and says nothing about
  the rung.
* **No UNSAT cover of the 14-arm space can be completed**, at any pinning depth, on `T`.
  The pinned-arm results (13 down to 7 words pinned, UNSAT in 106 s … 2318 s) are statements
  about individual arms; a complete cover is not merely hard, it is impossible.
* **The two-arm projection cannot close the uniform fully-sending branch.** Whatever closes
  the `(15,14,14,14)` row must use the third arm `D` and/or the untruncated tail of `C`: the
  projection onto `B ∪ C'` has a model.
* `U` is **not** decided here: `cnf/full_U_14_7.cnf` (8993 vars / 33597 clauses, sha256
  `b259eadb6fc8e41f970d68da1b847603d55fbfe16f701136c6ed255529f55897`) is UNKNOWN at 390 s
  (cadical) — a measurement, not a verdict. A `T` countermodel does not decide `U`.

## 5. Files

| path | what |
| --- | --- |
| `cnf/rebuild_T_14_7.cnf` | the instance, sha256 `6b7cdcd6…` |
| `cnf/baseline_A_T_14_7.cnf` | the coordinator's copy, same sha256 |
| `wit/plain_T_14_7.model` | the raw SAT model, 659 `v`-lines, 8993 variables |
| `wit/MODEL_Tminus_14_k7.json` | words + the exhibited pair colouring |
| `wit/words_plain_14_7.json` | encoder-free decode of the words |
| `tools/vsat_words.py`, `tools/vsat_pairs.py` | verifications 1 and 2 |
| `tools/check.py` | verification 3 (m4's, unmodified) |
| `tools/e23check.py` | optional families `E1/E2/E3/E4` on the model |
| `tools/aut.py`, `out/aut_T.json`, `out/aut_U.json` | exact `Aut` and the deficiency-set orbit census |
| `log/run_T_plain.log`, `log/hashes.txt` | the SAT run and the hashes |
| `log/verify1_words.log`, `log/verify2_pairs.log`, `log/verify3_m4check.log` | the three verification transcripts (all reproduce from scratch) |
| `tools/build1.py`, `tools/build2.py` | the sorted / sorted+extras instances used below |

Exact automorphisms and the `C(15,5)` orbit census (deficiency sets `D = {a : coverage(a) = 4}`),
computed by exhaustive colour-preserving backtracking, every element re-verified:

| template | `|Aut|` | vertex orbits | `D`-orbits on 3003 | orbit sizes | Burnside |
| --- | ---: | --- | ---: | --- | --- |
| `T` | 2 | `[0],[1,14],[2,5],[3,9],[4,12],[6,11],[7,10],[8],[13]` | **1527** | `{1: 51, 2: 1476}` | `3054/2 = 1527` |
| `U` | 10 | three 5-sets | **327** | `{1: 3, 5: 48, 10: 276}` | `3270/10 = 327` |

(So m4 REPORT §9's orders 32/160 are wrong, and a profile-orbit cover is 327 instances on
`U`, 1527 on `T` — both now moot for `T`.)

Negative measurements, not to be repeated: sorting both arms and adding every sound optional
family makes these instances *slower*, not faster. At `k = 6`, where a model provably
exists, plain decides SAT in 53 s (kissat) while `sort`+all-extras is UNKNOWN at 170 s
(cadical) and 100 s (kissat). `cnf/full_T_14_7_sort.cnf` (9278 vars / 38423 clauses) is
UNKNOWN at 550 s; `cnf/full_T_14_7_sort_extra.cnf` (39261 / 98297) is UNKNOWN at 550 s. Both
packages were audited as not over-constraining: each verified `k <= 6` witness, lex-sorted
and pinned, gives SAT on `T` and on `U`.

## 6. Not done

* `(14,7)+XU` is undecided (UNKNOWN at 390 s).
* I did not re-derive the Lean side (`K58.*`, `arm_part_le_five`) or the four-arm reduction;
  the third bullet of §4 is the only claim leaning on the programme's own scope statement.
