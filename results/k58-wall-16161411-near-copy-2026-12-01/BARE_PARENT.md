# K58 row 06861a3df60c… — direction (2): exact parent identity and one native CaDiCaL 600 s run

## Outcome

**OPEN — bounded measurement only.** The row is not refuted, no satisfying model exists in hand,
no clause beyond the frozen parent was derived. The frozen cover is untouched by this member:
it only ever read `.scratch/k58/`, the frozen encoder and the row's ledger record, and wrote
nothing outside `.ultramath/smx49uy1n/m2/`. No production ledger, queue, release or certificate
was opened for writing, so 11,585 OPEN / 101,594 CERTIFIED cannot have moved.

## 1. Parent identity (checked before solving)

Rebuilt from the row record in `.scratch/k58/case-ledger.jsonl.gz` with the frozen encoder,
recipe `full_root=False, tables=True, total_critical=True`:

| quantity | expected | rebuilt |
|---|---|---|
| SHA-256 | `90d06e3254f64986032a66f619ba6e7ae273d89850a7d245b7992e0b860f56ae` | same |
| `p cnf` header | 19,533 vars, 184,335 clauses | same |
| bytes | 3,493,016 | same |

Composition: 134,995 host clauses + **438 unit clauses** + 48,902 auxiliary clauses.

Stronger than the digest: the rebuilt file is **byte-identical (`cmp`)** to
`.scratch/k58-row-16161411/plain-ca2/parent.cnf` *and* `…/plain-ca2/working.cnf`, i.e. to the
actual input of the earlier CaDiCaL attempt on this row — so the identity is anchored to a
retained file, not only to a published hash string.

`tables=True` is **not** inert on this row: without it the auxiliary part is 22,007 clauses,
so 26,895 clauses are the 15 class-1 support tables. Any claim that this row's parent equals
a `tables=False` parent is wrong.

## 2. The one controlled run

```
.scratch/k58-candidate-smoke/k58-solver/color-resolved-wallcc/bin/cadical-2.1.2 \
    --seed=0 -t 600 parent.cnf proof.drat
```

* binary SHA-256 `a4a6dc61458f4fbb86cd4084e0249b0e93aae239816d58c3fb707a0a0bc7e48b`,
  CaDiCaL 2.1.2, the same build as the recorded 180 s attempt; seed 0; eager binary DRAT.
* exit code 0 at the wall limit, **no `s` line**, `total real time 600.00 s`,
  `total process time 599.27 s`, max RSS 123.71 MB.
* work done: **5,766,044 conflicts** (9,622/s), 13,216,697 decisions, 2,197,222,441
  propagations, 5,620,592 learned clauses.
* the truncated trace (941,222,043 bytes,
  `32443473a05909ee68da2f4018a710b69b146c45b6fc92beb286ddfe2df1d38a`) was fingerprinted and
  deleted. **It was never given to `drat-trim`** and no replay is possible or licensed: there is
  no verdict, so there is no proof claim of any kind.

Comparison with the measurements that already existed on this exact parent:

| run | engine | budget | reached | outcome |
|---|---|---|---|---|
| this run | CaDiCaL 2.1.2, seed 0 | 600 s wall, **no conflict cap** | 5,766,044 conflicts | OPEN |
| `.scratch/k58-row-16161411/plain-ca2/leaves/r/receipt.json` | same binary | 500,000 conflicts (180 s wall allowance) | 500,001 conflicts in 50.6 s | OPEN |
| recorded Kissat 600 s (prior write-up, not re-run here) | Kissat | 600 s | 10,349,282 conflicts | OPEN |

The earlier CaDiCaL measurement never reached its 180 s allowance — it stopped at the
500,000-conflict cap after 50.6 s. This run is therefore the first wall-bounded CaDiCaL
measurement on the row and gives **11.5× its conflict count**, still OPEN.

## 3. Exact structure of this parent (independently decoded)

Vertex 0 is the root. Its four colour classes are `{1..16}` (kind T), `{17..32}` (kind U),
`{33..46}` (free, 14) and `{47..57}` (free, 11). Internal edges of class 0 are never colour 0,
internal edges of class 1 are never colour 1; the U/T templates are pinned on the first two
16-sets and on a 15-vertex root.

The marked root is pinned through vertex 17:

```
N_1(17) = {0, 1, 3, 7, 12, 33, 34, 35, 36, 37, 47, 48, 49, 50, 51}     (exactly)
```
and the other 42 colour-1 edges at vertex 17 are pinned FALSE. Hence **d_1(17) = 15 exactly**,
not "≥ 14": vertex 17 is saturated and carries no guard.

The charge machinery, instrumented on the frozen encoder (`decode3.py`), emits exactly **33
cardinality constraints** (aux clauses 48,902):

* 31 ticket guards, one per vertex `x ∈ {1..16} ∪ {18..32}`: "at least 14 of the free edges
  from `x` to vertices outside `x`'s class are the class colour". Sizes: `10 of 30` for
  `x ∈ {1,3,7,12}` (4 edges already pinned), `14 of 41` for the other twelve class-0 vertices,
  `14 of 41` for all fifteen of `x ∈ {18..32}`.
* because the edge to vertex 0 is always pinned in the class colour, each guard literally says
  **d_t(x) ≥ 15** for `t` the class of `x`.
* `6 of 15` over the guards of `{18..32}`, and `6 of 31` over all guards: charge 7 = vertex 17
  (free) + at least 6 more, of which at least 6 must lie in the arm class.

Level-0 propagation of the exact parent (`bcp0.py`, no assumptions): 1,813 literals fixed,
**396 edges determined**, **1,257 undetermined** (215 with some colours excluded, 1,042 wholly
free), **0 of the 12,921 auxiliary variables assigned**. So no ticket guard is decided by
propagation: the whole charge structure is inert at level 0. (This reproduces the earlier
"1,257 undetermined edges, no auxiliary literals assigned" audit independently.)

## 4. Scope: what this run does and does not establish

* It does not establish UNSAT, SAT, or any closure, for this row or for any subcase.
* A longer run is not a theorem. The 600 s number is a measurement; the honest statement is
  "CaDiCaL 2.1.2, seed 0, exact parent, 600 s, OPEN".
* Nothing here transfers to row 00457a253b04 (profile (15,14,14,14), charge 5): different
  profile, different class layout, different pinning.

## 5. What a smarter next attempt needs (structural facts)

1. The only free "sender" relation is inside the arm class: 15 vertices `18..32`, each needing
   **≥ 13 of its 40 free colour-1 edges** (plus the pinned edge to vertex 0) before its guard can
   be true, and at least 6 of the 15 must be true. Vertex 17 is the one saturated sender.
2. Consequently a near-copy / second-sender family for this row must be built on pairs of
   vertices inside `{18..32}`, with the overlap measured against the pinned
   `N_1(17) = {0,1,3,7,12,33..37,47..51}`. Any argument phrased on class-0 vertices has the
   wrong sign: class-0 guards carry **no support tables** in this encoding (`tables` only fires
   for `c == arm`), class-1 guards do.
3. Since propagation decides nothing, a useful new clause must come from an exact counting or
   overlap argument over the 40 free edges, verified as RUP/RAT against
   `90d06e32…`, not from longer runs or from guard-level case splits alone.

## 6. Artifacts and re-verification

`python3 verify.py` re-runs every check below and prints `ALL CHECKS PASSED`:

| file | content |
|---|---|
| `parent.cnf` | the byte-exact frozen parent (sha above) |
| `build_parent.py` | rebuild from ledger + frozen encoder, prints the identity table |
| `cadical.log`, `receipt-600s.txt` | full solver log and the run receipt |
| `decode.py`, `decode2.py`, `decode3.py`, `cardinality-constraints.txt` | unit/guard/charge decode |
| `bcp0.py`, `level0-census.txt` | level-0 propagation census |
| `verify.py` | independent re-check of identity, run record and census |

`verify.py` also confirms the target row is still `OPEN` in the ledger it was read from and that
the only global file it touched is that read-only gzip.

## 7. Status of this direction

Direction (2) is complete: one new engine/budget measurement, exact identity, honest OPEN,
plus the structural decode that constrains what (1) and (3) can legitimately claim.
