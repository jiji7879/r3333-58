# K50 arm-overlap and support-touch audit

## Result and scope

This direction produced two self-contained graph-colouring lemmas and an exact,
input-linked finite census of all 261 supplied colourings. The main numerical
result is that in **any** good 4-colouring of $K_{50}$, a 15-arm whose vertices
all have colour-degree at least 15 contains two arm vertices with at least
**seven** common neighbours in that colour, including the root. This is a pure
second-moment bound; no template hypothesis is needed.

Separately, every order-15 root arm in this archive has exactly 11 independent
5-sets in each non-arm colour and exactly one ordered resolving partition.
Only $3,198$ of the $8,895$ such arms have that partition physically realized by
an outside non-touch vertex. Thus the local partition catalogue is not itself a
physical guard.

The census covers every tuple `(file, root, arm colour, outside vertex)` in the
stated scopes. Nothing below extrapolates these complete $K_{50}$ computations
to all $K_{50}$ colourings or to $K_{58}$.

## 1. Rooted independent-set second moment

Let $G_c$ be the graph of colour $c$ in a fixed edge colouring of $K_n$. Take a
$c$-independent set $S$ of size $s\ge2$, and a (possibly empty) set $R$ disjoint
from $S$ with $R\subseteq N_c(v)$ for every $v\in S$. Put $\rho=|R|$ and
$W=V\setminus(S\cup R)$. For $w\in W$, define
$k_w=|\{v\in S:w\in N_c(v)\}|$. Define also
$\lambda_{uv}=|N_c(u)\cap N_c(v)|$ and $C=\binom s2$.

Independence ensures that the colour-$c$ neighbourhoods miss $S$. Double
counting gives

$$
T:=\sum_{w\in W}k_w=\sum_{v\in S}(\deg_c(v)-\rho),\qquad
Q:=\sum_{w\in W}\binom{k_w}{2}=\sum_{\{u,v\}\subseteq S}(\lambda_{uv}-\rho).
$$

For nonnegative integers $k_w$ with total $T$ on $m=|W|$ slots, convexity gives
the exact balanced lower bound $Q\ge Q_{\min}(T,m)$, where, writing
$T=mq+t$ with $0\le t<m$,

$$
Q_{\min}(T,m)=t\binom{q+1}{2}+(m-t)\binom q2.
$$

Consequently some pair has

$$
\lambda_{uv}\ \ge\ \rho+\left\lceil\frac{Q_{\min}(T,m)}{C}\right\rceil .
$$

Indeed, when the displayed ceiling $h$ is positive, assuming every
$\lambda_{uv}<\rho+h$ would give $Q\le(h-1)C<Q_{\min}(T,m)$, a contradiction;
when $h=0$, every pair already contains $R$. Also $Q_{\min}$ is nondecreasing
in $T$, so a lower bound on the degrees can be inserted directly.

### Corollary A: all-high 15-arms in $K_{50}$

Let $S=N_c(r)$ have size 15 and suppose every $a\in S$ has $\deg_c(a)\ge15$.
Triangle-freeness makes $S$ independent and contains no $c$-neighbour of its
members. Take $R=\{r\}$. Then $\rho=1$, $|W|=50-15-1=34$, and
$T\ge15(15-1)=210$. Balancing $210=34\cdot6+6$ yields

$$
Q\ge Q_{\min}(210,34)=6\binom72+28\binom62=126+420=546.
$$

If every pair had at most six common $c$-neighbours including $r$, every pair
would have at most five outside $r$, forcing $Q\le5\binom{15}{2}=525$, contrary
to $546$. Therefore some pair has at least **seven** common $c$-neighbours,
including $r$. The same calculation in the cited $n=58$ setting has 42 slots
and $Q_{\min}(210,42)=420=4\binom{15}{2}$, so its equality case needs extra
structure; at $n=50$ the bare moment inequality already passes the next cap.

### Corollary B: localized four-sender overlap in $K_{50}$

Any four $c$-independent vertices of degrees at least 15 contain a pair with at
least three common $c$-neighbours. Here $\rho=0$, $|W|=46$, $T\ge60$, and

$$
Q_{\min}(60,46)=14.
$$

A pair cap of two would instead imply $Q\le2\binom42=12$. Equivalently, the
first-moment proof gives $60>46+2\binom42=58$. This is the $n=50$ localized
calculation, not an assertion that the numerical LocalCAT58 hypotheses hold at
another order.

## 2. Five-cap and touch consequences

For completeness, here is the standard mixture-cap proof used by the archive
checker. Fix a root $r$, an arm $B=N_c(r)$, an outside vertex $p$, and another
colour $d\ne c$. For
$F=N_d(p)\cap B$, every internal edge $xy$ of $F$ avoids colour $d$ (otherwise
$pxy$ is a $d$-triangle) and colour $c$ (otherwise $rxy$ is a $c$-triangle).
Only the other two colours occur inside $F$. If $|F|\ge6$, any six of its
vertices give a two-coloured $K_6$ with no monochromatic triangle, contradicting
$R(3,3)=6$. (One vertex of a two-coloured $K_6$ has three incident edges of one
colour; among their endpoints, either one such edge closes a monochromatic
triangle or all three internal edges have the other colour.) Hence $|F|\le5$.

If $p$ does **not** touch $B$ in the arm colour $c$, the three sets
$N_d(p)\cap B$ with $d\ne c$ partition $B$, and each has size at most five.
Therefore:

- an arm of size 16 cannot have an outside non-touch vertex;
- at size 15, every non-touch vector has fibre sizes $(5,5,5)$;
- at size 14, every non-touch vector has fibre sizes a permutation of $(4,5,5)$.

These are general good-colouring facts. The archive computations below are
checks of their realization and uniqueness interfaces, not evidence needed for
their validity and not a claim of literature novelty.

## 3. Exact archive census

All inputs were decoded independently in lexicographic edge order, checked for
length/alphabet and absence of monochromatic triangles, and hashed. The source
ZIP has SHA-256
`b611635bfb88fc55337e45ffe03450f0fda412b30beff704027542fa80b0e26d`.
The 261 per-file hashes are in `artifacts/input-hashes.json`.

### 3.1 Rooted arms and overlaps

The table `artifacts/root-arms.csv` has exactly $261\cdot50\cdot4=52,200$ rows.
For each arm it records decoded arm vertices, degree counts, $T$, $Q$,
$Q_{\min}$, the proved lower bound, actual maximum pair overlap and a decoded
maximizing pair, touch histogram, and exact non-touch vectors. The two
expressions for $Q$ were checked against one another in every row.

There are 8,895 arms of size 15. The number of their vertices having
colour-degree at least 15 is distributed as follows:

| high-degree vertices in the 15-arm | arms |
|---:|---:|
| 0 | 212 |
| 12 | 13 |
| 13 | 7 |
| 15 | 8,663 |

In particular, no size-15 arm has exactly 14 high vertices. All 261 files have
at least one all-high arm. Among the 8,663 all-high arms, the pairs
`(moment lower bound, actual maximum common-neighbourhood size)` are exactly

| lower bound | actual maximum | arms |
|---:|---:|---:|
| 7 | 15 | 1,218 |
| 7 | 16 | 7,442 |
| 8 | 16 | 3 |

Thus Corollary A is nonvacuous throughout the archive. The much larger observed
maxima are finite observations, **not** a universal 15/16 theorem and not a
sharpness certificate for the bound seven.

### 3.2 Complete scoped independent-four census

For every file and colour, the script enumerated every independent four-subset
of the sender set $H_{14}=\{v:\deg_c(v)\ge14\}$, and separately every such
subset lying in $H_{15}$. This is the complete population of 6,229,775 and
6,219,010 quadruples respectively. For each quadruple the census records the
maximum of its six pairwise common-neighbourhood sizes. The exact histograms
`(maximum : number of quadruples)` are:

```text
degree >=14:  5:4, 6:1887502, 7:647875, 12:270, 13:1920,
              14:2790, 15:3042340, 16:647074
degree >=15:  6:1883887, 7:646553, 14:2447, 15:3039311, 16:646812
```

There are no degree-$\ge14$ examples with maximum at most four and no
degree-$\ge15$ examples with maximum at most five. Thus Corollary B is not
sharp on these models, but these finite data do **not** prove universal minima
of five or six, and they supply no counterexample to those stronger thresholds.
All rows and per-colour counts are in `artifacts/independent4.csv`.

### 3.3 Touch and cap audit

The independent replay visited 1,918,350 outside supports
`(rooted arm, outside vertex)`. At each, all three non-arm fibres were decoded,
checked independent in their corresponding colour, and checked to have size at
most five. The complete `root-arms.csv` table yields:

| arm size | arms with non-touch | actual non-touch outside vectors | observed fibre profiles |
|---:|---:|---:|---|
| 14 | 493 | 986 | permutations of $(4,5,5)$ |
| 15 | 3,198 | 3,490 | $(5,5,5)$ only |
| 16 | 0 | 0 | none |

The zero at size 16 and these profiles are required by the general cap theorem;
the exact counts are properties of this archive.

### 3.4 All order-15 resolving partitions

For each of the 8,895 order-15 arms, `resolution_census.py` independently

1. formed each non-arm colour graph induced on the arm;
2. exhaustively generated **all** its independent 5-subsets;
3. enumerated all ordered disjoint triples covering the arm, with order given
   by the three colours in increasing numeric order; and
4. decoded every actual outside non-touch vector in the same arm order.

At **every one** of the 8,895 arms, each of the three palettes has exactly 11
sets and there is exactly one ordered resolving triple. (The five-cap supplies
$\alpha\le5$, so these are also complete maximum-independent-set palettes.)
The catalogue is in `artifacts/resolution15.csv`.

At 3,198 arms this unique partition is physically realized; 2,906 arms have one
outside non-touch vertex and 292 have two, accounting for all 3,490 vectors.
Every realized vector equals the unique partition vector. At the other 5,697
arms there is no outside non-touch vertex despite the unique abstract
partition. This is an explicit full-colouring obstruction to treating mere
existence/uniqueness of the local vector as a physical support witness.

Two decoded examples make the coordinate convention concrete:

- `001_seed_chung_xor.txt`, root 0, colour 3, arm
  `[4,5,6,9,14,20,22,23,27,28,33,34,35,41,46]`: the unique vector is
  `000001111122222`, realized identically by outside vertices 48 and 49.
- `002_walk_K4.txt`, root 1, colour 3, arm
  `[5,7,15,21,22,23,26,29,32,34,35,36,40,47,48]`: the unique vector is
  `000111112220220`, but no outside vertex realizes it.

For a non-seed realization, `261_lowbig42.txt`, root 5, colour 3, arm
`[3,6,10,14,15,16,20,28,32,33,36,37,38,42,49]`, has unique vector
`202020211011102`, realized by vertex 39.

This catalogue is an exhaustive statement about rooted arms in the supplied
files. It does not classify all possible order-15 templates, does not construct
an outside vertex where none exists, and does not discharge a $K_{58}$ physical
premise.

## 4. Verification and replay

The receipt `artifacts/verification.json` says `PASS`. A separately written
checker used set intersections rather than the analyzer's bit arithmetic, direct
combinations for the sender census, recursive independent-set generation for
all 8,895 resolution rows, and row-for-row comparisons. It also brute-force
refuted 87,087 six-subsets in the explicit seed $\alpha\le5$ certificates.
Summary: 52,200 arm rows, 1,918,350 outside supports, 8,895 resolution rows,
and 6,229,775 degree-$\ge14$ sender quadruples replayed successfully.

From this directory, the full deterministic replay is:

```bash
python3 analyze_archive.py ../../../.scratch/k50-new/colorings artifacts --jobs 8
python3 resolution_census.py
python3 verify_artifacts.py
sha256sum -c SHA256SUMS
```

`SHA256SUMS` links the scripts and generated artifacts. `artifacts/summary.json`
and `artifacts/resolution15-summary.json` contain the machine-readable totals;
`artifacts/seed-cap-certificates.json` contains explicit maximum independent
sets and induced adjacency masks for representative seed arms. No SAT solver,
timeout, or probabilistic computation is used.

## 5. Delimited conclusions

The useful proved additions are the rooted second-moment inequality, its
nonvacuous seven-common-neighbour $K_{50}$ arm corollary, and the explicit
four-sender corollary. The useful finite result is the complete order-15
11/11/11 unique-resolution census together with its exact realization gap.
The five-cap/touch statements are standard campaign mathematics rechecked in
this new global setting.

No parent closure, Ramsey-bound change, physical $K_{58}$ guard, global
non-isomorphism claim, or universal template classification follows. The
accepted global status remains $51\le R_4(3)\le62$.
