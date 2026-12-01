# T-template `(14,8)+XT`: still UNDECIDED, but the T7 witness is provably a dead end (15 DRAT-verified UNSATs)

Direction D1 (T, k=8, plain-first). Target: decide the exact unpinned plain `(14,8)+XT`
instance on the `T` template. **Outcome: no decision.** What is established below: the
exact instance and its hash, honest search measurements (three independent configurations,
all UNKNOWN at their caps), and a set of *DRAT-verified refutations of sound restrictions*
that localise where a k=8 model cannot come from.

## 1. The exact instance (calibrated against the verified baseline)

`tools/build_T8.py` uses my copy of m4's `enc.py` (`xt=True, extra=False, sort=False`, i.e.
families (1)-(4), T, XT, E5, E6; no pins, no optional extras) and first rebuilds `(14,7)`:

| instance | header | sha256 |
| --- | --- | --- |
| calibration `(14,7)` | `p cnf 8993 33597` | `6b7cdcd602e3c050e2a53da83bb20abeb84a7f85c4836ceebc0bcef2667b3a0d` |
| **target `(14,8)`** `cnf/plain_T_14_8.cnf` | **`p cnf 9770 36860`** | **`07faa31dc347e3b167f8ee4e5a2543df6260afa5ffd5e8988653a9084f216977`** |

Byte-identical hash on the k=7 rebuild proves the encoder path is the coordinator's: the
same code, template and flags produced the exact instance whose SAT run is the breakthrough.
Family counts of the target: (1) 6710, (2) 2310, (3) 2940, (4) 12306, (T) 1260, (XT) 3360,
(E5) 3894, (E6) 4080.

## 2. Search measurements on the full instance (no verdict)

| # | instance | solver, exact command | cap | result |
| --- | --- | --- | --- | --- |
| 1 | `cnf/plain_T_14_8.cnf` | `cadical -q -t 600 cnf/plain_T_14_8.cnf` | 600 s | `c UNKNOWN` (exit 0), `log/run_T_14_8_plain.log` |
| 2 | `cnf/plain_T_14_8.cnf` | `kissat --time=1200 cnf/plain_T_14_8.cnf` | 1200 s | `s UNKNOWN` (exit 0), `log/run_T_14_8_kissat.log` |
| 3 | `cnf/sortC_T_14_8.cnf` (`p cnf 9875 38638`, sha `5b9c2cfb45352771b0c5adc2ac5c0bc9c35fb17e3dc8e09be34ccc5f730083e3`) | `kissat --time=400` | 400 s | `s UNKNOWN`, `log/run_sortC_kissat.log` |

#3 is the full instance with a *sound* symmetry break: lex-sorting the 8 short-arm words
(`sort_blocks=[(14,22)]`). Permuting slots inside an arm is an automorphism of every family
in the encoder (equal per-slot domains), so #3 has the same model class as #1/#2; it is not
a restriction. One solver at a time, one final cap 1200 s.

**All three are UNKNOWN. There is no evidence for UNSAT and none is claimed.**

## 3. The T7 witness does not extend, and no single B-word change repairs it

Restrictions of the exact instance by the 21 verified words of
`.ultramath/smx4ztpw5/m3/wit/MODEL_Tminus_14_k7.json` (14 B words + 7 short C' words).
Each is a sub-instance: **SAT would prove SAT of the rung; UNSAT is a statement about that
prefix only, never about the rung.**

| instance | pinned | header | sha256 | verdict | proof |
| --- | --- | --- | --- | --- | --- |
| `cnf/pin21_T_14_8.cnf` | all 21 words | `p cnf 9770 37175` | `c05ebcefc5a9f20b97a4e83963509b2ed21c4e7586ab3e9bb63242be29a923e0` | UNSAT, 0.06 s | `out/proof_pin21.drat`, drat-trim `s VERIFIED` (`log/drat_pin21.log`, 42 of 7229 lemmas in core) |
| `cnf/swapB{j}_T_14_8.cnf`, j=0..13 | 20 words: all but B slot j, and the new slot 21 free (2 free words) | `p cnf 9770 37160` | see `RESULT` table below / `log/drat_swapB_all.log` | UNSAT, <1 s each | `out/proof_swapB{j}.drat`, drat-trim `s VERIFIED` for all 14 (`log/drat_swapB{j}.log`, ~33 of 6566 lemmas in core) |

`swapB{j}` pins the same 21 witness words except that B slot `j` is left completely free
(any of its 15-position words) and slot 21 (the 8th short word) is free. Its `sha256` is
recorded per j in the loop output (`log/drat_swapB_all.log` and `log/run_swapB*.log`).

**Statement proved (modulo drat-trim's replay, which I ran myself, fresh proofs):** for
every j, the set of 20 witness words with B-slot j deleted does not extend to a k=8 model;
and neither do all 21. Equivalently, up to relabelling the B slots: **no k=8 model on this
template keeps the verified k=7 witness's 7 short words and a B-arm word multiset that
differs from the witness's in only one word.** Any k=8 model whose short arm is the
witness's must replace at least 2 of the 14 B words — or, symmetrically, the short arm itself
must be redone. So D3's "add one short word to the k=7 model" is closed for this witness:
it cannot be won by extension, only by repair.

Consequence for heredity: `(14,8)` SAT implies `(14,7)` SAT (delete a short word; every
family is hereditary), and `(14,7)` on T is SAT, so the ladder is still open upward. Nothing
here bears on `U`, and nothing here is an UNSAT result for `(14,8)`.

## 4. Restrictions measured but not decided (honest gaps)

| instance | pinned | header / sha256 | solver, cap | result |
| --- | --- | --- | --- | --- |
| `cnf/pin14_T_14_8.cnf` | the 14 B words, short arm (8 words) free | `p cnf 9770 37070`, `c6b3efa9e1240a212225f90e55f252e2fdc6222b2c835adf605617b5b4f23db5` | cadical 150 s, then kissat `--time=380` | UNKNOWN, UNKNOWN (`log/run_pin14_kissat.log`) |
| `cnf/pin14bp_T_14_8.cnf` | 14 B words + the 91 B-B pair colours of the witness; short arm free | `p cnf 9770 37161`, `02eb4c8aa3ce3579518587cb7c586522a39ee9f4e7a1477c3d9b56fa216251d8` | cadical 240 s | UNKNOWN |

Exact remaining gap: the full instance `07faa31d…` is undecided after 600 s (CaDiCaL 2.1.2)
+ 1200 s (Kissat 4.0.4) + 400 s (Kissat, sound C'-sort); and the 14-B-word restriction
`c6b3efa9…` is undecided after 150 s (CaDiCaL) + 380 s (Kissat). A decision needs either a model
(verify it with `tools/check.py`, which re-solves the pair stage from scratch) or a DRAT
refutation of the unpinned instance replayed to `s VERIFIED`.

## 5. Reproduce

```sh
python3 tools/build_T8.py            # calibration + exact (14,8) CNF, hashes
python3 tools/pin21.py               # 21-word pin; then cadical + drat-trim
python3 tools/swapB.py j             # 20-word pin, B slot j free, for j = 0..13
python3 tools/pin14.py; python3 tools/pin14bp.py; python3 tools/sortC.py
```

All tool scripts are in `tools/`, all solver transcripts in `log/`, all CNFs in `cnf/`,
all DRAT proofs in `out/` (824 KB total).
