# Mixed U15/T15 anchors: exact local limits, not a global closure

## Scope

A pair of vertices with red codegree `q(u,v)=7` is nonred: a red pair would
otherwise make a red triangle with one of its seven common neighbours. So
`u` is absent from `R(v)` and vice versa. The two links intersect exactly in
`H=R(u)∩R(v)` (seven vertices); `A=R(u)\H` and `B=R(v)\H` each have eight
vertices, and the exterior has 33 vertices.

This package establishes only what can be proved at link level and at the
25-vertex collar `(u,v,H,A,B)`. It does **not** exhibit a full K58 colouring,
close cap-7, or show that a mixed U+T anchor is globally possible. The latest
reported `435,478 / 980,100` exclusions and `420 / 990` closed anchor pairs are
not recomputed here, and no fraction of them is inferred from the local data.

## Result 1: a single exceptional 12-overlap

A *trade* is a 4-set containing a monochromatic 4-cycle whose two
complementary diagonal edges have different colours. The literal
complement-of-cycle enumeration gives 0 trade 4-sets and 0 cycle occurrences
in U15, and 36 in T15 under either counting. All 455 twelve-subsets of T15
contain a trade except one:

    ST = (0,1,2,3,4,7,8,9,10,11,13,14).

No 13-subset of T15 is trade-free. Since U15 has no trade, this gives an
immediate proof that a common induced coloured subgraph of U15 and T15 has at
most 12 vertices. That bound is attained. With

    SU = (0,1,2,3,4,5,6,7,10,11,12,13),

the following colour-preserving vertex map works:

    0→0, 1→10, 2→7, 3→13, 4→14, 5→4,
    6→9, 7→3, 10→8, 11→2, 12→1, 13→11.

All 66 off-diagonal colour entries are checked, and the shared type has 22
edges of each colour. This is the single exception to the handoff's local L2
argument: T15 *can* agree with U15 on 12 vertices. The local L2 statement and
its proof must not be used as though that exception were ruled out by the 36/0
trade count. A cap-7 pair never has overlap 12, and already replayed cap-7
closures are not thereby reopened. Any use of L2 in another codegree regime
needs its own gate audit.

`work/check_local12.py` and its output in `checks/local12.log` independently
regenerate the templates and check these statements with
complement-of-the-cycle diagonals. Earlier enumerators using one fixed pair of
diagonals for all three cyclic orders are not used.

### Independent fixed-palette overlap spectrum

`overlap_spectrum.py` uses a separate individualisation/refinement canonical
form. Its 500 random invariance/completeness checks passed, and at order 7
that canonical form reproduces the independently exhaustive 89/345/81
fixed-palette census. The fixed-palette table is:

| order $k$ | U classes | T classes | common classes |
|---:|---:|---:|---:|
| 14 | 3 | 9 | 0 |
| 13 | 7 | 21 | 0 |
| 12 | 22 | 78 | 1 |
| 11 | 39 | 147 | 3 |
| 10 | 71 | 291 | 15 |
| 9 | 89 | 375 | 35 |
| 8 | 108 | 450 | 75 |
| 7 | 89 | 345 | 81 |
| 6 | 71 | 229 | 71 |

The first table in Result 2 uses a different equivalence relation: **one
palette permutation on every vertex mapping**, not a fixed palette. Counts
from the two conventions are not interchangeable. `checks/overlap-spectrum.log`
is the replayed output, including the identity witness and trade-free subsets.

## Result 2: the exact seven-vertex class barrier

`canon_lib.py` searches all 5,040 vertex permutations and all six palette
permutations. `code/iso_classes.py` obtains

    U classes: 17; T classes: 61; shared: 15; U-only: 2; T-only: 46.

My independently written numpy implementation enumerates the same literal
permutations with a collision-free two-bit-per-edge encoding. It reproduces
17, 61 and 15 in approximately 21 seconds here; see `canonical_census.py` and
`checks/canonical-census.log`.

Of the 6,435 U15 seven-subsets, 630 (540 in one class and 90 in another) belong
to the two U-only classes and cannot be the shared H of a mixed pair. The other
15 shared classes remain possible at link level. Every one of the 15 shared
classes has a trade-free T representative. The trade condition is therefore
necessary on H but adds no further restriction once all shared colour-isomorphism
classes are known.

The 9.79% ratio 630/6435 is **only** a ratio among labelled U15 seven-subsets.
It is not a fraction of the campaign's weighted assignments or of the 224
mixed anchor pairs.

## Result 3: a one-way cross-compatibility constraint

For a mixed pair, let $H$ be the seven shared marks, $A$ and $B$ the two
8-element arms, and for $a\in A$, $b\in B$ define
$$\Lambda(a,b)=\{c\in\{0,1,2\}:\exists h\in H,\;\operatorname{col}(a,h)=\operatorname{col}(b,h)=c\}.$$
If $\Lambda(a,b)=\{0,1,2\}$, the edge $ab$ must be red, or else one of the
shared marks gives a monochromatic triangle. Such **full** pairs are
therefore mandatory red edges. This is one-way only: a non-full pair may
also be red. If it is nonred, its colour must avoid $\Lambda(a,b)$.

The exhaustive fixed-palette enumeration in `work/code/cross_counts.py`
reproduces all $137{,}295$ matching subset pairs and all $157{,}950$ labelled
seeds. It verifies 5–16 full pairs per seed and at most 3 full partners at a
vertex. These are exact finite-template counts, not estimates. Only the full
pairs are forced red: their count is a lower bound on the total number of
red $A\!-\!B$ edges, and no exact cross-edge count is inferred. The second
independent hull has 5 mandatory full pairs and 19 actual red cross edges.

Do **not** encode `AB red $\iff$ full`. That would over-constrain the
exterior extension and invalidate any later UNSAT transfer. Under cap-7,
each vertex has at most 7 red cross-partners, hence at most 56 red cross
edges altogether; the computed full-pair statistics give no contradiction.
The full output is in `checks/cross-counts.log`. The replay writes only a
summary unless a destination is explicitly supplied with `WRITE_SEEDS`.

## Result 4: every one of the remaining 15 classes has a mixed collar

`code/final.py` constructs a mixed collar for every one of those 15 shared
classes. Each collar has:

* 25 vertices and a complete 4-edge-colouring (0,1,2 and red `r`);
* zero monochromatic triangles;
* `R(u)=H∪A`, `R(v)=H∪B`, exact intersection H and `uv` nonred;
* a U15 link at `u` and a T15 link at `v`, matched by an explicit
  colour-isomorphism on H.

The construction and checks for all 15 collars succeeded. One complete
certificate is retained in `work/results/collar_example.json`; the remaining
ones are regenerated deterministically from `collars_seed=7` by `final.py`.
`code/verify_collar.py` independently rechecks the retained certificate and
the actual class of each link using the exhaustive canonical form. No SAT proof
is needed for these positive examples.

There is no general claim that cap-7, full degree regularity, or the missing
33-vertex exterior can simultaneously be completed. Nonnegative degree
budgets and local triangle-freeness are necessary local conditions, not a full
K58 completion. The new finite question is therefore the global extension of
any such collar, not a local U/T obstruction.

A separate complete 25-vertex hull is retained in `work/hull_witness.txt` and
checked by `check_hull.py`: zero monochromatic triangles, exact
$q(u,v)=7$, hull codegrees at most 7, exactly 25 red $A\!-\!B$ cross edges,
and complementary-diagonal link trade counts 0 and 36. Red $A\!-\!B$ edges
are free cross data, not forbidden by the two links.

**Generic chart-intersection warning.** If $S_h=R(h)\setminus\{u,v\}$, then
$|S_h\cap S_{h'}|=q(h,h')-2\le5$ under cap-7. It equals 5 only when
$q(h,h')=7$. It is an over-constraint to force every pair to intersection
five, except for the specifically prescribed mutually-seven pairs. A triple
of marks has at most two common exterior sites by the cap-7 triple bound.

## Reproduce

```sh
cd results/k58-mixed-anchor-local-2026-12-05/work
PYTHONDONTWRITEBYTECODE=1 python3 ../check_local12.py
PYTHONDONTWRITEBYTECODE=1 python3 ../overlap_spectrum.py
PYTHONDONTWRITEBYTECODE=1 python3 ../check_hull.py
PYTHONDONTWRITEBYTECODE=1 python3 ../canonical_census.py
PYTHONDONTWRITEBYTECODE=1 python3 code/iso_classes.py
PYTHONDONTWRITEBYTECODE=1 python3 code/final.py
PYTHONDONTWRITEBYTECODE=1 python3 code/verify_collar.py
PYTHONDONTWRITEBYTECODE=1 python3 code/cross_counts.py
```

Python's standard library suffices except for `canonical_census.py`, which
uses numpy. `code/final.py` reproduces the full list of collars from scratch;
it uses randomised colouring only to find examples, and `mono_triangles`
requires exact verification of every triangle in each final collar. The
canonical class enumeration takes seconds; the mixed-collar completion took
about 9 seconds here. No trailing status line or solver exit code substitutes
for the explicit matrix checks.

## Historical/verification notes

This run superseded several invalid or over-broad drafts. The suggested common
counts 132/144/etc from a canonical form that changed under relabelling are not
retained. The 14-trade count from the wrong diagonal convention is replaced by
36. A claimed full mixed-anchor refutation or a proof of equal signatures is
not retained. The pointwise identity `60+a_c(y)=70` and the separate union-28
exclusion are withdrawn elsewhere in the repository and play no role here.
