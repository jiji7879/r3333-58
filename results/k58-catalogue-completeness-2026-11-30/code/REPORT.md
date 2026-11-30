# Direction C: independent second method for K14 / K15 / K16 completeness

Member m3, swarm `smx2ohdb1`. All artifacts are in this directory. Nothing here
imports another member's code: the enumerator, the coloured-graph isomorphism
test, the `.mc` decoder, the case split and the placement search are written from
the problem description.

## Result

The three catalogue orders are now independently proved complete by a graph
route, with every candidate graph processed (no truncation, no budget cap):

| n | candidate colour-0 graphs | colourings found | classes under $S_n\times S_3$ | `r333_n.mc` entries | verdict |
|---|---|---|---|---|---|
| 14 | 12,346,891 | 1,562 | **115** | 115 | complete, exact match |
| 15 | 1,021,416 | 72 | **2** | 2 | complete, exact match |
| 16 | 388 | 72 | **2** | 2 | complete, exact match (reproduces the known K16 theorem) |

In each case the enumerated class set and the catalogue class set are equal: no
catalogue entry is missed and no enumerated class is outside the catalogue, and
the catalogue entries are pairwise non-isomorphic. The comparisons covered every match;
the durable audit stores all 119 explicit vertex and colour maps as `../catalogue-witnesses.json`,
verified on all $\binom{n}{2}$ edges.

Consequences for the row work:

* `r333_14.mc` (115 entries) and `r333_15.mc` (2 entries) may now be used as
  complete catalogues. The retraction of the earlier K14/K15 claims is confirmed
  as the right call, and the completeness that the placement census could not
  establish is now established here.
* Nothing in this report changes any UNSAT claim, any closure count, or any
  row/profile/cover statement. No new case is closed.

## Why this is a completeness proof

A *good* 3-colouring of $K_n$ partitions its pairs into three triangle-free
classes.

1. **Degree restriction.** If a vertex had six neighbours in one colour, those
   six vertices are 2-coloured with two colours and contain a monochromatic
   triangle ($R(3,3)=6$). So every vertex has colour-$c$ degree $\le 5$ for each
   $c$, and the three degrees sum to $n-1$. Hence every colour degree is
   $\ge n-1-10$: $\ge 3$ for $n=14$, $\ge 4$ for $n=15$, $=5$ for $n=16$. This
   is a consequence of the Ramsey bound, not a profile assumption; it is used
   only to bound the *generation* of candidates, never to reject a colouring
   inside the search.
2. **Candidate generation.** `nauty-geng -t -d3 -D5 14` (resp. `-d4 -D5 15`,
   `-d5 -D5 16`) lists every triangle-free graph of that order whose degrees obey
   those bounds, up to isomorphism. geng's triangle-free enumeration was checked
   against published counts at exactly the orders used: $n=13$ gives
   20,797,002 and $n=14$ gives 467,871,369, both equal to OEIS A006785
   (<https://oeis.org/A006785/b006785.txt>). The $n=16$ output reproduces the
   census's `g16.g6` byte for byte (sha256 `21cb5c29…`), 388 graphs.
   All 12,346,891 + 1,021,416 + 388 listed graphs were then re-parsed and checked
   independently (`src/check_bounds.c`): zero triangle violations, zero degree
   violations, observed degree ranges exactly [3,5], [4,5] and [5,5].
3. **Coverage.** Every good 3-colouring has some colour class among those
   candidates (all three of its classes satisfy the bounds), so its colour-0
   class is isomorphic to a listed graph $G$, and the colouring is then an image
   of a colouring of the complement $H=\overline{G}$ found by step 4.
4. **Complete split search.** `src/threecolour.c` assigns a colour in $\{1,2\}$ to
   every edge of $H$, backtracking over vertices in a greedy max-closure order,
   requiring (i) no monochromatic triangle and (ii) every colour degree
   $\in[\max(0,n-11),5]$. The search is untruncated and has no heuristic
   rejection: a branch is cut only when a constraint is already violated or when
   the remaining edges cannot reach a vertex's degree lower bound. Every leaf is
   re-verified independently inside the program (all triangles, all degrees).
5. **Quotient.** `lib/cgraph.py` decides $S_n\times S_3$ equivalence by a complete
   isomorphism search (joint partition refinement plus individualisation, no
   cut-off); the invariant `key` only buckets and never decides equality.

The 12.3M-graph figure is the only part that depends on an external enumerator
(nauty). Everything downstream is checked twice: the split search against
cadical on a hand-written CNF, and the class count against the catalogue.

## Independent second engine for the split search

`tests/sat_splits.py` encodes a split directly as CNF (one variable per
complement edge; two clauses per triangle of $H$; cardinality clauses "at most 5"
and "at least $n-11$" written out as all 6- and $(k-\text{need}+1)$-subset
clauses) and enumerates *all* models with cadical plus blocking clauses.

`tests/run_sat_crosscheck.py` compares that complete model set with the C
enumerator's output:

* $n=16$, the colour-0 class of the K16 catalogue entry: 72 models by cadical,
  72 by the C search, 72 by the census — three engines, one number;
* $n=14$: all **66** candidate graphs that admit any colouring (all **1,562**
  colourings) agree exactly, and 8 random candidates with no colouring agree on
  "none"; 0 mismatches, 0 skipped (the model limit was never hit);
* $n=15$: the one graph with colourings (72) and 5 random zero graphs agree.

## Regression checks required by the direction

* **case 64985.** With my own case enumerator (validated below) and my own
  placement search: `N1(17)` has 15 vertices, 50 of its pairs are pinned by
  `capped.cnf`, and the raw placement count — all catalogue templates $\times$ all
  six palettes, no symmetry reduction, no profile prefilter — is **12**, all 12
  valid good 3-colourings, arising from 144 bijection maps. The twin group on
  this case has order 12 and the 12 placements form exactly **one** twin orbit,
  which is what an orbit-canonical reduction returns: `1`. The raw count is 12;
  any statement that uses the reduced number as a raw count is wrong.
* **Valid K14 entry-23 map.** Deleting vertex 1 of `r333_15.mc` entry 0 and
  applying the supplied vertex map and colour map $(0\to1,1\to2,2\to0)$ agrees
  with `r333_14.mc` entry 23 on all **91** edges, and my independent isomorphism
  test finds the same map. `work/k14_k15_consistency.json`.
* **All 30 K15 deletions.** Every one of the $2\times15$ one-vertex deletions of
  the K15 catalogue is a good 3-colouring of $K_{14}$ (each colour degree drops by
  at most one) and each is isomorphic to a K14 catalogue entry — targets 22, 23
  and 39 only — with the witness map edge-verified in each case.
* **Independent case enumerator.** My re-implementation of the second-sender case
  split produces exactly **125,248** cases with shapes 11,264 / 92,160 / 10,912 /
  10,912, and `capped.cnf` plus case 1100's 47 unit clauses hashes to
  `e421d684963a180c39ee4751c0fc3b635d4f77925b5114119ba361610a8878f8`, the
  certified parent hash in the case-1100 audit. So the case order, variable
  numbering, pin reading and unit generation all agree with a published
  certificate.
* **Isomorphism machinery.** `tests/test_cgraph.py` compares `iso`, `classes` and
  the invariant against brute force over all $n!\times 6$ images for
  $n=5,6,7$: 90 random trials, 0 failures. `tests/test_pipeline.py` reproduces all
  119 catalogue entries from their own colour-0 classes through the whole
  pipeline.

## The `.mc` format

Established by testing both plausible bit orders on all 119 entries: two header
characters (`chr(63+n)`, `chr(63+3)`), then two bits per edge, three edges per
character, most significant pair first, edge order $(i,j)$ for $j=1..n-1$,
$i<j$, colour value = bits$-1$. With the other edge order all 119 entries
contain monochromatic triangles; with this one, none does.

## Files

| path | what |
|---|---|
| `src/threecolour.c` | the split enumerator (C, bitmask DFS) |
| `src/check_bounds.c` | re-parses every candidate and checks degrees/triangles |
| `lib/cgraph.py` | exact coloured-graph isomorphism, class quotient |
| `lib/mc.py` | `.mc` decode/encode |
| `lib/cases.py` | independent second-sender case split |
| `lib/placements.py` | placement enumeration and twin orbits |
| `scripts/enumerate_n.sh` | geng + enumerator for one shard |
| `scripts/catalogue_check.py` | end-to-end check for one order |
| `scripts/classify.py` | classify collected colourings and compare with a catalogue |
| `scripts/case64985.py` | case-64985 regression and case-1100 hash check |
| `scripts/k14_k15_consistency.py` | entry-23 witness, 30 deletions, non-isomorphism |
| `scripts/summary.py` | collect `work/summary.json` |
| `tests/test_cgraph.py` | brute-force validation of the isomorphism code |
| `tests/test_pipeline.py` | 119-entry round trip |
| `tests/sat_splits.py`, `tests/run_sat_crosscheck.py` | cadical cross-check |
| `reproduce.sh` | exact reproduction, stage by stage |
| `work/n14/result.json`, `work/n15/result.json`, `work/n16/result.json` | per-order verdicts |
| `work/sat_crosscheck.json`, `work/k14_k15_consistency.json`, `work/case64985.json` | machine-readable checks |
| `work/n14/geng_*.g6`, `work/n14/colourings_*.txt` | the 12,346,891 candidates and the 1,562 colourings |

## Exact commands

```sh
cd .ultramath/smx2ohdb1/m3
./reproduce.sh k16      # 388 -> 72 -> 2 classes, matches r333_16.mc
./reproduce.sh k15      # 1,021,416 -> 72 -> 2 classes, matches r333_15.mc
./reproduce.sh k14      # 12,346,891 -> 1,562 -> 115 classes, matches r333_14.mc
./reproduce.sh bounds   # every candidate graph re-checked for degrees/triangles
./reproduce.sh sat      # cadical agrees on every non-trivial split instance
./reproduce.sh case64985
./reproduce.sh consistency
./reproduce.sh tests
```

The four K14 shards take about 400 s of CPU in total (12.3M candidates at ~31 µs
each); under the shared load of eight swarm members on four cores the wall time is
several times longer.

## Hashes

```
src/threecolour.c      b7cb92cf9c223eabd22b2a0d2675927036038e4aca3d924af47704e10d3a9c16
src/threecolour        7d8e1e3b6e9d5905e5d5b4d8be1ed202416856090b814f5d617c2625eb1d7fd4
src/check_bounds.c    (see work/summary.json for the current hash)
lib/cgraph.py          f75d748ce4d4650e40b1d1e5f36184aaa5f34a01d3f8810c2f66ebe8d4c98585
lib/mc.py              e04da3ac3f3c982e125f479e4292bc03b9041856d6f84d8127803ec15ec927d3
lib/cases.py           ec117d30b49d48f8a2ca241f8b980bbbb25300db0d7389d57f5aff57e80db299
lib/placements.py      fcadc0f2e10f12a5fbe29b3b11fe04785171aac30533e93363de5a6969c15ba7
catalogue r333_14.mc   a382592c186494d50b402a276106eb19e7d2bee2701000ca7ac967f158e59f0c
catalogue r333_15.mc   61b13ee805f60ee76d235fd95b2f2226623d58a52b8ca707b78d4b7fefde56ce
catalogue r333_16.mc   ee0fdde251382ee572a929ad105d8f5aba25b3b76f7af069926c597a1377a548
```

## What is not claimed

* No UNSAT result, no case closure, no change to the 62,366 / 62,882 / 8,110
  counts. This work is catalogue completeness and verification only.
* No claim about raw placement counts in general: only case 64985 was computed
  here (12 raw placements, 1 twin orbit). The census's 1,120 / 11,440 records are
  still lower bounds on orbit counts; they are not addressed.
* Nothing here assumes or proves anything about the row beyond the degree
  consequence of $R(3,3)=6$.
