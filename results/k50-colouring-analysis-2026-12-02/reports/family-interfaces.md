# Clebsch arm interfaces in the two seeds, and a twist-invariance boundary

## Scope and input identity

This is a complete structural analysis of exactly two files, not a census of the 261-file archive:

* `001_seed_chung_xor.txt`, raw SHA-256 `a7494318fdffdfd3f4cf941c535cfb534dc10442a3d5b1504a4081d4cd498e53`;
* `110_twisted_seed.txt`, raw SHA-256 `a82a077b66f1e5a665483d466ba7f5a109c7786c5b5059f960b18c970a4e6fa0`.

The 1225 digits were decoded in the specified lexicographic edge order. Write
$B_b=\{(b,x):0\le x<16\}$ for vertices $16b,\ldots,16b+15$, with $x$ regarded as a four-bit vector. Vertices 48 and 49 are called exceptional. No assertion below is inferred from a filename.

For both files, an independent direct computation found zero monochromatic triangles in every colour. This rechecks the premise; it is not a new lower-bound construction.

## 1. Exact algebraic reconstruction of the seed

Identify a nibble with an element of $\mathbb F_{16}=\mathbb F_2[t]/(t^4+t+1)$, written in the polynomial basis. Addition is bitwise XOR, and the integer 2 is the primitive element $t$. Define the three cubic-residue classes
$$
D_r=\{t^{3k+r}:0\le k<5\},\qquad r=0,1,2.
$$
Concretely,
$$
\begin{aligned}
D_0&=\{1,8,10,12,15\},\\
D_1&=\{2,3,7,11,13\},\\
D_2&=\{4,5,6,9,14\}.
\end{aligned}
$$
Each $D_r$ is the connection set of a graph on the 16 field elements with Clebsch parameters $(16,5,0,2)$: it is 5-regular, adjacent pairs have no common neighbour, and distinct nonadjacent pairs have exactly two. The certificate checks all these pairs, not merely the regularity.

The seed is reconstructed as follows. Addition below is XOR; colour arithmetic in the first formula is modulo 3.

* **Inside $B_b$:** if $x+y\in D_r$, the colour is $3$ when $r=2$, and $b+r+1\pmod3$ when $r=0,1$. Thus the three present colours each have five differences, and colour $b$ is absent.
* **Between $B_b$ and $B_d$, $b<d$:** use the following table. Put $z=x+y$ and $t=z+a_{bd}$. If $z=a_{bd}$, use the rare colour $q_{bd}$; otherwise, if $t\in D_r$, use $\beta_{bd}(r)$.

| $(b,d)$ | $a_{bd}$ | $(\beta_{bd}(0),\beta_{bd}(1),\beta_{bd}(2))$ | rare $q_{bd}$ |
|---|---:|---|---:|
| $(0,1)$ | 2 | $(1,0,3)$ | 2 |
| $(0,2)$ | 7 | $(0,2,3)$ | 1 |
| $(1,2)$ | 5 | $(2,1,3)$ | 0 |

* **Exceptional vertices:** both 48 and 49 have colour $b$ to every vertex of $B_b$, along all three blocks, and the edge $(48,49)$ has colour 3.

`family_certificate.py` reconstructs this colouring and compares the resulting string to all 1225 input digits. They match exactly; the reconstructed-string SHA-256 is the input digit-string SHA-256 `d8ab7738daa757b4fefe6e26a4ae5a35feb6e7cb2288f1030257e63e669d0283`.

## 2. Arm-interface lemma and exact second moment

The following is the general lemma behind the regularity and overlap claims. Use $+$ for XOR.

**Lemma.** Let $D$ be one of the $D_r$ above, let $a$ be a field element, and colour a $16\times16$ bipartite interface by the rule
$$
x\sim y\quad\Longleftrightarrow\quad x+y\in a+D.
$$
For distinct senders $x,x'$ on one side, the number $M(x,x')$ of common neighbours on the other side is
$$
M(x,x')=\begin{cases}0,&x+x'\in D,\\2,&x+x'\notin D.\end{cases}
$$
Consequently $M\le2$. Among all 120 sender pairs, 40 have intersection 0 and 80 have intersection 2. If, instead, the connection set is a singleton $\{a\}$, the interface is a perfect matching and every such intersection is zero.

**Proof.** A common receiver $y$ corresponds to $z=x+a+y\in D$ satisfying $z+(x+x')\in D$, and conversely. Thus $M(x,x')$ is the relevant common-neighbour count in the Cayley graph with connection set $D$. The displayed values are precisely its $(16,5,0,2)$ parameters. Each of the five differences in $D$ gives $16/2=8$ unordered sender pairs, accounting for the 40 zero pairs. A singleton XOR class pairs $y$ only with $x=y+a$, proving the matching statement. $\square$

More generally, let $S$ be a set of $m$ senders, let $d_S(y)$ count their neighbours at receiver $y$, and let $e_D(S)$ count pairs of distinct elements of $S$ whose difference lies in $D$. The lemma gives the exact arm-local second-moment identity
$$
\boxed{\quad\sum_y\binom{d_S(y)}2
      =2\left(\binom m2-e_D(S)\right)
      =m(m-1)-2e_D(S).\quad}
$$
For all 16 senders, $e_D(S)=40$, so this value is $160$. Equality in the pairwise-upper-bound expression $m(m-1)$ occurs exactly when $e_D(S)=0$. These are identities for one receiving block, not estimates assembled from several blocks.

## 3. Verified realization in both seeds

The full-per-block receipt records every degree and all $\binom{16}{2}$ pairwise intersections for every colour, on both sides of every cross interface. The resulting exhaustive summary is:

| interface | colours | degree at every vertex on either relevant side | common neighbours of distinct same-side senders |
|---|---|---|---|
| inside one block | the three non-omitted colours | 5 | histogram $0^{40},2^{80}$ |
| inside one block | the omitted colour | 0 | histogram $0^{120}$ |
| between two blocks | the rare colour | 1 (a perfect matching) | histogram $0^{120}$ |
| between two blocks | the other three colours | 5 | histogram $0^{40},2^{80}$ |

This table is true for both named files. In particular, the sharp cap 2 and the full-sender second moment 160 hold for each 5-regular interface, without assuming XOR invariance for the twisted file.

The block omissions, rare cross colours, and whole-graph degrees are:

| file | omitted colours in $B_0,B_1,B_2$ | rare colours for $01,02,12$ | ordinary degree profiles in $B_0,B_1,B_2$ |
|---|---|---|---|
| seed | $0,1,2$ | $2,1,0$ | $(12,11,11,15)$, $(11,12,11,15)$, $(11,11,12,15)$ |
| twisted | $2,1,0$ | $0,1,2$ | $(11,11,12,15)$, $(11,12,11,15)$, $(12,11,11,15)$ |

Each listed ordinary profile occurs at all 16 vertices of its block. Each exceptional vertex has profile $(16,16,16,1)$.

**A precise boundary for XOR-invariance arguments.** In the original coordinates, the twisted file has 48 ambiguous classes among the 93 block-pair XOR difference classes (45 internal and 48 cross classes in total); the seed has none. For an explicit witness, ordinary edges $(0,5)$ and $(1,4)$ both lie in $B_0$ and both have difference $0\oplus5=1\oplus4=5$, but their twisted colours are respectively 3 and 1. Therefore a lemma requiring raw-coordinate XOR invariance does not apply to the twisted file. The overlap table nevertheless survives as a separately checked finite statement. This says nothing about isomorphism or non-isomorphism after a vertex relabelling.

**The cap cannot be exported to the whole colouring.** For example, in the seed, vertices 0 and 1 have six colour-3 common neighbours, namely $4,5,22,23,34,35$: two in each of the three receiving blocks $B_0,B_1,B_2$. Thus 2 is only a fixed-receiving-block bound.

## 4. Replay and receipts

From this member's directory:

```bash
python3 family_certificate.py \
  --input-dir ../../../.scratch/k50-new/colorings \
  --output family_receipt.json
python3 matrix_replay.py \
  --input-dir ../../../.scratch/k50-new/colorings \
  --receipt family_receipt.json --output matrix_replay.json
```

The first script was run twice to different paths and the receipts were byte-identical. The second independently recomputes the intersections using matrix multiplication, checks all 12 internal and 24 oriented cross interfaces per file against the receipt, and recomputes triangle counts via adjacency-matrix traces. It passed. Artifacts:

* `family_certificate.py`: algebraic reconstruction, exhaustive checks, and input-linked JSON generator;
* `family_receipt.json`: every histogram and decoded witnesses;
* `family_check.log`: successful generation summary;
* `matrix_replay.py` and `matrix_replay.json`: independent replay source and receipt;
* `matrix_replay.log`: successful replay output.

No other archive member is covered by this certificate. No $K_{51}$ colouring, parent closure, isomorphism classification, universal $K_{58}$ statement, or change to $51\le R_4(3)\le62$ is claimed. No literature-novelty claim is made.
