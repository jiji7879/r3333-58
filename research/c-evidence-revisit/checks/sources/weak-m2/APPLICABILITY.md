# D2: does the newer CATALOGUE-PINNING / N+1-PLACEMENT layer reach the one-critical rows?

Answer: **no**, and the obstruction is exact and located. 0 solver runs were spent (the ≤4-attempt
budget is untouched), no DRAT residue was produced, and nothing outside this directory was modified.

All numbers below were recomputed here from the pinned bundle `dist/k58-solver.zip`
(`k58/case-ledger.jsonl.gz` sha256 `d34e8b27689d9ecb0e472634624e2e9505ec18616e70ac329c0add23dc5c62ed`,
113,179 rows) and the pinned binaries in it (Kissat 4.0.4, drat-trim). Scripts: `evidence/`.

## 1. The 51-row sample: what is actually reproducible

* One-critical population, exactly as `tools/solve_weak.py` selects it: profile `(15,14,14,14)` 381
  rows + `(16,14,14,13)` 88 rows = **469**, all `OPEN`. This matches the 469 in
  `review/WEAK_PROFILE_EXPERIMENT.md`.
* The **42-case 60 s sample is deterministically reproduced** by the documented command
  (`tools/solve_weak.py ... --limit 42 --shuffle 7`): sort the 469 by `id`, `random.Random(7).shuffle`,
  take 42. Result: 34 rows `(15,14,14,14)` + 8 rows `(16,14,14,13)`, all `OPEN`. Stored in
  `evidence/sample42.json`.
* The **9-case 300 s subsample's seed is not recorded anywhere in the tree**, so the "0/51" cannot be
  split into 42+9 from the repository alone. Treat the 9 as unreproducible (a data gap, not evidence).
* The row the newer machinery works on, `00457a253b0423e4…` (profile `(15,14,14,14)`, `OPEN`), **is in
  the 469** — sorted index 0 — but sits at shuffle position 271, so it is **not in the 42**. The newer
  work has therefore not touched the 42-case sample at all.

## 2. Formula identity: the pinning layer is on the *full_root=False* encoding

Byte-for-byte reproduction (this run):

```
dense.marked_threshold(family, units(family,placement), charge,
                       tables=True, total_critical=True, full_root=False)
  + gluing.host(58)  ->  sha256 9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
  row.cnf (research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf)
                     ->  sha256 9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71
IDENTICAL (3255841 bytes, 17,847 vars / 169,339 clauses)
```

So `row.cnf`, and with it the whole pin-node / case-47 / case-1634 layer, is the campaign encoder at
**`full_root=False`**. The same row at `full_root=True` (the release encoding) gives
**189,113 clauses, maxvar 27,971** (aux clauses 53,805 vs 34,031). The two sampled rows, same pair:

| row | profile | fp clauses / maxvar / sha256 | fr clauses / maxvar / sha256 |
|---|---|---|---|
| `d5de51db6dc25796…` | (15,14,14,14) | 171,741 / 18,039 / `9f6ee13e74b1384b…` | 192,031 / 28,423 / `65a4993f432d86c8…` |
| `0807b43e137cc484…` | (16,14,14,13) | 179,460 / 18,711 / `95dbd353699efa20…` | 199,102 / 28,767 / `f02cea6f27142182…` |

(full hashes in `evidence/two_rows.json`.)

## 3. What a case pin is, and which part is semantic

`case_pins(case)` = 4 auxiliary **sender-guard** literals (`11598 + 478·(v-17)` for the pilot row) plus
43 signed **edge** literals `±var(17,y,1)` over the 43 outside vertices. Semantically it says
"vertex 17 is a sender, and here is exactly which outside vertices lie in its colour-1 neighbourhood".
That statement is encoding-independent. But as a **clause set** it is not: the 4 guard literals are
auxiliary variables whose numbers depend on the encoding variant (maxvar 17,847 fp vs 27,971 fr on the
pilot row). **Pinning is semantic; it is syntactic only on the fp formula.** Any claim that a case
closure attaches to a *release* row CNF is false at the literal level.

## 4. The placement/canonical-support step is row-conditional (this is the real break)

`case_list` size is exactly `11·1024 + 90·1024 + 11·992 + 11·992 = 125,248` for the pilot row, from
|free 5-sets of class 0| = 11, |free 4-sets| = 90, times `canon_support(spec,tail,k) ∈ {32,31}`.
Verified: `len(case_list) == 125248` and index 1634 `== ('555',(1,3,6,7,12),(30,32,33,35,36),(45,49,50,51,52))`.

`canon_support` hardcodes `SPEC_C={30..34}`, `TAIL_C={35..43}`, `SPEC_D={44..48}`, `TAIL_D={49..57}`,
i.e. **the pilot row's marked-neighbourhood split into specials and twins**. The split is not constant
across the profile — recomputed here:

| row | colour-1 neighbours of vertex 16 (from the row's own positive units) | class split |
|---|---|---|
| pilot `00457a253b04` | `{0,1,3,6,7,12} ∪ {30..34} ∪ {44..48}` (16) | 5 / 5 / 5 (root included) |
| `d5de51db6dc25796` | `{0,2,3,6,8,13} ∪ {30,31,32,33} ∪ {44,45,46,47,48}` (15) | 5 / **4** / 5 |
| `0807b43e137cc484` | `{1,4,6,8,15}` (5) | 5 / **0** / **0** |

The 32×31 canonical-support family therefore is *not* a covering family for those rows: on `d5de51db`
vertex 34 is outside the marked neighbourhood yet is treated as a "special", and on `0807b43e` there are
no class-2/class-3 specials at all. The 125,248-case cover is a property of **one row's twin action**,
not of the profile. The catalogue-completeness theorem itself (K14/K15/K16 exact: 115/2/2 classes,
`results/k58-catalogue-completeness-2026-11-30`) *does* transfer — it is a pure graph statement — but
the transport from catalogue classes to canonical supports is not established for a second row.

## 5. Even on the pilot row the layer does not close it

`results/k58-bare-parent-open-2026-12-01`: certified state **65,790 exclusions / 28,738 effective cases
remaining / 8,061 open hard parents** of the 94,528; three fresh hard parents (1149, 1529, 1553) each
took one 600 s CaDiCaL run with no `s` line → `OPEN`. The case-1634 "direct row proof" is one case of
125,248 (889,123,916-byte proof, 412.9 s drat-trim), and its own record states that no row, profile or
cover conclusion follows.

## 6. Verdict — the exact obstruction, in order of force

1. **Structural (decisive).** The canonical-support enumeration whose completeness carries the
   125,248-case partition is keyed to the pilot row's special/tail split. Two sampled one-critical rows
   have splits 5/4/5 and 5/0/0, verified here, so `case_list` is not a cover of their sender's colour-1
   placements. Fixing that means re-deriving and re-proving the twin/orbit action per row — new
   mathematics and new enumeration per row, not a transfer.
2. **Literal-level.** The 4 guard literals of every case pin are auxiliaries of the `full_root=False`
   encoding; release rows are `full_root=True` with a different aux map (maxvar 18,039 vs 28,423 and
   18,711 vs 28,767 on the two sampled rows). No case pin set is a clause set of a release CNF.
3. **Coverage in fact.** The pilot row — the single one-critical row that this machinery *is* attached
   to — stands at 28,738/94,528 with 8,061 hard parents after two weeks of dedicated swarm work, and
   the newest hard-parent tier produced three verdict-free 600 s runs.

**Consequence for resource use.** No certificate for any of the 469 one-critical rows is obtainable from
the catalogue-pinning / N+1-placement layer at any budget in the 60–300 s class, and no further
60–300 s sweep over those rows is licensed by it. The stale "0/51" remains what it always was: a
completeness-limited budget result, not evidence about the rows. The only sound continuation of this
machinery is to finish row `00457a253b04` itself on its `full_root=False` CNF, where it is already
attached and 8,061 hard parents remain; and the only sound route to the other 468 rows would be a
per-row re-derivation of steps 1 and 2, at pilot-row cost.

Nothing here is a row, profile, cover, Lemma-L or Ramsey claim.
