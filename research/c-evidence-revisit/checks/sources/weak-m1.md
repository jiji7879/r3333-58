# D1 (two-critical weak-profile sample): applicability record, not another timeout

Member m1, swarm smx58v9vn, direction d2 (registration text: settle whether the
`--dense` row formula and the final-release row formula are the same object on
the 68-row two-critical sample, and what that implies for transfer).

Nothing here is a Ramsey bound, a cover/profile conclusion, or a case closure.
No solver run was spent: the outcome is the exact applicability record the
ticket asks for, with every number reproduced by script in this directory.

## 1. What was settled: the two encodings are *nested*, not equal

`tools/pb/balance.py --dense` calls
`.scratch/k58/dense.py: marked_threshold(..., full_root=False)`.
The retry tier of `run_cover.py` calls the same function with
`full_root=True` (`.scratch/k58/run_cover.py:116`), and the receipts of the
68-case probe confirm `full_root: true` at that tier. So the 68-case retry
result is a statement about the release encoding, and the first tier about the
weak one; they are different formulas.

Rebuilt from the ledger (`.scratch/k58/case-ledger.jsonl.gz`), row by row:

| row | profile | pins | dense extras / aux | release extras / aux | total clauses dense / release |
|---|---|---:|---:|---:|---:|
| `000d21f2cf01` | (15,15,14,13) | 404 | 38,195 / 11,775 | 58,423 / 22,111 | 173,594 / 193,822 |
| `0b3647a112ec` | (16,16,14,11) | 448 | 48,549 / 12,743 | 67,111 / 22,235 | 183,992 / 202,554 |

(total = host(58) 134,995 + pins + extras; both `extras` counts equal the
stored `first`/`retry` receipts in
`runs/2026-11-21-two-critical-probe/receipts/` exactly.)

**Inclusion, checked mechanically (`embed_check.py`).**  Walk both variants
block by block (threshold group per (x,c), support block per arm group, then
each at-least requirement separately). Edge literals must agree exactly, aux
literals must agree with an injective map sigma, and every block's new aux
variables must all be shifted by one common offset. Then apply sigma to the
dense extras and compare as a multiset with the release extras.

| row | dense extras | release extras | sigma | clauses of dense missing from release |
|---|---:|---:|---:|---:|
| `000d21f2cf01` | 38,195 | 58,423 | 11,775 (injective) | **0** |
| `0b3647a112ec` | 48,549 | 67,111 | 12,743 (injective) | **0** |
| `00457a253b04` (case1634's row) | 34,031 | 53,805 | 11,235 (injective) | **0** |
| `116f90aaf7f3` | 38,195 | 58,423 | 11,775 (injective) | **0** |

So, for these rows and structurally for the whole family (the release does the
same per-(x,c) groups plus the extra colours plus the `root` requirement):

    host + pins + extras(full_root=False)   <=   host + pins + sigma(extras(full_root=True))

**Consequence, in the only direction that transfers:** SAT(release) =>
SAT(dense), hence UNSAT(dense) => UNSAT(release). The dense formula is a strict
relaxation. The converse fails: a certificate of the release formula says
nothing about the dense formula, and SAT(dense) decides nothing.

`|lit| <= 6612` content: `edge_only_extra_clauses = 0` in both variants on every
row above, so the edge-variable clause set of a row formula is exactly host(58)
plus the pinned units. Confirmed independently of the earlier six examples. Note
this is a *syntactic* statement: the extra constraints act through the guard
variables, which the summary at-least requirements force on (`root`: bound 29 of
56 groups on `000d21f2cf01`; bound 31 of 56 on `0b3647a112ec`).

## 2. The newer record is not a pinning mechanism, and it runs on the *weak* formula

`research/k58-row-00457a253b04/K58-row-handoff/formulas/row.cnf`
(sha256 `9b408ba408d1ebc15ed7f3be798f3e94bdbac43feee01023e4e10ccc1b6fdd71`)
is **clause-multiset identical** to
host(58) + units(family, placement) + `marked_threshold(..., full_root=False)`
for row `00457a253b04`: 169,339 clauses, 17,847 variables, 0 clauses missing,
0 extra. It is the `--dense` cover-row CNF, bit for bit as a clause set.

The release variant of the same row is 189,113 clauses / 27,971 variables:
19,841 clauses and 10,124 variables larger.

Therefore the case-1634 DRAT (889,123,916 bytes, `s VERIFIED` in 412.9 s) is a
certificate for the *weak* formula. By section 1 it closes the release formula
only *semantically* - a DRAT proof cannot be replayed on a clause set it was not
produced for - and that semantic step is exactly the inclusion verified above.
This is a conditional closure relative to the release queue, not a direct one.

Its own README already says the accepted content is direct-row only
("does not use UPDATE_5's capped-level N+1 certificate, a capped-to-row
projection, ... placement completeness, catalogues, symmetry, orbit transport,
relabelling or any timeout"). Cost: 385 s solve
(`.ultramath/smx3ie1g4/m2/work/REPORT.md:168`) plus 412.9 s check - about 800 s
per row, against `run_cover.py`'s `CHECK_SECONDS = 300` drat-trim cap.

## 3. Why none of the 68 two-critical rows can inherit it

* **Different rows.** `00457a253b04` has profile (15,14,14,14), root kinds
  `['U','-','-','-']`: one critical block. It is a member of the one-critical
  family (m2's 469 cases), not of the five two-critical profiles. It is not in
  `runs/2026-11-21-two-critical-probe/CASES.tsv`.
* **No case refinement exists to inherit.** The case-1634 argument is about one
  of the 125,248 47-literal cases of `row.cnf`. Every one of those 125,248 pin
  sets contains variables above 6612 (the four guards 11598, 12076, 12554,
  13032). Every unit of every one of the 68 sampled cover rows is an edge
  literal: max `|lit| = 6503` over all 68. So no cover row's unit set can
  contain any case pin set: a cover row is never a refinement of a case of
  `00457a253b04`, and the pin literals are not even variables of the cover
  formula. The transfer would have to be the semantic implication
  `cover formula |= row.cnf`, which nobody has stated or proved, and which is
  not a syntactic inclusion (193,822 vs 169,339 clause lines on the two objects).
* **Catalogue completeness cannot reach these profiles.** Complete catalogues
  are established only for orders 14, 15 and 16
  (`results/k58-catalogue-completeness-2026-11-30`), and that record states that
  no case/row/cover result follows from it. All five two-critical profiles
  contain a part <= 13 - (15,15,14,13) a 13, (16,15,14,12) a 12,
  (16,15,13,13) a 13, (16,16,14,11) an 11, (16,16,13,12) a 12 and a 13 - and no
  `r333_11/12/13` catalogue exists anywhere in the repository, so the pinning
  hypothesis is not even formable for a single row of the sample.
* **The positive placement branch adds nothing here.** `case1500`'s accepted
  piece is a 50-literal placement branch, UNSAT with an 845 MB proof, that
  "adds zero hard-parent or frozen-cover exclusions"; its own negative residual
  was `s UNKNOWN` at 600 s. The 50-literal list is a fully specified placement
  of that case and is not a clause valid on any cover row.

## 4. What a revisiting run would actually be, and why it was not spent here

The only transferable item is the budget regime: direct `row.cnf + units` runs
at a ~10 minute cap. That is 5.5x the 385 s that closed case 1634 and 8.6x the
retry tier's 70 s, applied to a formula 11.7 % larger in clauses than the first
tier (193,822 against 173,594 for `000d21f2cf01`), with a checker cap of 300 s
that the one known comparable proof (412.9 s) already exceeds. `review/WEAK_PROFILE_EXPERIMENT.md`
records CaDiCaL emitting 644 MB in 120 s *before* returning UNKNOWN on this
class, so a retained certificate is itself improbable inside the cap.

A 300 s attempt on one of these rows would therefore repeat the measured
baseline at 4.3x, not test new structure; the swarm's <=4 attempts are better
left unspent. That is the decision this record is meant to support.

## 5. Files

* `enc_relation.py`, `enc_relation.json`, `enc_relation.log` - the four-variant
  rebuild, counts, hashes, per-group structural trace.
* `embed_check.py`, `embed_check.json` - the sigma/multiset inclusion test.
* `row1634_identity.py`, `row1634_identity.log` - `row.cnf` vs dense/release.
Both scripts assert the library output equals the instrumented trace, so the
structural comparison is checked against the real encoder, not a reimplementation.

## 6. Limits

* The inclusion is verified on four rows (three profiles, plus case1634's row),
  not proved for the family. The structural argument - identical per-(x,c)
  groups, identical `all_critical` bound, release adds colours and a `root`
  requirement - is what extends it, and that argument is read off
  `dense.py:79-139`, not formally verified.
* `row.cnf` identity is one row and one encoding (no `--balance`); it says
  nothing about the balance-injected formulas used for (15,14,14,14).
* No solver was run; no certificate was produced or replayed.
