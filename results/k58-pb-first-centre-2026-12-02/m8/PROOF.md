# Exact centre-1/centre-2 overlap subdivision

## Status and scope

This is a finite second-level case construction for the supplied perfectly
balanced K58 encoder, **not** a SAT result and not a proof of the remaining
`(15,14,14,14)` wall. No solver was called. The current production wall and the
actual Ramsey bound are unchanged.

The attachment SHA256 values used here are:

| file | SHA256 |
| --- | --- |
| `pb58c.py` | `bf0b5afc47bbeac0e4eda416a987c1ca833c0113ad6e413b19331c2e71c1c56c` |
| `pb58w.py` | `410777edd1a82a380b50d597a694be3ff608fb10b99dbaae3e49d68a67b38c58` |
| `pb58w_run.py` | `7530d09ec588bb65d3b8fd9aac5d49a77528a4011e3740c2666c14350781db67` |

The code and receipts are relative to `.ultramath/smx5txy4h/m8/`.
All template positions and palettes below are zero-based. Red is attachment
colour 0; template colours become physical colours 1,2,3.

## 1. The two supports

Let the three outer root cells be `X1=16..29`, `X2=30..43`, and
`X3=44..57`, each of size 14. Let `S_a=N_red(a)` for an arm centre `a`.

For centre 1, `pb58c.build` explicitly pins

```
S_1 = {0} union L_1,       L_1 = L_11 union L_12 union L_13,
L_1c subset X_c.
```

Its template/palette/root case pins determine `a_c=|L_1c|`, a permutation of
`(4,5,5)`. The layout in `pair_split.py:layout` is the attachment's order: host 0
is the selected root position, and other positions fill the selected cells in
order. There is no extra common-red point in the root arm A, because all its
internal template edges are non-red.

For centre 2, the attached witness has both directions of the support mapping.
Every mapped candidate is red, every position has exactly one host, every host
has at most one position, and every red candidate is mapped to a position.
Thus it gives 15 distinct red neighbours among `{0} union X1 union X2 union X3`.
Root units make 0 red to centre 2. The global cap `d_red<=15` makes the image
exactly the red neighbourhood. Consequently

```
S_2 = {0} union L_2,       L_2 = L_21 union L_22 union L_23,
|L_2| = 14.
```

The existing centre-A support cardinalities give 4..5 points in each cell, so
`b_c=|L_2c|` is again a permutation of `(4,5,5)`. Alternatively, fixing the
centre-2 selector `(k,pi)` and host-0 position `r` determines these margins
directly from `PERMS[pi][T15[k][r][j]]`.

The other five witnesses at centres 3..7 in a six-witness parent are untouched.

## 2. Only three overlap coordinates are needed

Write

```
q_c = |L_1c intersect L_2c|,       c=1,2,3.
```

There is no free 3-by-3 intersection matrix: the physical root cells are
pairwise disjoint, so every off-diagonal intersection is empty. Immediately,

```
0 <= q_c <= min(a_c,b_c),       sum(q_1,q_2,q_3) <= 14.       (A)
```

Cell capacity imposes no further bound: `a_c+b_c-q_c <= 5+5 <= 10 < 14`.
The routine `synthetic_supports` also constructs abstract supports realizing
every arithmetic triple in (A); it is a non-vacuity check of the finite
arithmetic bank, not a K58 colouring.

The total red codegree of centres 1 and 2 counts exactly host 0 plus these
outer intersections:

```
codeg_red(1,2) = 1 + q_1 + q_2 + q_3.                           (B)
```

Indeed, neither centre is a common red neighbour of itself and the other
because their connecting edge is non-red; all other root-arm edges are non-red;
and all outer common neighbours lie in exactly one cell.

The centre-1/centre-2 root-template edge is one of colours 1,2,3. In particular
it is non-red. `PairOverlap.lean` proves, directly from the attached caps, that
its red codegree is at most 12:

```
nonred_edge_red_codegree_le_twelve_attached
```

The proof first derives `d_red=15` and the other three degrees 14 from the
57-edge degree sum and upper caps (`attached_exact_degrees`). It then instantiates
`degree_add_overlap_add_residual_le` from the repository's
`K58.LemmaDSingleSender`:

```
codeg_red(u,v) + d(u,col(u,v)) <= 11 + d_red(v).
```

In this profile `codeg_red(u,v)+14 <= 26`, hence the stated bound. Combining
(B) with this theorem yields the sound filter

```
q_1 + q_2 + q_3 <= 11.                                          (C)
```

The same Lean file also contains the earlier exactly-codegree-14 exclusion
via explicit colour transport of `PBRoot`; that result is now strictly
subsumed and is not used for the live counts. All final declarations print only
`[propext, Classical.choice, Quot.sound]` when compiled. No `sorry` or
`native_decide` is used.

**Delimitation.** Outer total 12, 13, or 14 is impossible, not merely a branch
one should expect to be hard. These high-total artifacts may only be used as
negative controls. The retained total 11 is an arithmetic case, not a claimed
colouring or SAT witness.

## 3. Exact finite arithmetic bank

For a fixed pair of margin shapes, `overlap_vectors` enumerates the cartesian
product of bounds (A) and retains (C). It uses no attached overlap conclusion.
There are only two equality patterns:

| parent/child 4-cell | raw triples | after red-codegree bound | after exactly-14-only exclusion (historical) |
| --- | ---: | ---: | ---: |
| same | `5*6*6=180` | **170** | 177 |
| different | `5*5*6=150` | **146** | 149 |

For equal margins the removed high totals are 6 triples of total 12, 3 of
total 13, and 1 of total 14. For different margins they are 3 of total 12 and
1 of total 13. These subtractions independently matched m4's receipt and m5's
separate control implementation.

Every actual support pair has a unique `(b,q)` key. Conversely, every declared
arithmetic key is in the generated bank. Thus no support is silently dropped,
and no support is put in two branches of the same partition.

## 4a. Disjoint split of the original attached assignments

First split centre 2 by its kind, palette and host-0 position. The attached
selector clauses make exactly one selector `(k,pi)` true. The attached
candidate-at-most-one-position clauses make exactly one `y[0,r]` true since
host 0 is red. Hence there are exactly

```
2 kinds * 6 palettes * 15 positions = 180
```

disjoint auxiliary branches. In each, split further by the unique actual
`q=(q1,q2,q3)` satisfying (A),(C). There are 60 child parameter keys of each
4-cell margin shape. Therefore the flattened count per parent is

```
2 * (170 + 2*146) * 60 = 27,720.
```

Over all 144 supplied parent cases this is 3,991,680. This is a count of the
construction, **not** a recommendation to run that sweep.

The exact added pins are:

1. the one-literal selector unit `sel[k,pi]`;
2. the one-literal root-position unit `y[0,r]`;
3. for each cell, both lower and upper cardinality `q_c` on the 4/5 literals
   `E(2,w,red)` for `w in L_1c`.

`pair_split.py` exposes the existing selector/y allocation by recording the
real `F.witness` calls; its offset assertions also check the 12 selector, 315
template-colour and `43*15` y allocation segments. Cardinalities call the same
PySAT sequential-counter API as the attachment, in both directions. No physical
edge or red-link semantic is renamed or weakened.

**Coverage.** Choose an old satisfying assignment. Its unique selector and
position choose a unique child key. Its measured support margins and overlaps
satisfy (A) and, by the Lean theorem, (C), so exactly one child remains.

**Disjointness.** Two different selector keys conflict with selector
exactly-one; two different root positions conflict with host 0's y-at-most-one;
two different q vectors differ in an exact cardinality. Even before applying
the semantic theorem, no satisfying assignment lies in two children.

Removing the selector/position/cardinality pins recovers the original attached
constraint. Conversely, an old assignment satisfying a named child extends to
the new counter auxiliaries by the defining property of the exact at-least and
at-most encodings. This is a bounded equivalent refinement, not a merely
sufficient UNSAT gadget.

## 4b. Normalized 12-template satisfiability cover

For an optional smaller cover, `normalize_local` independently enumerates all
12 palette realizers. For fixed `(k,pi)` it finds a vertex bijection `Q` with

```
T_k[Q_i,Q_j] = PERMS[pi][T_k[i,j]],       i != j.
```

There are 10 for each U palette and 2 for each T palette. It then composes `Q`
with a colour-preserving automorphism `g` sending `Q_r` to its root-orbit
representative. Set `h_i=g[Q_i]`, and relabel any old placement `P` by

```
P'[h_i] = P_i.
```

The physical host set and every physical edge colour are unchanged. The new
placement is described by identity palette, and host 0 is at one of the 12
positions U `[0,1,2]`, T `[0,1,2,4,5,6,7,9,12]`. Other witnesses and the parent
pins are not touched. `normalization_receipt.json` contains the explicit map
for all 180 old parameter keys. m5 and m6 separately checked the same transfer
with explicit placements and valuations.

Among these 12 target banks, four have each margin shape. Thus the overlap
cover has exactly

```
4*170 + 8*146 = 1,848
```

branches per parent (266,112 over the original 144). This is **not** a disjoint
partition of old attached auxiliary assignments: old placements are relabelled,
and physical models can have multiple representations. It is an exact
satisfiability cover with forward auxiliary re-extension and immediate reverse
projection (a normalized placement is itself an original identity-palette
placement). The overlap q pins are invariant because the physical support is
unchanged.

The accepted m3 24-parent physical quotient can optionally replace the original
144 parent identities here; that is a separate model-transfer result. This file
does not use it to pretend a timing speedup.

## 4c. Physical support-only partition

Template labels can instead be omitted. Branch on the actual child margin
shape `b` (three choices) and q. For each branch add exact cardinalities
`b_c` on all 14 red literals from centre 2 into cell `X_c`, and exact
cardinalities `q_c` into the fixed `L_1c`. Count:

```
170 + 2*146 = 462
```

branches per parent (66,528 over 144). This partition is disjoint already on
the physical colouring because the three actual cell margins sum to 14 and
hence identify a unique 4-cell; q is likewise unique. It uses no selector or y
variables. Its per-branch counters are larger than in the fixed-template form,
so branch-count reduction must not be reported as a CNF-size reduction.

## 5. Rebuilt exact artifacts, not solver evidence

All CNFs below use canonical DIMACS serialization in the original clause order,
with new pins/counters appended. Prefix hashing includes the original header,
not just the clause list.

The six-witness base for old parent `U / centre U,palette0,root0` independently
reproduced the supplied production count and m1's exact hash:

```
164277 variables; 3,981,416 clauses
base SHA256 0981092e7cc9cd7204b5ac437138b6b247ce326ce7a51070dc80520683812a96
```

The selected **fresh-parent** second-level candidate is:

```
root kind U; parent centre (U,palette0,root1); nwit=6;
centre 2 (U,palette0,root1); q=(4,4,3), sum=11.
```

`fresh_branch.json` records:

```
base:    164277 vars, 3,981,416 clauses
base SHA 351688a01783eb698db25597f5220e344a684f995f3cf977fb28657408822229
added:   11 vars, 35 clauses
final:   164288 vars, 3,981,451 clauses
final SHA 3b3cb19af76a42a3cb608a43f5d5f352dfe797fea71486fe43259a4fb1ea93a1
selector unit literal:        158446
host-0-position unit literal: 158774

The variable counts above are those in the saved `fresh_branch.json` and in a
fresh repeat build. An earlier draft of this document mistakenly said 16 added
variables and 164293 final variables; that was a prose-only arithmetic error.
The formula, clause count, unit IDs and hashes were not changed to match it.
`validate_fresh.py` subsequently rebuilt and read the actual 116,110,118-byte
DIMACS file: its header was exactly `p cnf 164288 3981451`, every clause parsed,
the first two added lines were the two units above, and its whole-file SHA was
the final hash above. Both saved and rebuilt receipts also agreed. See
`final_validation.log`.
```

The base-prefix hash check passed exactly. This parent is not one of the eight
attached samples. The status is `BUILT_NOT_SOLVED`; this is neither a pilot nor
a SAT/UNSAT claim. No CNF file needs to be trusted from the report: the build
command below regenerates it and its hash.

`physical_live.json` gives a two-witness support-only identity check on the
same parent; it is only a weaker calibration object, not the six-witness
production target.

The earlier q sum-12 artifacts are renamed `negative_control_*q12.json` and
marked impossible. They are deliberately not candidates. Earlier
`production_branch.json` and `one_branch.json` now use q sum 11, but the fresh
`fresh_branch.json` is the handoff target.

## 6. Reproduction

From this directory:

```sh
export LEAN_PATH="../../../lean:$LEAN_PATH"
lean PairOverlap.lean

python3 pair_split.py --out split_stats.json
python3 pair_split.py --max-outer 14 --out split_stats_arithmetic.json

python3 pair_split.py --build --nwit 6 \
  --parent U,0,1 --child U,0,1 --overlap 4,4,3 \
  --out fresh_branch.rebuilt.json
# Add --cnf candidate.cnf to write the exact intended DIMACS bytes.

python3 - <<'PY'
import pair_split as p, json
assert p.overlap_vectors((4,5,5),(4,5,5)).__len__() == 170
assert (4,4,4) not in p.overlap_vectors((5,5,4),(5,5,4))
assert (4,4,4) in p.overlap_vectors((5,5,4),(5,5,4),False,14)
open('normalization_receipt.json','w').write(
    json.dumps(p.normalization_receipt(),indent=2,sort_keys=True)+'\n')
PY
```

Final generation checks were short semantic jobs: six-witness
generation/hashing took 6.83 s user + 0.20 s system, 7.04 s wall, 914,628 KiB
maximum RSS; statistics took 1.89 s user + 0.08 s system, 1.99 s wall. The Lean
check took 2.14 s user + 1.14 s system, 3.01 s wall (its full Mathlib import
closure had high transient RSS). Earlier two-witness generation took about
2.8 s wall and 0.37 GB. These are generation/calibration times, not solver
speedups. `final_validation.log` records the repeat runs and passing identity,
negative-control, normalization and branch-total assertions. No bounded SAT run,
proof trace, all-144 sweep, or production closure was performed.

## 7. Precise delimiting result

The construction improves the next-level options in three distinct, verified
ways: a disjoint 27,720-leaf refinement of the original attached assignments;
a 1,848-leaf normalized satisfiability cover; and a 462-leaf physical-only
partition. The nonred-edge red-codegree theorem cheaply eliminates every
outer-overlap total above 11 and, in unbranched form, can be encoded directly
as an at-most-11 counter on the 14 fixed centre-1 support literals (m4's
implementation).

What this does **not** establish: that any retained leaf is easy, that a smaller
branch count lowers CDCL time, that an UNSAT of one leaf transfers to its
parent, or that the perfectly balanced wall is closed. A fresh representative
proof-producing pilot and complete DRAT replay would still be required for any
production UNSAT/speed claim. m7's other unbranched encoding candidate is a
separate route and was not benchmarked here.
