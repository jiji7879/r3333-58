# D4 — pb-codegree correctness audit: did the three "proved with checks" entries use the inverted d16 gadget?

Member `m1`, swarm `smx57vvk2`. Direction d2 on the board. No closure is claimed
here, and nothing in this file is counted as a Ramsey bound. Everything below was
re-run in this session; the commands are at the end.

## 0. What the "three entries" are

The pb-codegree batch is `results/pb-codegree-2026-11-24/` with its ledger entries in
`research/r3333-58/ledger.md`. The entries in that batch marked **PROVED and carrying
a CHECK** are exactly three:

| entry | claim | covering CHECKs |
| --- | --- | --- |
| **#33** | root degree table (16,13,14,14), opposite spokes blue, cell sizes 5,5,5,5,9−t,t,t,9−t | #40 (model), #43/#44/#45/#46 (four Lean developments) |
| **#34** | the nine-footprint theorem: a shared site's red chart has footprint FULL, or FULL minus one unit in one positive cell | #41 (compute) |
| **#35** | sound covering split of all 20 children into 5,640 branches (1,128 branch graphs) | #42 (compute) |

`#36` is the fourth pb-codegree entry and the only one that ever used the gadget; it is
already marked TRIED and retracted.

**Verdict: none of the three used the defective gadget, and all three survive.** The
defect is confined to `--all16` / `--some15` / `--z15` / footprint paths of
`build()` in `tools/pb/encode.py`, which none of #33, #34, #35 reaches. Evidence for
each, and for the scope of the defect, follows.

## 1. The defect, at clause level

`tools/pb/encode.py` at `0b1dd92` built the two guarded literals of the degree-16
split as

```
g  (  -y, l), (  -y, d16), ( y, -l, -d16)      # "at least 16 of g"
h  (  -y, l), (  -y, d16), ( y, -l, -d16)      # "at most 15 of h"
```

Exhaustive truth table over (y,l,d16) for those three clauses leaves exactly
`{(F,F,F),(F,F,T),(F,T,F),(T,T,T)}`, i.e. **y ↔ (l ∧ d16)**. The repaired encoder at
`1d34469` flips two literals (`(-y,-d16)`, `(y,-l,d16)`) and leaves
`{(F,F,F),(F,F,T),(F,T,T),(T,T,F)}`, i.e. **y ↔ (l ∧ ¬d16)**. (Both tables are printed
by `work/d16_audit.py`, part 1.)

Under the `--all16` units `[d16_z]`, for every shared site z the first cardinality
becomes `red(z) ≥ 16` and the second becomes `red(z) ≤ 15` **over the same 57 red
literals**. The contradiction needs no other clause of the 58-vertex problem.

## 2. Certificates I produced (all in `work/`, one solver process at a time)

| instance | result | clauses | proof | sha256 (cnf / proof) |
| --- | --- | --- | --- | --- |
| 0b1dd92, laws=(L1) only, `--all16 --no-footprint` | **UNSAT**, drat-trim `s VERIFIED` | 52,673 | 734,713 B | `f3b43f7e…` / `89ddd804…` |
| same, `--all16` off (control) | SAT | 11,835 | – | `f730ab26…` |
| 1d34469 (repaired), laws=(L1,L3), `--all16` | SAT, 0.6 s | 500,957 | – | `e0ceb852…` |

So the all-16 hypothesis is **unsatisfiable from (L1) and the pins alone** under
`0b1dd92`, while the repaired encoder makes the same hypothesis satisfiable. That is
the whole defect, and it is why the ledger was UNSAT in ~20 s per row.

**Provenance of the ledger is exact, not assumed.** Rebuilding `UU_d02 t=1 s=1` with the
`0b1dd92` encoder gives sha256 `1ea47e4a931adb6c…`, identical to `all16-ledger.tsv`; the
proof I generated is `e01c3f6f1479cf84…`, also identical to the ledger's, and replays to
`s VERIFIED` (2.9 s, 3,461,226 B). Two strength-3 rows reproduce their CNF hashes too
(`TT_d02 t=2 s=3` `6cff5d27…`, `TT_d04 t=5 s=3` `718942…`). So the ledger's 40
certificates are correct proofs *of the wrong formulas*, and the fault is the encoder,
not the replay.

`work/core_audit.py`: the replayed proof of that row is carried by **1,408 of its
2,402,681 clauses (0.06 %)** — the same phenomenon the retraction reported as a
"1,514-clause core".

## 3. Entry-by-entry

**#33 (root degree table).** No CNF is built anywhere in this entry: it is an
equality-case count needing only R(3,3)=6, plus a kernel-checked Lean development, and
four independent Lean proofs are registered. Nothing in it touches `encode.py`, so the
d16 guard cannot reach it. I re-checked its data layer: both K16 templates in
`tools/pb/pbdata.py` are symmetric, triangle-free and 5-regular in each of the three
colours, and the cell table sums to 38 for every t in 0…5. verdict: **unaffected** (I did not recompile the Lean developments — the d16 question does
not need them, and #43–#46 already record four judge-side compilations).

**#34 (nine footprints).** The five implementations named (`tools/pb/footprint.py`,
m6 `check_footprints.py`, `certify_footprints.py`, `sat_footprints.py`, m8
`check_footprint_certificate.py`) **import no encoder at all** (grepped: zero hits for
`from encode import` / `import encode`), and each builds its own K15/K16 CNF of
3·n·(n−1) variables. Not reachable from the gadget.

Artifact status: the 34 DRAT refutations are **not in the repository** — m6's
`footprint_suite/` keeps the CNFs and the CaDiCaL logs but every `.drat` is gone
(`footprint_manifest.json` retains only their sha256). So the historical replay cannot be
re-run. I re-derived the whole statement instead (`work/footprint_redrive.py`):

* 492 candidate footprints (60 of order 16, 432 of order 15), from the degree
  conditions alone;
* 449 die by hand (M[i][j] ≥ 3 for i≠j forces three vertices to the one remaining
  colour, a monochromatic triangle);
* 34 are UNSAT, each with a **fresh** proof and a strict drat-trim replay (34/34
  `s VERIFIED`);
* 9 are SAT, each model checked clause by clause against my own CNF, and **all 9 are
  FULL = ((0,2,2),(2,2,1),(2,1,2)) or FULL minus one unit in one of the eight positive
  cells — nothing else survives**.

Verdict: **unaffected, and independently re-derived**.

**#35 (covering split).** `repeated_pair_cover.py` and `check_cover.py` import only
`layout` and `cellmap` from `encode.py`; the 0b1dd92→1d34469 diff touches lines 96,
184, 197, 251 only and leaves both functions byte-identical. The central artifact
`cover_cases.json` was **missing from the repository**; I regenerated it and got
sha256 `93829e898de1a693…`, identical to the hash recorded in `COVER_AUDIT.txt`, then
ran the independent reader on it: `INDEPENDENT COVER AUDIT PASSED`, 5,640 unique ids,
1,128 branch graphs, all 29,120 raw block/triple choices mapped with multiplicity
2·(triple orbit size), automorphisms and root exchange reconstructed.
Verdict: **unaffected and reproducible**.

## 4. Exposure map of the gadget (the only entry it reaches)

| entry | uses `build()`? | gadget reachable? | status |
| --- | --- | --- | --- |
| #33 | no | no | stands |
| #34 | no (own K15/K16 CNFs) | no | stands, re-derived |
| #35 | only `layout`/`cellmap` | no | stands, regenerated |
| #36 (all-16, 40 rows) | yes, `--all16 --no-footprint` | **yes** | already retracted; re-derived here as vacuous |
| #37 (`cegar.py`) | added in `e55fa1d`, after the fix; `strength=3, fp15=True`, no all16/some15/z15 | no | unaffected |
| #38 (`--strength 3 --fp15`) | `fp15` only exists after `1d34469` | no | unaffected |

Outside `.scratch/` and `.ultramath/`, the only callers of the gadget flags are
`tools/pb/sweep_all16.py` (the void batch) and `tools/pb/selftest.py` (the polarity test
written to catch exactly this). No repository-level closure anywhere still cites an
all-16, some15 or z15 run.

## 5. One correction the retraction missed

The retraction removed the 40-row closure but left this sentence in
`results/pb-codegree-2026-11-24/README.md` ("What is open", item b):

> under the degree laws plus the footprints, every one of the 14 shared sites can
> individually be the degree-15 one (14/14 SAT, 4–7 s each)

Those runs cannot have contained the footprints. Every clause the footprint block
emits is prefixed with `-d16_z`, and this gadget forces `d16_z` false for **every** z
(part 2: the all-16 instance is UNSAT from (L1) and pins alone). With all `d16` false,
every footprint clause is satisfied vacuously, and `¬d16_z` is exactly "shared site z
has red ≤ 15", so each run measured *all 14 sites at red 15, degree laws only*. A
strength-3 + `fp15` solve, by contrast, did not finish in 900 s, so 4–7 s is not
available on the repaired formula.

The weaker conclusion survives: the degree laws alone admit a model with all fourteen
shared sites at red 15, so no site is excluded by counting alone. What is **not**
established is the footprint-strengthened form, and route 3 in that README ("it cannot
be arithmetic") rests on the strengthened form. Open check, one command:

```
python3 tools/pb/encode.py TT_d02 3 z.cnf --strength 1 --fp15   # then pin one site to 15
```

## 6. What cannot be recovered

* The 40 historical DRAT files of the all-16 batch: deleted by `sweep_all16.py` after
  verification. Only the ledger's sha256 values remain; the CNFs are reproducible
  byte-identically and I reproduced one proof byte-identically, so the loss is not
  material.
* m6's 34 K15/K16 `.drat` files: gone. The 34 UNSATs are re-derivable in seconds and I
  re-derived them with fresh hashes; the historical bytes are not checkable.
* m6's `cover_cases.json`: gone from the tree, regenerated byte-identically here
  (9.6 MB, kept at `work/cover_cases.json`).

## 7. Reproduce

```
cd <repo>
python3 .ultramath/smx57vvk2/m1/work/d16_audit.py          # §1–2, ~10 s, 3 solves
python3 .ultramath/smx57vvk2/m1/work/core_audit.py         # §2 core, ~3 s
python3 .ultramath/smx57vvk2/m1/work/footprint_redrive.py  # §3 #34, ~3 s, 43 solves of <= 720 vars
python3 .ultramath/smx57vvk2/m1/work/repeated_pair_cover.py && \
python3 .ultramath/smx57vvk2/m1/work/check_cover.py        # §3 #35, ~22 s
```

Solver budget used: no profile row was solved; the only solves are the three gadget
instances above (largest 2.4 M clauses, 2.9 s), 43 instances of at most 720 variables,
and one 300 s-class cap never reached. Solver: `.scratch/satcheck/bin/kissat` 4.0.4;
every UNSAT counted here was replayed with `.scratch/satcheck/bin/drat-trim` in its
default strict mode (no `-i`, no `-w`).
