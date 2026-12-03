# Round-4 audit of cube-131 placements 14b/111 and 4bc/111

Member m2, swarm `smx7co87u`. All verdicts below are replayed from hash-bound bytes with
the trusted checker `.ultramath/smx2ohdb1/m6/bin/drat-trim` (only `s VERIFIED` counts) and
Kissat 4.0.4 (`.ultramath/smx71kety/m8/work/kissat-src/build/kissat`).
Scripts in `work/`, logs in `log/`, machine-readable results in the `*.json` files.
`work/reproduce.sh` regenerates every check in 17 s.

## 1. The named round-4 runs do not exist

```
$ find . -path ./.git -prune -o -name '*14b_111_round4*' -print   -> 0 hits
$ find . -path ./.git -prune -o -name '*4bc_111_round4*'  -print   -> 0 hits
$ rg '14b_111_round|4bc_111_round|_round4' .                      -> no match
$ git log --all --oneline --name-only -- '*round4*'                -> empty
```

A sweep of every `.zip`/`.tar.gz` archive in cube-131 scope (bundle, bundle-v2,
`smx71kety`, `research/k58-cube131-placements`, K14 package; 15 archives, see
`log/07-archive-sweep.txt`) finds **no entry matching `round.?4`** either.

The only `*round4*` files in the tree are smx71kety's `m3/run/{round4,round4_base}.cnf.gz`
and `round4_model.bits`. `round4.cnf.gz` is `p cnf 332563 867913`, raw sha256
`492727e1c834ab6c77b5c65b7c03a553a22c3745e63233ec1d946882a6694c56` (compressed
`f3636e64...`) — a different object from any cube-131 red formula here (226398 / 268257 /
349516 / 393350 / 436527 variables). **It was not used for any verdict in this report.**
`UNSAT_UNCHECKED` does occur in cube-131 scope, but only as a status vocabulary in
`review131/solve_cnf.py` and m5's chain scripts; exactly one run record carries it, m5's
extension test, and that one is replayed and verified in section 3b. So no round-4 UNSAT
claim can be inherited, and the only unchecked UNSAT claim in the placement work is closed.

## 2. The real round-4 stage of 14b/111 (m8's red-CEGAR chain)

| artifact | sha256 | content |
|---|---|---|
| `r4_in.cnf` (= `r3_next` raw) | `42435826c2a89da3d87cfaaba0e613cc85a5b6689c35dc324e33b500e89de949` | round-4 input, 349516 vars / 858965 clauses |
| `r4.bits.gz` | `5099127d...` (bits `449db164...`, 43690 B) | round-4 model |
| `r4_adv.json` | `1cde308f...` | certificate, `input_sha256` = the above |
| `r4_next.cnf.gz` | `f4aad452...` (raw `717190e5c00c901a1a56c82a05f8f1b80f5ffe1141ac6f37a38d9719a8ff7ce4`) | refinement, 393350 vars / 981582 clauses |
| `r4a.log` / `r4b.log` | `6615ae8f...` / `23d814e3...` | **both `s SATISFIABLE`**, 938720 / 869877 conflicts |

So round 4 is SAT: there is nothing UNSAT to replay. (Careful reading of `rounds.jsonl`:
its `"cert"` field describes the model *of the round-4 input*, its `"solve"` field describes
runs on `r4_next`.)

Replayed by me, independently of `advance.py`/`audit.py`/`refine.py`:

* `r4.bits` satisfies **all 858965 clauses** of `r4_in.cnf` (`0 unsatisfied`).
* Red graph: 435 edges, 15-regular, triangle-free, max codegree 12, **13** red edges with
  matching < 12; that set is exactly the `failing_edges` of `r4_adv.json`.
* `alpha(red) = 18` and `alpha(O) = 15` (O = {16..57}), each by a **DRAT-verified** UNSAT
  proof of the at-least-19 / at-least-16 independent-set encoding, plus an explicit witness.
* All 15 saved `expansion_sets` are red-free subsets of O with `|Q| - |N_M(Q)| >= 2`.

## 3. The clean model at the end of the chain, and its full implications

Terminal instance `r6_in.cnf` = `r5_next` raw
`3aff7c8f06496d830611dc29e7f29a728acf6f8c745c77427342be9213d463ad` (436527 vars /
1102210 clauses). Model `r6.bits.gz` = `results/clean_red_model.bits.gz`, sha256
`7a7dbab3...`, 54566 bits-bytes = 436527 variables (the red graph occupies the first
268257, the rest are refinement auxiliaries).

* Satisfies **all 1102210 clauses** of `r6_in.cnf` and **all 630510 clauses** of
  `bundle-v2/first-strengthened.cnf` sha256
  `adb2c14a7b52142959cf48af0804806bf801a65115b4206dee8ddca85a04c9ce` — which is also the
  raw hash of `review131/strengthened/14b_111_next.cnf.gz` (compressed `00697c31...`,
  matching `review131/SHA256SUMS`).
* `alpha(red) = 16` (**DRAT-verified** at-least-17 UNSAT), witness
  `[0,16,17,18,19,20,30,31,32,33,36,44,45,46,47,48]`; the documented 16-witness
  `{13,14,16,17,27,28,30,31,34,37,40,49,50,52,55,57}` is red-independent too.
* `alpha(O) = 15` (DRAT-verified at-least-16 UNSAT); `|A u B u C| = 21` with `0` in it;
  `|D| = 34`; **`alpha(D) = 13`** (DRAT-verified at-least-14 UNSAT). The handoff bound
  `alpha(D) <= 13` is therefore attained at this boundary — that cut family is satisfiable
  here, as m8 reported.
* 435 red edges, all 435 red-edge matchings >= 12, every pair codegree <= 12.

**Non-extension (checked).** `work/pin_clean.py` rebuilds the instance
`bundle/first-full.cnf` (sha256 `0c89c4e6...`, 158445 vars / 468335 clauses) plus the 1653
colour-0 literals of that red graph: `pin_full.cnf` sha256
`108d4cd2d1773e28977fb7100a3fdf03d465d5d7b38a25ea662b3cce6f142e4b`, byte-identical to
m8's `pinned_full.cnf`.

```
kissat pin_full.cnf proof_full.drat   -> s UNSATISFIABLE, 1 conflict, 0 decisions, 30564 propagations
drat-trim pin_full.cnf proof_full.drat -c core_full.cnf
     -> s VERIFIED, 26 of 469988 clauses in core, 1 of 38245 lemmas, 0 RAT
```

`proof_full.drat` sha256 `5d767306...` and `core_full.cnf` sha256 `77ab4b6b...` are
byte-identical to m8's `pin.drat`, `core.cnf` and `coreC.cnf`: the proof reproduces
deterministically. None of the 1653 pins is the negation of a unit clause of
`first-full.cnf` (338 unit clauses), so this is a genuine unit-propagation obstruction and
not a pin/unit clash. **The clean red model of 14b/111 does not extend to a good
four-colouring.**

### 3b. The one real `UNSAT_UNCHECKED` in cube-131 scope is now verified

`smx71kety/m5/work/extend.json` records
`{full_sha256 0c89c4e6..., pinned_sha256 112bd9b9..., budget 2000000, solve_s 0.2,
status "UNSAT_UNCHECKED"}`: m5's own alpha=16 red graph (`m5/work/clean.red.bits`,
sha256 `f7f62fe7...`) pinned into `first-full.cnf`, answered UNSAT by python-sat's kissat
and never replayed. Rebuilt here from the two hash-bound inputs, the serialization hash is
**exactly** `112bd9b9879873c42471b27b76d5bf5fdfe1dd7eba48d85938a80d98b36054d1`, i.e. the
same formula m5 recorded, and

```
kissat m5_pinned.cnf            -> s UNSATISFIABLE, 1 conflict, 0 decisions
drat-trim m5_pinned.cnf m5_pinned.drat -c m5_core.cnf
                                -> s VERIFIED, 41 of 469988 clauses in core, 41 resolution steps, 0 RAT
```

m5's graph is 435 edges, 15-regular, triangle-free, codegree <= 12, all 435 matchings >= 12,
`alpha(red) = 16` (DRAT-verified at-least-17 UNSAT) — a second, distinct clean red graph of
this placement, and it provably does not extend either (41-clause core, versus 26 for m8's).
So the non-extension phenomenon is not an artefact of one graph or of one pin file.

Related: the second pin instance in the tree, `pin_test.cnf` (`c4c99430...`), pins the red
graph of `i4.bits`, not of the clean model (1653/1653 agreement with i4, only 1127/1653 with
r6); `i4` has an independent 17-set (DRAT-verified at-least-18 UNSAT) and 8 matchings < 12.
Its stored proof also verifies: `s VERIFIED`, 46-clause core, 77 resolution steps.

## 4. The seven red-literal clauses are genuinely implied

Each `results/clause{i}.pin.cnf` was rebuilt from `first-full.cnf` plus the negated clause
(the rebuilt file is byte-identical to the stored one), solved and replayed:
all 7 `s VERIFIED`, cores 26 / 35 / 39 / 39 / 27 / 26 / 52 clauses. Details in
`work/clauses_replay.json`. These clauses are sound additions to `first-full.cnf`.

## 5. 4bc/111: the second recommended job is SAT, not open

`review131/strengthened/4bc_111_guarded.cnf.gz`, compressed sha256
`d3d6c9ef6e056662928b8d6fcdc3623e178fb3040cb874d17e6749402e0c3554` (matches
`review131/SHA256SUMS`), raw `78f14ec8637c3439b97b9614b22b965690e7b81ae71a4c216f328b4b554c5b57`,
226398 vars / 512876 clauses. review131 reported it UNKNOWN at 650000 conflicts.

Two independent Kissat 4.0.4 runs: **`s SATISFIABLE`** at 1092970 conflicts / 84.7 s
(`4bc_a.log.gz`) and 1120658 / 83.6 s (`4bc_b.log.gz`). Model `4bc_model.bits` sha256
`d1b5586a34143f53e055a7625a0574a5036e52aa7c1336f22c00cb3766eaf58b` satisfies **all 512876
clauses**; red graph 15-regular, triangle-free, codegree <= 12, but **11 red edges with
matching < 12** and `alpha(red) = 18` (DRAT-verified at-least-19 UNSAT), `alpha(D) = 15`
(DRAT-verified at-least-16 UNSAT, `|A u B u C| = 21`, `|D| = 34`).

Consequence: the global-codegree-plus-expansion guard family does **not** close 4bc/111 —
same conclusion as for 14b/111, now checked on the second recommended job. No 4bc round-4
run exists; this is the strongest existing 4bc red formula and it is SAT.

## 6. Defects found in the reviewed artifacts (all repairable, none changes a verdict)

1. `pin.sh`'s stored logs `pinA.log`/`pinB.log` show a Kissat **parse error** on
   `pinned_full.cnf`, so the published "26-clause core" claim had no successful run log;
   the proof itself is correct and now verified (section 3).
2. `pin_test.cnf` and `pint.log` belong to a *different* graph (`i4`), not to the clean
   model; its 46-clause core is a separate statement (also verified).
3. `results/REPORT.md` calls the clean model "268257 vars"; the bits file has 436527
   variables (the red graph is the first 268257).
4. `rounds.jsonl`'s `cert` and `solve` fields describe different instances (see section 2).

## 7. Limits

* A verified UNSAT of `first-full.cnf + pins` refutes **one** red graph, not the placement.
  Nothing here closes cube 131; the pilot's placement set is still open.
* `alpha` bounds are rigorous only up to the encoding, which `work/indep_check.py`
  self-tests against brute force (122 graphs x all k) before use.
* I did not replay the 39/41 family or the Lean T0 transport (other directions).
* The 4bc SAT verdict is solver output plus a complete clause-level model check; with no
  UNSAT claim there is no DRAT obligation on that side.
* Verified non-extension of two clean red graphs says the missing colour structure is not
  red-only; it does not put a bound on the number of clean red graphs or close the
  placement.
