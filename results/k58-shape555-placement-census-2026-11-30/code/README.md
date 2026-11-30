# m4 — exact placement census of the shape-555 hard block (direction d9)

**Read [results.md](results.md) first.** Short version:

* Every one of the 1,024 shape-555 hard cases (`A17 = {1,3,6,7,12}`, cases 1024..2047) has
  `|N1(17)| = 16`, so its placements are good 3-colourings of K16 in the colours {0,2,3} and need
  **only** the certified K16 catalogue — no K14, no K15, no `canonical=True` pruning, no degree
  profile prefilter.
* Exact count for every case (count555.jsonl): 251,444 placements, exactly **1,120 twin-orbits**,
  histogram `{1:960, 2:41, 3:16, 4:6, 6:1}`. This reproduces the census's shape-555 figure and its
  histogram exactly, and now *proves* them (the twin group acts freely — Lemma B in results.md).
* No case has zero placements; exactly **36** cases have a literally unique placement
  (1882-1887, 1914-1919, 1946-1951, 1978-1983, 2010-2015, 2042-2047).
* 960 cases have every placement isomorphic to `N1(16)`'s inside colouring (the copy class), and
  those are exactly the 1-orbit cases; the 64 multi-orbit cases contain both K16 classes
  (copy_split.jsonl).
* The "agreement/copy" lemma is exactly unit propagation on the triangle clauses and forces at most
  7 extra edge colours, so it gives a solver nothing (a no-go for UPDATE_3 5.1's forcing route).
* Methods, validations (132 catalogue-free cross-checks, 0 mismatches), limitations and the
  consequences for priorities D/E/G are in results.md.  Rebuild: ./reproduce.sh

| file | role |
|---|---|
| `lib.py` | edge indexing, `capped.cnf` units, the UPDATE_3 case enumeration, nauty `.mc` decoder |
| `k16.py` | catalogue-free exhaustive enumerator of pinned good K16 colourings |
| `placements.py` | pin extraction + raw placement enumeration for a case |
| `count.py` | the exact counting identity against the certified K16 classes |
| `count_run.py` | exact census of the block |
| `copy_split.py` | copy-class decomposition |
| `crosscheck.py` | counting identity vs catalogue-free DFS |
| `up.py` | agreement-lemma / unit-propagation measurement |
| `enumset.py` | complete placement list for one case |
