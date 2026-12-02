# K50 counterexample analysis: checked structural results

**Status: VERIFIED with exact bounded scopes.** Six Ultramath research directions were independently checked and accepted. The archive is useful both as new structural evidence and as a library of explicit boundary models. Nothing here constructs a good K51 colouring or changes the accepted interval $51\le R_4(3)\le62$.

## Inputs

Source archive: `attachments/see-if-analyzing-these-02qv/K50_colorings_2026-12-01.zip`, SHA-256 `b611635bfb88fc55337e45ffe03450f0fda412b30beff704027542fa80b0e26d`.

The archive contains 261 distinct one-line strings of 1,225 digits, encoding all edges of $K_{50}$ in lexicographic order. Every string was independently checked for no monochromatic triangle and matched byte-for-byte to the ZIP entries. The advertised `index.csv` is not included in the ZIP; all statistics were regenerated rather than inferred from filenames or metadata. Ordered raw-input SHA-256: `fee0c477ae96d3bf99cda874354e3694ac18a358b52c20c962cf4dc2105b7a8f`.

## Results

### 1. Independence and equality structure

Every one of the $261\cdot4=1,044$ colour graphs has independence number exactly 16. Every independent 16-set in the supplied CSV is direct lower evidence. Independently, an independent 17-set would induce a three-coloured $K_{17}$ on the other colours; each other-colour degree is at most five, forcing the incident 16 edges to sum to at most 15, a contradiction. No SAT trust is required.

All 16,704 degree signatures are $(0,5,5,5)$ and all listed induced $K_{16}$s have edge-count signature $(0,40,40,40)$. Outside attachments satisfy $b_d\le5$, $a=16-\sum b_d\ge1$, and $a-1=\sum(5-b_d)$. Hence $a=1$ forces $(5,5,5)$. The explicit $a=16$ example refutes a universal $a\le15$ strengthening. All 35,496 outside incidences passed. See `reports/independence.md`.

### 2. Degree thresholds

Counts of vertices with some colour-degree at least 15 are exactly

```text
42:1, 47:1, 48:82, 49:131, 50:46.
```

`261_lowbig42.txt` is the unique minimum and a verified counterexample to any universal >=43 claim. Its eight low vertices are `6,12,19,27,38,39,43,49`, and all 42 other vertices are high only in colour 3. Colour 3 has degree distribution $13^7,14^1,15^{31},16^{11}$.

The cap-16 averaging inequality $2m\le16h+14(50-h)$ gives $h\ge\lceil(2m-700)/2\rceil$: only 23 for `lowbig42`, and at most 33 anywhere in the archive. Thus this **specific bare one-colour argument cannot establish 36**. It is not a refutation of a structural proof using more information. See `reports/degrees.md`.

### 3. Algebraic interfaces

Both seeds have exact GF(16) cubic-residue/Clebsch structure. In a translated Clebsch interface, distinct same-side senders have at most two common receivers, with 40 empty and 80 nonempty overlap pairs. For any sender set of size $m$,

$$Q(S)=\sum_y\binom{k_y}{2}=m(m-1)-2e_D(S),$$

which is 160 on the full 16-sender interface. Singleton XOR classes are perfect matchings. The twisted seed nevertheless has 48 of 93 raw XOR classes nonconstant, so raw-coordinate XOR invariance must not be assumed. The cap is per receiving block; same-block vertices also have six common neighbours when counted across all receiving blocks. See `reports/family-interfaces.md`.

### 4. Symmetry and isomorphism

There are exactly **213 vertex-relabelling isomorphism classes**, with class-size histogram

```text
174 singleton classes, 31 size 2, 7 size 3, 1 size 4.
```

The same 213-partition holds when one additionally permits any of the 24 global colour permutations. There are no isomorphisms between different source-family labels. All 48 non-representative files have explicit replayed witnesses in both equivalences.

Labelled automorphism orders are 320 for the Chung seed, 64 for the twisted seed and 1 for each other file. Allowing global palette actions multiplies those to 1920 and 384. Each seed has exactly $S_3$ on colours 0,1,2 fixing colour 3, with explicit six-element coset witnesses and root orbits $16|16|16|2$. The two seeds are different up to global colour permutation. All 6,525 canonical labellings and all 967 manifest records passed. See `reports/symmetry.md`.

### 5. Arm overlaps and realization boundaries

For an all-high 15-arm in $K_{50}$,

$$Q_{\min}(210,34)=546>5\binom{15}{2}=525.$$

Therefore some pair has at least six common colour-neighbours outside the arm and seven including the root. This second-moment theorem needs no template pinning and is nonvacuous throughout all 8,663 all-high arms in the archive. Observed maxima are usually 15 or 16, but those are archive data, not a universal sharpness theorem. Four independent degree-15 senders also contain a pair with three common colour-neighbours.

Every one of the 8,895 order-15 arms has exactly 11 independent 5-sets per non-arm colour and a unique ordered resolving partition into three such sets. Only **3,198 arms realize that partition**: 2,906 via one outside non-touch vertex and 292 via two, for 3,490 vectors. The remaining **5,697 do not**, so local uniqueness is not itself a physical guard. Full replay covered 52,200 root arms, 1,918,350 outside supports and 8,895 complete partition rows. See `reports/arm-overlap.md`.

### 6. Certified old-edge extension radius

For every supplied labelled K50 string $a$, $\operatorname{Ext}_2(a)=\varnothing$: **no good one-vertex extension exists after changing at most two old-edge colours**. Hence fixed-edge extension and every single-edge recolour extension are impossible; every good one-vertex extension has old-edge Hamming distance at least 3.

This is a finite labelled-neighborhood conclusion, **not a global nonexistence theorem for good K51 colourings**.

All 783 exact CNFs returned UNSAT and all 783 CNF/DRAT pairs were independently replayed to `s VERIFIED`:

| radius | all files | clauses per file | verifying policy |
|---|---:|---:|---|
| 0 | 261 | 1,575 | independent drat-trim plus independent small RUP checker |
| 1 | 261 | 103,246 | independent drat-trim |
| 2 | 261 | 110,588 | independent drat-trim |

Proof-set hashes are respectively `8970dbe45d5a3d6f3057a9ea7f01ff664ababfefae7a090691997dd006dc13e1`, `179a66523570a786716b1e277edb305d6364acee04f86fb7c1162bf2deeaf3cd`, and `1745dee5837a8535cabc3071bdccb2052726a6724b71a2872a2cc56a987bf443`. A corrupted-CNF control returned `s NOT VERIFIED`. See `reports/extension.md` and the machine receipt `reports/extension-verification.json`.

## Evidence and limits

Detailed reports and machine receipts are in `reports/`. Original generators, exhaustive tables and full proofs remain at their stated `.ultramath/smx5hyy5d/` member directories, including approximately 3.2 GB of extension CNF/DRAT data. Those large artifacts are deliberately **not committed**. The source ZIP and all representation queries can be regenerated from those scripts; no archive is required in Git.

Accepted results are bounded as follows:

- census and symmetry claims apply to the supplied 261 inputs;
- general graph/second-moment lemmas apply only with their explicit hypotheses;
- observed maxima are not universal sharpness estimates;
- unique abstract resolution vectors are not physical guards;
- extension nonexistence is only at Hamming radius at most two;
- no parent, cohort, wall, sequential `ChainReady`, or Ramsey-bound closure is asserted.

The coordinated run was `smx5hyy5d`: six members, `moonshotai/kimi-k3.1-pro`, maximum reasoning. All six bounded solutions were accepted after independent replay.
