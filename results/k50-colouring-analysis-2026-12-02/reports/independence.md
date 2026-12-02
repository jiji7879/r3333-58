# Exact C16 census of the K50 archive

## Scope and result

Vertices are the 0-based labels $0,\dots,49$. For an archive string $x$ and
colour $c\in\{0,1,2,3\}$, let $G_{x,c}$ be its colour graph on 50 vertices:
$\{i,j\}\in E(G_{x,c})$ precisely when the digit at lexicographic edge position
$(i,j)$ is $c$. I checked all 261 supplied strings directly; no `index.csv` or
filename metadata is used.

**Theorem (complete archive census).** Every one of the $261\times4=1044$
colour graphs has independence number exactly $16$:

| colour | number of graphs | alpha = 16 | alpha = 17 |
|---|---:|---:|---:|
| 0 | 261 | 261 | 0 |
| 1 | 261 | 261 | 0 |
| 2 | 261 | 261 | 0 |
| 3 | 261 | 261 | 0 |
| total | 1044 | 1044 | 0 |

Thus all 261 colourings satisfy C16 in every colour, if C16 means
$\alpha(G_{x,c})=16$. The invariant is constant on this archive and therefore
cannot distinguish its named families. This statement is not made about
colourings outside the archive.

The SHA-256 of the ordered raw-input manifest is
`a39a6b3761f739e5d6b5f20a8c1c72ff8ca9c5aab03a48e5aa980b5ec6f0977e`.
The manifest consists, in sorted filename order, of lines
`<sha256(raw file bytes)>  <filename>\n`. Raw hashes include the terminal
newline.

## A solver-independent upper bound

The following argument applies to **every** 4-colouring of a complete graph
with no monochromatic triangle, not just to $K_{50}$ or this archive.

**Lemma 1 (two colours on six vertices).** A 2-colouring of $K_6$ has a
monochromatic triangle.

*Proof.* From any vertex $v$, three incident edges have the same colour, say to
$a,b,d$. If one of the edges $ab,ad,bd$ has that colour, it closes a
monochromatic triangle with $v$; otherwise those three edges form a triangle in
the other colour. $\square$

**Lemma 2 (C16 upper bound).** In a good 4-colouring of $K_n$, every colour
graph $G_c$ satisfies $\alpha(G_c)\le16$.

*Proof.* Let $S$ be independent in $G_c$. All edges inside $S$ use the other
three colours. Suppose $|S|=17$, and fix $v\in S$. For any colour $d\ne c$,
there are at most five $d$-edges from $v$ into $S$. Indeed, if there were six,
let their other endpoints form $A$. No edge inside $A$ is $c$ (because $S$ is
$c$-independent) or $d$ (it would make a $d$-triangle with $v$). The remaining
two colours would give a monochromatic triangle by Lemma 1, a contradiction.
Consequently the 16 edges from $v$ to $S\setminus\{v\}$ are partitioned into
three sets of size at most five, so $16\le15$, impossible. $\square$

Accordingly, **a directly checked independent set of size 16 is an optimality
certificate**: it proves $\alpha\ge16$, and Lemma 2 proves $\alpha\le16$.
SAT is not needed for the mathematical completeness of the census.

There is also a direct connection with the classical $K_{16}$/$K_{17}$ Ramsey
boundary. After deleting colour $c$, any such independent 16-set induces a good
3-colouring of $K_{16}$. Conversely, an independent 17-set would give a good
3-colouring of $K_{17}$, which Lemma 2's proof rules out. The listed witnesses
therefore also directly certify $R_3(3)>16$; no claim of novelty for this
classical Ramsey fact is made.

## The checked certificates

`independence_census.csv` has exactly one row per (file, colour), containing the
raw-file SHA-256, colour, edge count, $\alpha=16$, and one explicit sorted
16-vertex witness using original 0-based coordinates. The checker
`verify_independence.py` independently rereads every original string and:

1. requires exactly 261 distinct, newline-terminated 1225-digit strings in
   `{0,1,2,3}`;
2. checks every file hash and every one of the 1044 witnesses against all
   $\binom{16}{2}=120$ original edge digits;
3. directly rechecks that all 1044 colour graphs are triangle-free;
4. checks coverage, edge counts, and the input-manifest and CSV hashes; and
5. verifies the equality-structure consequences below on every witness.

It returned `PASS` for all 261 files, 1044 witnesses, and 1044 induced good
$K_{16}$ 3-colourings. See `direct_verification.json` and
`direct_verification_run.log`. The census CSV SHA-256 is
`44ed42ed20a371edba5910608964e19c0bdb7c39a85bf5bbc4f12fdf1f654086`.

For example, in `001_seed_chung_xor.txt` (raw SHA-256
`a7494318fdffdfd3f4cf941c535cfb534dc10442a3d5b1504a4081d4cd498e53`),
colour 0 has witness $\{0,1,\dots,15\}$, colour 1 has
$\{16,17,\dots,31\}$, and colour 2 has $\{32,33,\dots,47\}$. In
`261_lowbig42.txt`, colour 3 has witness
$\{1,2,6,9,14,21,23,30,32,33,38,39,40,46,48,49\}$.
These are examples only; the CSV supplies all 1044.

### Computational cross-check

The primary computation used seeded greedy lower bounds followed by exact
CaDiCaL 1.9.5 calls with sequential-counter cardinality encodings, iterating to
the first UNSAT bound. A separate replay used a different solver (MiniSat 2.2)
and a different encoding (totalizer) to refute independent 17-sets in all 1044
graphs. Both runs completed without timeouts or conflict/decision limits.
The second replay returned `PASS`, with 823,782 total conflicts and at most
1,624 for any graph (`sat_crosscheck.csv`, `sat_crosscheck.json`). These are
cross-checks only; Lemma 2 and the direct witnesses already prove the result.

## Equality structure and the attachment interface

The same $K_6$ argument gives stronger forced structure whenever equality holds.

**Lemma 3 (C16 regularity).** Let $S$ be $c$-independent with $|S|=16$. For
each $d\ne c$, the colour-$d$ graph induced on $S$ is 5-regular, hence has 40
edges. Every $v\in S$ has degree signature $(0,5,5,5)$ within $S$, up to
permuting colour labels.

*Proof.* The proof of Lemma 2, with $S\setminus\{v\}$ of size 15, shows that
each of the three other-colour degrees at $v$ is at most five. They sum to 15,
so all three equal five. $\square$

The direct checker verified all $1044\cdot16=16,704$ vertex degree signatures
and all $1044$ edge-count signatures $(0,40,40,40)$, up to colour permutation.

**Lemma 4 (arm caps and mandatory attachment).** With $S$ as above, let $v$ be
outside $S$, set
$a=|N_c(v)\cap S|$, and set $b_d=|N_d(v)\cap S|$ for $d\ne c$. Then
$$0\le b_d\le5,\qquad a=16-\sum_{d\ne c}b_d\ge1,
\qquad a-1=\sum_{d\ne c}(5-b_d).$$
In particular, $S$ is maximal independent, and $a=1$ forces
$(b_d)_{d\ne c}=(5,5,5)$. There is no analogous nontrivial upper bound on $a$
beyond $a\le16$.

*Proof.* For $d\ne c$, within $A=N_d(v)\cap S$ no edge has colour $c$ or $d$,
for the same two reasons as in Lemma 2. If $|A|\ge6$, Lemma 1 applied to the
remaining two colours yields a monochromatic triangle. Thus $b_d\le5$. The
four colour counts sum to $|S|=16$, giving the identities and $a\ge1$. The
last sentence's existence assertion is certified by the $a=16$ example below.
$\square$

`attachment_census.py` checked these inequalities and identities for all
$1044\cdot34=35,496$ outside-vertex incidences of the **listed** witnesses.
This is complete for those witnesses, not an enumeration of all C16 sets or a
new isomorphism invariant. It found 31 canonical profiles $(a,\operatorname{sort}(b_d))$;
`attachment_profiles.csv` gives every profile and count. The exact
$a$-histogram is:

| a | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| count | 65 | 8 | 33 | 40 | 25100 | 6653 | 1218 | 9 | 1 | 4 | 52 | 255 | 481 | 489 | 589 | 499 |

Decoded boundary examples, replayed by the script and listed with every
incident $(u,\text{colour})$ pair in `attachment_summary.json`:

* $a=1$, $b=(5,5,5)$: `251_twisted_walk.txt`, colour 3, outside vertex 19,
  $S=\{0,3,4,9,21,26,28,30,32,34,38,40,42,44,45,48\}$; attachment counts in
  original colour order are $(5,5,5,1)$.
* $a=16$, $b=(0,0,0)$: `261_lowbig42.txt`, colour 3, outside vertex 7, with
  the colour-3 witness displayed above; attachment counts are $(0,0,0,16)$.
  Thus any proposed universal strengthening $a\le15$ is false.
* A non-extreme example $a=2$, $b=(5,4,5)$ occurs in
  `205_twisted_walk.txt`, colour 3, outside vertex 7; original-colour counts
  are $(5,4,5,2)$.

## Reproduction and artifact map

Run from `.ultramath/smx5hyy5d/m5/`:

```bash
python3 results/independence_census.py
python3 results/verify_independence.py
python3 results/verify_sat.py
python3 results/attachment_census.py
```

* `independence_census.py`, `independence_census.csv`: complete primary census.
* `independence_summary.json`: full input hash manifest and per-file results.
* `verify_independence.py`, `direct_verification.json`: solver-independent replay.
* `verify_sat.py`, `sat_crosscheck.csv`, `sat_crosscheck.json`: independent SAT replay.
* `attachment_census.py`, `attachment_profiles.csv`, `attachment_summary.json`:
  bounded attachment census and decoded counterexamples.
* `*_run.log`: captured successful run output.

No K51 colouring was constructed or assumed. Nothing here changes the accepted
$51\le R_4(3)\le62$ bounds. I did not classify the supplied K16 colourings up
to isomorphism, count all maximum independent sets, or infer non-isomorphism
of archive strings from their labels.
