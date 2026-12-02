# Exact isomorphism and symmetry census of the 261 K50 colourings

## Result

For the supplied archive, write `A ~ B` when a permutation of the 50 vertices preserves all four **labelled** colours. Write `A ~_C B` when a vertex permutation and one global permutation in `S_4` are allowed simultaneously. The following are complete finite computations, not samples.

**Theorem.** Exactly **213 labelled isomorphism classes** occur. The class-size histogram is

| class size | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| number of classes | 174 | 31 | 7 | 1 |

The same 213 partitions and histogram hold modulo `~_C`: allowing all 24 global colour relabellings causes **no further merges**. Of the 261 distinct strings, 48 are non-representative members of nontrivial classes. Every such file has an explicit representative-to-member permutation in `results/summary.json`; every colour-unlabelled representative/member pair also has an explicit vertex permutation and colour permutation in `results-unlabelled/summary.json`.

The automorphism census is exact:

| input | labelled Aut order | Aut order allowing global colour permutations |
|---|---:|---:|
| `001_seed_chung_xor.txt` | 320 | 1920 |
| `110_twisted_seed.txt` | 64 | 384 |
| each of the other 259 files | 1 | 1 |

For each seed, the image of the unlabelled automorphism group in `S_4` is exactly the six permutations of colours 0,1,2 fixing colour 3. Six explicit paired vertex/colour coset witnesses are recorded per seed. Both labelled seed groups have root orbits

```
{0,...,15}, {16,...,31}, {32,...,47}, {48,49}.
```

In particular the Chung seed and twisted seed are not isomorphic, even allowing a global colour permutation. More generally, **no isomorphism occurs between different source-label families**, even modulo global colours. File labels were used only for this post-computation stratification, never as isomorphism evidence.

| source label | files | classes | class-size histogram |
|---|---:|---:|---|
| seed_chung_xor | 1 | 1 | {1:1} |
| walk_K4 | 100 | 80 | {1:66, 2:9, 3:4, 4:1} |
| walk_K8 | 8 | 8 | {1:8} |
| twisted_seed | 1 | 1 | {1:1} |
| twisted_walk | 150 | 122 | {1:97, 2:22, 3:3} |
| lowbig42 | 1 | 1 | {1:1} |

## Exact encoding and proof of the classification method

Given a colouring, construct a 250-vertex encoding with an **ordered** vertex partition into five cells:

- roots `r_v=v` for `0<=v<50`;
- layer-c vertices `x_(c,v)=50(c+1)+v`, for `c=0,1,2,3`;
- all four identity edges `r_v--x_(c,v)`;
- `x_(c,i)--x_(c,j)` exactly when input edge `{i,j}` has colour c.

An encoding isomorphism preserves each ordered cell. Its root action `p` therefore forces `x_(c,v)` to map to `x_(c,p(v))`, using the identity edges. Layer adjacency says precisely that `p` preserves every colour. Conversely every colouring isomorphism lifts to this encoding. The action on roots is faithful: fixing all roots fixes all 250 vertices.

`classify.py` runs Nauty&Traces 2.9301 via `dreadnaut` on these encodings and stores the complete canonical adjacency, canonical labelling, group data, and orbits. Classes are reconstructed using **full canonical-text equality**, not hash equality; SHA-256 values are only receipt identifiers. Every returned canonical labelling is replayed against its input. Equal canonical adjacencies give explicit maps: if `labA` and `labB` list original vertices in canonical order, map `labA[k]` to `labB[k]` and restrict to roots. All 48 resulting labelled witnesses were checked on all 1225 edges.

For `~_C`, `classify_unlabelled.py` canonizes all 24 globally recoloured versions of each input and takes the lexicographic minimum of the **complete** canonical adjacency. This set of 24 forms, and hence its minimum, is invariant under global colour permutation. Raw receipts for all `261*24=6264` runs are retained.

For automorphisms allowing colour permutations, let `L` be the labelled group and `H` its image in `S_4`. If `q0` is the selected colour permutation, the `q` whose canonical text equals that of `q0` form `q0 H`; their count is `|H|`. Different canonical forms exclude an isomorphism. The full unlabelled order is therefore `|L||H|`. The recorded explicit paired permutations verify membership of every claimed element of `H` and supply one representative of each coset of `L`.

## Independent structural certificates

`certify_structure.py` performs ordinary equitable colour refinement on the same encoding, starting from the five ordered cells.

- **259 files** refine to 250 singleton cells: 202 after four rounds and 57 after five. Any automorphism preserves every refinement cell, so these files are rigorously asymmetric without a search.
- Only the two seeds stabilize at 20 cells, after three rounds.
- For each seed, four explicit Nauty generators are decoded to root permutations. Every generator and every element of its closure was checked as a colouring automorphism. Independent breadth-first enumeration gives exactly 320 and 64 root permutations, matching Nauty's full-group orders, and directly yields the four displayed root orbits. The root action is faithful by the encoding argument above.

See `structure/refinement.jsonl`, `structure/automorphisms.json`, and the raw generator receipts in `structure/raw/`.

The distinct complete canonical certificates, rather than the source filenames, establish separation of the two seeds.

## Receipts and independent replay

- `results/census.jsonl`: one record per input, raw-input and string SHA-256 values, canonical certificate ID, group/orbit statistics, and compressed raw-receipt links.
- `results/canonical/`: all 213 complete labelled canonical adjacencies.
- `results/summary.json`: all 213 class member lists and all explicit labelled isomorphism permutations.
- `results-unlabelled/`: corresponding complete 24-colour census, canonical forms, class witnesses, colour-coset witnesses, and raw receipts.
- `verification_report.json`: replay result. The independent `verify_receipts.py` does not import either classifier or call Nauty. It rechecks all inputs, raw hashes, **6525** canonical labellings, full-text regrouping, all witnesses, all six-element colour-coset claims, and good-colouring status. The good-colouring check exhaustively verifies that every colour-c edge has endpoints with no common c-neighbour.
- `MANIFEST.sha256`: hashes of the scripts, reports and retained artifacts.

To reproduce in fresh directories from this member directory (where `INPUT=../../../.scratch/k50-new/colorings`):

```bash
python3 classify.py "$INPUT" repro-labelled
python3 classify_unlabelled.py "$INPUT" repro-unlabelled
python3 certify_structure.py "$INPUT" repro-structure
python3 verify_receipts.py "$INPUT" repro-labelled repro-unlabelled \
  --output repro-verification.json
```

The final replay exited 0 and reported 261 good colourings, 213 classes in each equivalence, 48 checked witnesses in each quotient, 6525 checked canonical labellings, and the automorphism orders above. `structure.log` independently records the successful closure/refinement run.

This is an archive classification only. It implies no extension to K51, no Ramsey-bound change, and no conclusion about structures not present in the 261 files.
