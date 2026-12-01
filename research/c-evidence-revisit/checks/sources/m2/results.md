# Positive scope on the pb-codegree rows: two certified SAT relaxations, and a corrected ladder

Member m2, swarm `smx57vvk2`, direction d4. No production sweep, no gap-four row solved,
no bound claim. Solver: `kissat 4.0.4` (`.scratch/satcheck/bin/kissat`), one process at a
time, every cap <=120 s. Total solver time ~7.4 min.

## Verdict in one paragraph

The pinned codegree-14 instance of a pb child *with the codegree law (L4) kept and
triangle-freeness (L2) dropped* is satisfiable, and here are explicit 58x58 colourings to
prove it (TT_d02 t=3 and UU_d02 t=3). Every clause of both CNFs was re-evaluated under the
model by my own checker, and the repository's independent from-the-definition checker
`tools/pb/check_matrix.py` agrees with it on every count. So the codegree constraint is not
where the contradiction lives: **no refutation of these rows can be derived from
(L1)+(L3)+(L4)+pins**, and any future closure must consume (L2) essentially. The
`results/pb-codegree-2026-11-24/README.md` "sanity ladder" line (`--strength 0 --fp15` SAT,
`--strength 1 --fp15` SAT 1.7 s) is **not reproducible in this checkout**; on TT_d02 t=3
both of those CNFs are UNKNOWN at a 120 s cap. The reproducible SAT rungs are the ones with
(L2) removed, and those are what I certify below.

## Certificates

| # | instance | laws in the CNF | CNF sha256 (first 16) | vars / clauses | result | wall | conflicts |
|---|---|---|---|---|---|---|---|
| W1 | TT_d02 t=3 | (L1),(L3)+pins | `cc2675bb34896836` | 158,182 / 306,249 | SAT | 2.18 s | 34,208 |
| W2 | TT_d02 t=3 | (L1),(L3),(L4)+pins | `c4f010a4f75a4893` | 992,764 / 2,084,549 | SAT | 40.18 s | 185,780 |
| W3 | UU_d02 t=3 | (L1),(L3),(L4)+pins | `00b3394de4b3bde5` | 992,764 / 2,084,549 | SAT | 16.67 s | 43,363 |
| C1 | W3 + blocking clauses for W3's 1,549 mono triangles | as W3 + 1,549 | `1f07f469b3164ae2` | — / 2,086,098 | SAT | 6.05 s | 14,143 |
| C2 | C1 + blocking clauses for C1's 1,381 mono triangles | as C1 + 1,381 | `d60904b268d10b9c` | — / 2,087,479 | SAT | 17.74 s | 49,751 |
| U1 | TT_d02 t=3 | CLI `--strength 1 --fp15` (=(L1)-(L4)+footprints+>=13) | `2c3aae984b77d15d` | 1,091,978 / 2,405,915 | UNKNOWN | 120 s cap | 509,758 |
| U2 | TT_d02 t=3 | CLI `--strength 0 --fp15` (=(L1)-(L4)+footprints) | `5f2074f9b7aaeb07` | 1,012,602 / 2,252,045 | UNKNOWN | 120 s cap | 543,581 |
| U3 | TT_d02 t=3 | (L1),(L3),(L4)+footprint block, (L2) dropped | `7640344a1a90b2c7` | 1,012,602 / 2,128,621 | UNKNOWN | 120 s cap | 846,634 |

UNKNOWN means only "no answer within the cap"; it is recorded, not used.

Invariants of the decoded matrices (my checker; every number below is reproduced exactly by
`tools/pb/check_matrix.py`, including the 1452 / 1607 / 1549 / 1381 / 1385 mono-triangle
counts and the max red codegree):

| witness | mono triangles (L2 violations) | max red codegree | red deg hist {15,16} | ordinary deg range | deg(u),deg(v) |
|---|---|---|---|---|---|
| W1 TT (L1,L3) | 1452 | 16 (17 pairs > 14) | 16 / 42 | 13..14 | both red 16 |
| W2 TT (L1,L3,L4) | 1607 | 14 | 16 / 42 | 13..14 | both red 16 |
| W3 UU (L1,L3,L4) | 1549 | 14 | 20 / 38 | 13..14 | both red 16 |
| C1 | 1381 | 14 | 26 / 32 | 13..14 | both red 16 |
| C2 | 1385 | 14 | 32 / 26 | 13..14 | both red 16 |

In every witness `deg u = (13,14,14,16)` on (blue,green,yellow,red) in the order of
`check_matrix.py`'s printout, i.e. `deg u 3 = 16`, `deg v 0 = 13` — the kernel-checked
`K58.pb_root_blue_degree` root table, so the witnesses are consistent with the audited
reduction rather than fighting it.

## What the SAT verdicts mean, and what they do not

* W2/W3 are models of the pins + (L1) + (L3) + (L4). They are **not hosts**: they carry
  1,549-1,607 monochromatic triangles. They prove the *relaxation* is consistent, nothing
  about the child. In particular they do not touch the campaign's claim (`max codegree <= 14`
  with triangle-freeness).
* The consequence is deductive, not statistical: a set of clauses that is satisfiable has no
  refutation, so (L1)+(L3)+(L4)+pins cannot yield UNSAT by any argument. This decides, with a
  witness, what `tools/pb/cegar.py`'s design only guessed from an UNKNOWN: dropping (L4) and
  adding codegree blocking clauses keeps the hard law (L2) in the base (base UNKNOWN at 900 s
  in the report). The dual loop — keep (L4), add (L2) blocking clauses lazily — starts from a
  base that is SAT in 17-40 s, and I measured two iterations of it (C1, C2): each returns a
  model in 6-18 s, but the violation count barely moves (1549 -> 1381 -> 1385). Two
  iterations are no evidence of convergence; they only show the base stays cheap, so the
  loop is runnable, not that it terminates.
* The footprint block is *not* implied once (L2) is dropped: 0 of 14 shared sites in W2/W3
  have the 16-table footprint (or 16-minus-one), so W2/W3 say nothing about the `--fp15`
  rungs. And it does bite: the same base CNF plus the footprint block (U3, 44k more clauses)
  returns no model in 120 s at 846,634 conflicts, against SAT in 40 s without it (W2). So the
  measured point where this ladder stops being satisfiable is exactly the footprint block —
  the L2-derived constraint — which is therefore the cheapest rung in this family worth a
  future attack. One cap is not an UNSAT; it is the only measured non-SAT rung that is not
  simply the full child with (L2) written out.

## Correction to the record

`results/pb-codegree-2026-11-24/README.md` ends its ladder with
"`--strength 0 --fp15` SAT, `--strength 1 --fp15` SAT (1.7 s), full undecided". On this
checkout, for TT_d02 t=3, the CNFs those flags produce (`2c3aae984b77d15d`, `5f2074f9b7aaeb07`)
are UNKNOWN at 120 s. What is consistent with what I can build is the CEGAR table's
"(L1),(L3): degree laws + footprints — SAT, 1.7 s", whose law set has (L2) removed; my W1
(at 2.18 s, 306,249 clauses) is that rung with the footprint block also left out (I did not
re-run the footprint variant). Given that a
SAT claim in this same file once turned out to be a model of a different CNF, the ladder line
should name the law set and the CNF hash it was solved from, or be deleted.

## Scope and what remains unverified

* Only 2 of the 4 rows (TT_d02, UU_d02), only t=3, only one seed each. Not a closure, not a
  bound, not a statement about the other three t values.
* The (L2)-only-obstruction statement is about the CNFs I built with `tools/pb/encode.py`
  `build(..., laws=...)`; if the pins themselves were wrong the statement would be about a
  different instance. The pins are checked by `check_matrix.py` from the definition, but the
  four-row reduction still rests on the handoff's alignment census, which the repository
  cannot check (stated as external in the same README).
* `--strength 3` (5-cell red-cycle law) was not tested; U1/U2 caps mean "no answer", nothing
  more.
* My checker re-evaluates every clause of the CNF under the model (0 falsified), but it
  decodes with the encoder's variable convention `ev(a,b,c) = (a*58+b)*4+c+1`. The evidence
  that the convention is right is that the decoded matrix passes the repository's
  independent, definition-based `check_matrix.py` (pins, cell membership, symmetry,
  exactly-one colour, L3, L4) — not an assumption I made twice. Note also that L3 and L4 are
  verified *from the decoded matrix* (degree and common-red-neighbour counts), so the claim
  "this 58x58 colouring satisfies the degree laws and codegree <= 14" does not depend on the
  cardinality encoding being faithful.

## Reproduction

```bash
python3 build_laws.py TT_d02 3 out.cnf 134      # (L1),(L3),(L4)+pins ; laws=(1,3) for W1
K=.scratch/satcheck/bin/kissat
timeout 120 $K out.cnf > out.log                # exit 10 = SAT, model in 'v' lines
python3 verify_witness.py out.cnf out.log out.matrix.txt out.verify.json
python3 tools/pb/check_matrix.py TT_d02 3 out.matrix.txt   # exits 1 on (L2), as expected
python3 block_triangles.py out.cnf out.matrix.txt out_ceg.cnf   # one reverse-CEGAR step
```

Witness file hashes (sha256, first 16):
`l13_TT_d02_t3.matrix.txt` `7b792b2aa485dd6e`, `l134_TT_d02_t3.matrix.txt` `37f9038467e75ac0`,
`l134_UU_d02_t3.matrix.txt` `c0ae39c8e9b052fb`, `l134_UU_d02_t3_ceg1.matrix.txt` `3c5bd2a1b3baa9ba`,
`l134_UU_d02_t3_ceg2.matrix.txt` `da913e38cc6381a3`; verify-json hashes `3f6472630bbe294c`,
`343f56925ab8b108`, `9f512a1a754ad3fe`, `794646def1552cf9`, `c033a890ea6569b5` in the same order.

Files here: `verify_witness.py` (independent decoder/verifier), `build_laws.py`,
`build_l13.py`, `block_triangles.py`, `w/*.matrix.txt` (the witnesses), `w/*.verify.json`,
`w/*.log.gz` (kissat output incl. the `v` model lines). The .cnf files are deleted after
hashing; they are rebuilt deterministically by the commands above, and the hashes in the
table are the check.
