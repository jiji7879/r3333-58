# m5 — witness-first check of the K58 row 00457a253b04 hard family, with independent re-derivation of the case space

Direction held: **(I) witness-first independent decision of hard parents** — build the case formulas myself,
hunt for an actual model, replay every model semantically, and never turn a timeout into evidence.

Headline: **no witness and no new closure was found.** What the run does establish is a set of exact,
independently recomputed facts about the objects the swarm is working with (section 1–4), a bounded
witness search whose negative outcome is stated as a negative (section 5), and two tooling facts that
matter for anybody planning per-case DRAT closure (section 6). Everything below is reproducible with
`reproduce.sh`.

---

## 1. The case space re-derived from `row.cnf` alone

`work/verify_structure.py` parses `row.cnf` (17,847 variables, 169,339 clauses, sha256
`9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`), extracts the 272 positive edge
units and the 41 negative units, and rebuilds the second-sender case space from the documented recipe
(class 0 = 1–15, classes 1–4 = 16–29 / 30–43 / 44–57, specials 30–34 ∪ 44–48, twins 35–43 / 49–57,
`A17` ⊆ class 0 with no pinned colour-1 edge, `C17` = j specials + first 5−j twins, likewise `D17`).

| quantity | this work | documented |
|---|---|---|
| total cases | **125,248** | 125,248 |
| shape 555 / 455 / 545 / 554 | 11,264 / 92,160 / 10,912 / 10,912 | 11,264 / 92,160 / — / — |
| `A17` families, size 5 / size 4 | 11 / 90 | — |
| hard cases (`A17` ⊆ {1,3,6,7,12}) | **8,128** | 8,128 |

The eight hard blocks come out with exactly the documented index ranges:
`1024–2047`; `14336–15359`; `16384–17407`; `17408–18431`; `32768–33791`; `64512–65535`;
`104416–105407`; `115328–116319` (the last two have 992 cases, the others 1,024).

Row structure checks (all pass): the root's four classes are pinned (15/14/14/14); all 105 edges inside
class 0 are pinned and form a good 3-colouring in colours 1,2,3 (35 edges of each colour, no colour-0
edge); vertex 16's colour-1 neighbourhood is exactly {1,3,6,7,12} ∪ {30–34} ∪ {44–48} (16 vertices), all
120 inside edges are pinned, they use only colours 0,2,3 and contain **no** monochromatic triangle;
class 1 has no pinned colour-1 edge.

## 2. The 18 closed case formulas rebuilt byte-for-byte

`work/check18.py` rebuilt, from `row.cnf` and the case enumerator, all 18 formulas of
`results/k58-row-level-closures-2026-11-30/` and compared them with the archived records
(`.ultramath/smx2h1nhy/m6/data/rowcensus/records.jsonl`):

- **18/18** `units_sha256` reproduced;
- **18/18** `formula_sha256` reproduced — the closure formulas are exactly `row.cnf` + that case's
  47 unit literals, byte for byte;
- all 18 indices lie in hard block `1024–2047`.

So the objects of the 18 closures are independently confirmed; this says nothing about the *proofs*
(that is the m2 audit's object), and I did not re-check those 18 proofs.

## 3. Two independent re-closures of one case (a fresh proof, not a replay)

Case 1089 was refuted from scratch twice, with different solvers, on a formula rebuilt by my own builder:

| solver | wall | proof bytes | drat-trim |
|---|---|---|---|
| CaDiCaL 2.1.2 (`--seed=0`) | 170.2 s | 343,174,257 | `s VERIFIED` (207.7 s) |
| Kissat 4.0.4 (`--unsat --factor=false`) | 97.5 s | 54,144,160 | `s VERIFIED` (76.9 s) |

The Kissat proof size equals the archived record's `proof_bytes` (54,144,160) exactly. Formula sha256
`9245e7277f9bc050447066bb78ac7f1a41be0bd2a3bd7d4ad3e504d24d80b982`, which is also the archived record's
`formula_sha256`. This is a *second, independent* refutation of case 1089, not a replay of the stored proof.

## 4. The A / AC node coverage and the 15-literal no-good, recomputed on the case space

`work/cover_check.py` takes only the node ids of the previous A and AC layers
(`.ultramath/smx2bfozl/m1/work/levA|levAC/results.jsonl`: 30 UNSAT A nodes, 250 UNSAT AC nodes) and
recomputes the covered case set. Those nodes' pins are **exact** statements (`s7_mknodes.py`: the four
guards, positive literals on the chosen vertices and negative literals on the rest of the class), so a
node covers exactly the cases whose `A17` equals its class-0 set and whose `C17` equals its class-2 set.
A containment rule over-counts — I made that mistake first and got 41,496 instead of 40,425 — because the
negative pin literals are part of the node's pin set and are a subset of a case's 47 pins only when the
sets agree exactly.

| quantity | recomputed | reported |
|---|---|---|
| A-level nodes / covered cases | 30 (all with four class-0 vertices) / **30,720** | 30,720 |
| AC-level nodes / covered cases | 250 (class-0 size 4 or 5, class-2 size 5 or 4) / **9,705** | 9,705 |
| A ∪ AC | **40,425** | 40,425 |
| A ∩ AC | **0** | — |
| the 18 row-level closures inside A ∪ AC | **none** | (claimed none) |

So the A/AC layer's coverage is reproduced exactly from the node ids, and the 18 direct row closures are
disjoint from it: no double counting between those two layers.

`work/nogood_check.py` recomputes the no-good coverages of the case-1100 audit:

| literal set | cases covered |
|---|---|
| the 15 literals (class 0 {1,3,6,7,12}, class 2 {31,35,36,37,38}, class 3 {45,48,49,50,51}) | **exactly 1 — case 1100** |
| drop the 5 class-2 literals | **63** |
| drop the 5 class-3 literals | **63** |
| class-0 literals only | 3,008 (= 1,024 + 992 + 992, the three blocks whose `A17` contains {1,3,6,7,12}) |

All four numbers agree with the audit's text. Note the direction of the last line: 3,008 cases contain
that 5-set, so a proof of the 5-literal statement would close 3,008 cases at once; the *proved* statement
is the 15-literal one and covers one case.

## 5. Witness hunt: what was tested and what came out

`work/runk.py` (Kissat 4.0.4) and `work/runcase.py` (CaDiCaL 2.1.2) build `row.cnf` + the case's 47 units
and check every answer: UNSAT proofs are replayed with `drat-trim`; SAT answers are decoded and checked
edge-by-edge (one colour per edge, no monochromatic triangle on all 58 vertices, all 272 pins, all 47
units, and every clause of `row.cnf` including the auxiliary variables).

| test | cases | cap | result |
|---|---|---|---|
| the three gaps in the closed block (1091, 1098, 1101), CaDiCaL default mode | 3 | 290 s | open |
| hard parents outside the 555 block, Kissat `--unsat`, 6 per block × 7 blocks | 21 | 100 s | open (all 21) |
| the same blocks, Kissat `--sat` | 21 | 100 s | open (all 21) |
| earlier probe, CaDiCaL default mode, 1091/1098/1101 + 5 documented samplers | 8 | 100 s | open (all 8) |
| the three gaps **plus case 1900**, Kissat `--unsat` | 4 | **1,500 s** | open (all 4) |
| the whole `row.cnf`, Kissat `--sat`, 4 seeds | 1 formula | 600 s | open (no model) |

Seeded growth from the documented verified 42-vertex model
(`solutions/sol42_from_run_sat_6.json`, re-verified here: 42 vertices, all edge clauses of `capped.cnf`
that lie inside the vertex set hold, no monochromatic triangle): 48 seeded attempts (4 cores, 240 s each,
Kissat `--sat`, class 1 and 0–6 class-0 words fixed at random) **stayed at 42 vertices**; a 43-vertex
model was not found, so the documented frontier is unchanged.

Interpretation, in the direction the standards require: a timeout is not evidence. These runs do not
show that any hard parent is UNSAT, and they do not show that the row is satisfiable. They do show that
neither solver, in either mode, produces a witness at these caps, and that a stronger route than
"more time" is needed for the hard family — consistent with UPDATE_3 §4.4. The two hardest single
data points: the three gaps in the otherwise closed block `1024–2047` and case 1900 are still undecided
after 1,500 s of Kissat 4.0.4 each, although case 1089 in the same block closes in 97 s here; and the
whole row formula gives no model in 4 × 600 s of Kissat `--sat`.

Not claimed anywhere above: an UNSAT answer without a `drat-trim` `s VERIFIED` line, or a SAT answer
without the semantic replay described in the first paragraph of this section.

## 6. Two tooling facts for the closure machinery

1. **The VM ships no Kissat and no drat-trim on PATH.** Only CaDiCaL 2.1.2 is installed (`/opt/lean/bin/cadical`).
   The reference pipeline needs Kissat 4.0.4 (`--factor=false`, RUP-only proofs) and `drat-trim`. I built
   Kissat 4.0.4 from `https://github.com/arminbiere/kissat` at
   `.ultramath/smx2ohdb1/m5/tools/kissat/build/kissat` (`./configure && make -j4`, 14 s); `drat-trim`
   exists as a binary and source only in `.ultramath/smx2h1nhy/m6/bin/`.
2. **CaDiCaL is not a cheaper substitute here.** On the same formula and host, case 1089: Kissat 4.0.4
   97.5 s, CaDiCaL 2.1.2 170.2 s (1.75×). The archived 23.69 s for that case does **not** reproduce on this
   VM with the same solver version, so archived solve times should not be used for planning throughput.

## 7. What is claimed, and what is not

Claimed (recomputed here, with the artefacts in `work/`): sections 1, 2, 3, 4 and 6.
Not claimed: any new exclusion (none obtained); any UNSAT statement from a timeout; any statement about
the 18 stored proofs (not re-checked here); the coverage of the 58,754-case RUP certificate or the
"3,594 new" figure, whose per-case list is not in this repository; the semantics or soundness of the
34,031 auxiliary clauses of `row.cnf`, which I did not audit.

Artefacts: `work/structure.json`, `work/closed18_rebuild.json`, `work/cover_check.json`,
`work/nogood_check.json`, `work/runs/*.jsonl` (per-run records with formula and units hashes),
`work/reproduce.sh`.
