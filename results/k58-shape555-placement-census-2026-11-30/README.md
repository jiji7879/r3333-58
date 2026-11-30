# Exact shape-555 placement census (30 November 2026)

## Result and scope

For the 1,024 shape-555 hard parents of row `00457a253b04` (zero-based case indices
1024–2047), an independent count from the **certified complete $K_{16}$ catalogue** gives:

- **251,444** labelled placements, with no zero-placement case;
- exactly **1,120** orbits under the product twin group $S_a\times S_b$;
- orbit histogram `{1:960, 2:41, 3:16, 4:6, 6:1}`;
- exactly **36 literally unique placements**: cases 1882–1887, 1914–1919, 1946–1951,
  1978–1983, 2010–2015 and 2042–2047;
- 960 one-orbit cases have only the copy $K_{16}$ class; the other 64 cases contain both classes.

This is a placement census, **not an UNSAT result**. It closes no case, changes no exclusion total,
and makes no claim about a row, profile, cover, Lemma L or a Ramsey bound. Shapes 455, 545 and 554
are not covered by this particular computation.

The [member's full derivation and reproduction files](results/k58-shape555-placement-census-2026-11-30/code/results.md)
are included. Rebuild everything with:

```sh
cd results/k58-shape555-placement-census-2026-11-30/code
./reproduce.sh
```

## Why the orbit total is exact

The placement count uses the two complete $K_{16}$ classes and an exact core-embedding/factorial
identity. The twin group can have at most ten moved vertices. Exhaustive backtracking over all
vertex permutations finds 160 and 32 colour-preserving automorphisms of the two $K_{16}$ templates;
their nonidentity support sizes are respectively `{12,15,16}` and `{12,16}`. A placement's
automorphism group is conjugate to one of these groups, and conjugation preserves support. No
nonidentity twin permutation can fix a placement, so every orbit has full size $|T|$ and division by
$|T|$ is exact.

The earlier proposed cycle argument was rejected: it treated vertices outside a cycle as fixed.
The included automorphism-support proof replaces it rather than relying on that argument.

## Independent checks performed by the judge

- Full `reproduce.sh` completed successfully. The placement and copy classification computations were
  regenerated with identical results. A later correction to the auxiliary `pins` field did not alter
  placements or orbit counts; the final ledger also passes `pins = core_pins + twins[0] + twins[1]`.
- **132** completed catalogue-free exhaustive searches all agree with the counting identity. Four more
  searches (cases 1024, 1025, 1029 and 1120) reached their node cap and are not counted as comparisons.
- Complete explicit placement lists agree on cases 2047 (1), 1500 (6), 1200 (48) and 1100 (144).
  Case 1024's 86,400-element list was not exhaustively materialised; its count follows from the same
  identity, not from a timeout.
- Independently written automorphism enumeration reproduced both groups and support histograms:
  [log](results/k58-shape555-placement-census-2026-11-30/independent-aut-support.log).
- Independently written product-group orbit enumeration found full orbits only: case 1100 has 144/144,
  case 1034 has 1,440/720 = 2, case 1057 has 576/576 = 1, and case 1026 has 11,520/2,880 = 4:
  [log](results/k58-shape555-placement-census-2026-11-30/independent-orbit-check.log).
- The rewritten case enumeration was compared with the owner's original on all **125,248** cases and
  all **47** case-unit literals per case.
- Negative edge units do not change this placement set: within every shape-555 neighbourhood they occur
  only on positively pinned edges; the others involve vertex 16, outside $N_1(17)$.
- The corrected propagation values are 272→272, 322→326, 322→326 and 349→356 for cases 2047, 1500,
  1531 and 1100. Thus only 0, 4, 4 and 7 further edges appear; this does not supply a block refutation.

Run the inexpensive semantic ledger audit with:

```sh
python3 results/k58-shape555-placement-census-2026-11-30/verify.py
(cd results/k58-shape555-placement-census-2026-11-30/code && sha256sum -c SHA256SUMS)
```

`independent-reproduce.log` records the first full replay, before the auxiliary `pins` metadata was
corrected. The final hashes in `code/SHA256SUMS` cover the corrected artifacts used here.
