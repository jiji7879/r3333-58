# Exact colour-degree census of the 261 supplied K50 colourings

## Scope and conventions

The only structural inputs are the 261 files in
`repo/.scratch/k50-new/colorings/`. Filenames are used only to label rows and
to group the advertised families, never as mathematical evidence. Vertices are
`0,...,49`; digit `k` colours the `k`-th edge in lexicographic order
`(0,1),(0,2),...,(0,49),(1,2),...,(48,49)`. A vertex is **high15** if some
colour degree is at least 15 and **low15** if all four colour degrees are at
most 14. Write `h(C)` for the number of high15 vertices in colouring `C`.

All computations below are exact integer computations. No timeout, SAT call,
sampling, or named index is used.

## 1. Complete finite census

**Theorem (checked finite statement).** Each of the 261 inputs is one nonempty
1225-digit string over `{0,1,2,3}`; the strings are pairwise distinct and none
has a monochromatic triangle. Their high15 counts are exactly:

| high15 count `h` | 42 | 47 | 48 | 49 | 50 | total files |
|---|---:|---:|---:|---:|---:|---:|
| number of colourings | 1 | 1 | 82 | 131 | 46 | 261 |

The unique colouring with `h=42` is `261_lowbig42.txt`. There are 12,744 high15
vertices among the 13,050 file-vertex rows, hence exactly 306 low15 vertices;
the archive mean of `h` is `12744/261 = 1416/29`.

The family breakdown (a partition by filename only) is:

| family | files | exact `h` distribution |
|---|---:|---|
| `seed_chung_xor` | 1 | `50:1` |
| `twisted_seed` | 1 | `50:1` |
| `walk_K4` | 100 | `48:40, 49:42, 50:18` |
| `walk_K8` | 8 | `47:1, 48:5, 49:2` |
| `twisted_walk` | 150 | `48:37, 49:87, 50:26` |
| `lowbig42` | 1 | `42:1` |

`vertex_degrees.csv` contains all 13,050 ordered degree vectors, not merely the
counts. `colouring_summary.csv` contains all 261 per-file rows and explicit
high/low vertex lists. `analysis.json` additionally contains the complete
census of all 36 sorted degree profiles and all 10 profiles occurring at low15
vertices. The latter, aggregated over all 306 low15 vertices, is:

| sorted degree profile | multiplicity |
|---|---:|
| `(7,14,14,14)` | 28 |
| `(8,13,14,14)` | 42 |
| `(9,12,14,14)` | 20 |
| `(9,13,13,14)` | 53 |
| `(10,12,13,14)` | 50 |
| `(10,13,13,13)` | 6 |
| `(11,11,13,14)` | 16 |
| `(11,12,12,14)` | 31 |
| `(11,12,13,13)` | 49 |
| `(12,12,12,13)` | 11 |

### Logical consequences and non-consequences

* Because `261_lowbig42.txt` is independently verified to be a good K50
  4-colouring and has exactly 42 high15 vertices, it **refutes every universal
  assertion** that all such colourings have at least 43 high15 vertices.
* Every supplied colouring has `h >= 42`, and therefore `h >= 36`, with minimum
  observed slack 6 above the latter threshold. This is a complete statement
  about this archive, **not a proof** of a universal 36- or 42-vertex theorem.
* In particular, this sample does not sharpen a universal lower bound 36 to 42.
  Conversely, the archive supplies no counterexample to the assertion `h>=36`.
* These are K50 degree observations only. They provide no K51 colouring and no
  change to `51 <= R_4(3) <= 62`.

## 2. Exact lowbig42 certificate

The SHA-256 of `261_lowbig42.txt` is
`eebdbb139dedff5db0b71af1560bb521bbff1a3e29f06686ed1bd30a9282db37`.
Its colour edge counts are `(284,284,284,373)`. Its low15 vertex set is exactly

```
L = {6, 12, 19, 27, 38, 39, 43, 49}       (zero-based).
```

The ordered degree vectors `(d0,d1,d2,d3)` at these vertices are:

| vertex 0-based | vertex 1-based | `(d0,d1,d2,d3)` |
|---:|---:|---|
| 6 | 7 | `(11,11,14,13)` |
| 12 | 13 | `(14,11,11,13)` |
| 19 | 20 | `(12,12,12,13)` |
| 27 | 28 | `(11,11,14,13)` |
| 38 | 39 | `(12,11,12,14)` |
| 39 | 40 | `(11,14,11,13)` |
| 43 | 44 | `(11,14,11,13)` |
| 49 | 50 | `(14,11,11,13)` |

Every other vertex is high15 **only in colour 3**. Thus the five sorted degree
profile classes in this colouring are exactly:

| sorted profile | number of vertices | status |
|---|---:|---|
| `(11,11,11,16)` | 11 | high15 |
| `(11,11,12,15)` | 31 | high15 |
| `(11,11,13,14)` | 6 | low15 |
| `(11,12,12,14)` | 1 | low15 |
| `(12,12,12,13)` | 1 | low15 |

Equivalently, each of colours 0,1,2 has degree distribution
`11^36, 12^12, 14^2` (exponents denote multiplicities), while colour 3 has
`13^7, 14^1, 15^31, 16^11`. These agree with the edge counts because

```
36*11 + 12*12 + 2*14 = 568 = 2*284,
7*13 + 14 + 31*15 + 11*16 = 746 = 2*373.
```

As an additional decoded structural fact, the 28 edges induced by `L` have
colour multiplicities `(6,5,6,11)`. In particular, `L` is not independent in
colour 3. Every individual internal edge and every low vertex's internal versus
cross-degree vector are recorded in `analysis.json` and
`lowbig42_low_vertices.csv`.

## 3. What bare degree averaging proves here

The following elementary lemma separates arithmetic from the stronger
finite observations above.

**Lemma.** Let `G` be a graph on 50 vertices with maximum degree at most 16,
`m` edges, and `h` vertices of degree at least 15. Then

```
2m <= 16h + 14(50-h) = 700 + 2h,
h >= max(0, ceil((2m-700)/2)) = max(0, m-350).
```

**Proof.** Bound the degrees of the `h` high-degree vertices by 16 and all
other degrees by 14, then sum. The last equality uses integrality of `m` and
`h`. This argument uses no colouring hypothesis beyond the stated degree cap.

For colour 3 of lowbig42, `m=373`, so this gives only `h>=23`, although the
exact value is 42. Hence graph structure supplies the 19-vertex excess over
that bare degree-sum bound; the edge total alone does not explain it.

Across the entire archive, the largest single-colour edge count is 383, in
`193_twisted_walk.txt`. Consequently the strongest bound obtainable by applying
the lemma to any one colour of any supplied colouring is 33. Reaching 36 by
this particular inequality would require at least 386 edges, which occurs in
no colour of any supplied file. This rules out **this bare one-colour
degree-sum route** as a justification of 36; it does not reject a different
averaging argument carrying additional structural hypotheses.

## 4. Input-linked receipts and reproduction

`census.py` decodes the strings, hashes every raw file, verifies distinctness
and every vertex degree sum, explicitly scans every triple, and writes the
complete CSV/JSON census. `replay.py` is independent code: it derives a closed
formula for the edge index, builds colour-neighbour bitsets, compares all
13,050 degree vectors with the CSV, and tests each edge for a common
same-colour neighbour. It performed 319,725 such edge tests and found zero
monochromatic triangles. `analyze.py` checks all arithmetic quoted above.

Receipts:

* SHA-256 of the canonical parsed input stream (filename colon string newline,
  sorted by filename):
  `d185893ca6a5563d72e81137229eaffdbf3456d7dd8c80f5cd42f96cd8ec07d7`.
* SHA-256 of `input_manifest.json`:
  `13782a2c5f2cfc1b06d64fbcb11225eaf6050c46a752ef8cb599c83f2dfa11c5`.
* `replay_receipts.json`: 261 files, 261 distinct strings, 13,050 matched degree
  vectors, 319,725 decoded edges/tests, zero triangles, and all manifest hashes
  matched.
* `artifact_sha256.txt`: hashes of scripts and generated data artifacts.

From `.ultramath/smx5hyy5d/m2/`, reproduce everything with:

```bash
python3 census.py ../../../.scratch/k50-new/colorings --out .
python3 analyze.py
python3 replay.py ../../../.scratch/k50-new/colorings .
sha256sum -c artifact_sha256.txt
```

No independence-number, isomorphism, extension, SAT/UNSAT, or Ramsey-bound
claim is made in this direction.
