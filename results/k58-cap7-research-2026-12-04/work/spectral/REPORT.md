# Direction 8 (m8): falsifiability of the cap-7 red-only world

**Question addressed.** Does there exist a triangle-free 15-regular graph $G$ on 58 vertices with
all red codegrees $q\le 7$ (cap-7 world) and independence number $\alpha(G)\le 16$?
If yes, every red-only argument (handoff suggestion 1, directions 1 and 5) is dead.
If no, cap 7 dies with no colour information at all.
Throughout, $n=58$, $d=15$, $q(x,y)=|R(x)\cap R(y)|$, and the identity
$\sum_{x<y} q(x,y)=58\binom{15}{2}=6090$ holds, so over the $1218$ non-adjacent pairs the
mean codegree is **exactly 5** and $\max q\ge 5$; with $L4$ ($\max q\ge 7$) the cap-7 world has
$\max q=7$ exactly.

**Outcome.** No countermodel was found, and cap 7 was not disproved. Three rigorous results and a
set of documented failures are below. The failures are worth having: they say where a
countermodel is *not*, and they show that the cap is much more restrictive than $L4$
(the proven bound $\max q\ge 7$) suggests.

---

## 1. Rigorous: every triangle-free 15-regular circulant on $Z_{58}$ violates the cap

**Theorem 1.** Let $G$ be a circulant on $Z_{58}$ (connection set $S=-S$, $0\notin S$,
$|S|=15$) that is triangle-free. Then $\max\{q(x,y): x<y,\ xy\notin E\}\ \ge\ 8$.
Hence no circulant lies in the cap-7 world.

*Proof.* $S=-S$ and $|S|$ odd force $29\in S$ and $S=\{29\}\cup\{\pm x_1,\dots,\pm x_7\}$,
$x_i\in\{1,\dots,28\}$; so there are exactly $\binom{28}{7}=1{,}184{,}040$ candidates.
Triangle-freeness of a circulant is equivalent to $S\cap(S+S)=\emptyset$ (a monochromatic
triangle is $s_1+s_2=s_3$ with $s_i\in S$, repetitions allowed, and $s=0$ is excluded).
A depth-first search over the $\binom{28}{7}$ choices with incremental pruning of
$S\cap(S+S)\neq\emptyset$ (1 s) returns exactly **5042** sum-free sets: 3432 with $S$ entirely
odd (these give $K_{29,29}$-like bipartite graphs) and 1610 with mixed parity. For each of the
5042 the codegree of every non-adjacent pair was computed from the full $58\times58$ adjacency
matrix ($\sum q = 6090$ held in all cases, as it must). Histogram of $\max q$:

| $\max q$ | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|---|---|
| count | 2 | 196 | 2100 | 1610 | 966 | 140 | 28 |

(Sum $=5042$; every one of the 5042 has non-edge codegree sum exactly 6090, as forced.) An
earlier version of this table mis-added three columns by summing only the rows with
$\min q=0$; the figures above were recomputed directly from the adjacency matrices and agree with
an independent census (2, 196, 2100, 1610, 966, 140, 28).

The two extremal cases ($\max q=8$) both have $S\subseteq$ odd residues, hence are bipartite and
have $\alpha=29$; their connection sets are
$\{1,5,7,9,13,23,25,29,33,35,45,49,51,53,57\}$ and
$\{3,11,15,17,19,21,27,29,31,37,39,41,43,47,55\}$.
Script: `enum_circ.py` (writes `sumfree_circ.json`; reruns in about one second).
$\square$

This is a finite check of 5042 cases, not a hand proof, but it is small and completely
reproducible. It kills the *whole* cyclic vertex-transitive slice of the cap-7 world, which is a
natural first place to look for a countermodel.

## 2. New rigorous constraint: the codegree cap forces a small second eigenvalue

The following inequality is elementary and appears not to be in the ledger. It converts the cap
into a *spectral* restriction, which is exactly the kind of hypothesis the count LPs cannot see
(relevant to direction 5 and to any flag-algebra relaxation).

**Lemma 2 (spectral cap lemma).** Let $G$ be a triangle-free $d$-regular graph on $n$ vertices
whose codegrees satisfy $q(x,y)\le c$ for all non-adjacent pairs (adjacent pairs have $q=0$).
Put $R=c\,(n-d-1)-d(d-1)$ (for $n=58$, $d=15$: $R=42c-210$). Then every eigenvalue $\lambda\ne d$
of the adjacency matrix satisfies
$$\bigl|\lambda^2+c\lambda+c-d\bigr|\ \le\ R .$$
Consequently, for $n=58$, $d=15$,
$$\lambda_2\ \le\ \frac{-c+\sqrt{c^2+164c-780}}{2},\qquad
\lambda_{\min}\ \ge\ \frac{-c-\sqrt{c^2+164c-780}}{2}.$$

*Proof.* $C:=A^2-dI$ is the codegree matrix: $C_{xy}=q(x,y)$ for $x\ne y$, $C_{xx}=0$, and
$C\ge 0$ because adjacent pairs have $q=0$ (triangle-freeness). Row sums:
$\sum_y C_{xy}=d(d-1)=210$. The cap says $C(x,y)\le c\,(J-I-A)_{xy}$ for all $x\neq y$, and both
sides are $0$ for adjacent pairs, so $C':=c(J-I-A)-C$ is entrywise non-negative with constant row
sum $R=c(n-d-1)-d(d-1)$. By Perron–Frobenius every eigenvalue $\nu$ of $C'$ satisfies
$|\nu|\le R$. For $v\perp\mathbf 1$ with $Av=\lambda v$: $Jv=0$, so
$C'v=-(\lambda^2+c\lambda+c-d)\,v$. Hence $|\lambda^2+c\lambda+c-d|\le R$. Solving the two
inequalities gives the stated interval. $\square$

**Numerical check.** Verified on all 5042 triangle-free circulants of Theorem 1 (with
$c=\max q$ each time; worst observed $\lambda_2=8.39$ at $c=12$, bound $12.25$) and on the
project's certified $\alpha=16$ red graph (`graph.json` in
`K58_14b_global_red_certificate.zip`: $c=12$, $\lambda_2=5.254$, $\lambda_{\min}=-10.771$).
Script: `spectral_check.py`.

**What it says in the cap-7 world** ($c=7$): all nontrivial eigenvalues lie in
$[-13.709,\ 6.709]$. In particular the graph must be a good expander in the sense
$\lambda_2\le 6.71$, i.e. it must be *further* from bipartite than a random 15-regular graph
($\lambda_2\approx 2\sqrt{14}=7.48$ would be expected generically). Any explicitly constructed
candidate can be rejected instantly by computing $\lambda_2$; this is a cheap filter that no
counting argument reproduces.

**Consistency test at $c=5$.** Since the mean codegree is exactly 5, $c=5$ means *all*
codegrees equal 5, i.e. an srg$(58,15,0,5)$. Lemma 2 then gives
$\lambda\in\{(-5\pm\sqrt{65})/2\}=\{1.5311,-6.5311\}$ — precisely the srg eigenvalue formula.
The multiplicities would be $f=44.31$, $g=12.69$, not integers, so no such graph exists. This
re-derives, in two lines and without the standard srg machinery, the fact that the cap-7 world
cannot be "flat at 5": some codegree must be $\ge 6$. (The ledger's $L4$ gives the stronger
$\max q\ge 7$.)

## 3. The bi-Cayley ($Z_{29}$-invariant two-layer) family: an explicit tension

Let $V=Z_{29}\times\{0,1\}$ and let $G$ be invariant under $x\mapsto x+c$ on both layers. Then
$G$ is described by symmetric sets $A_0,A_1\subseteq Z_{29}\setminus\{0\}$ (within-layer
differences) and an arbitrary $B\subseteq Z_{29}$ (cross differences $y-x$), with degrees
$|A_0|+|B|=|A_1|+|B|=15$, so $a:=|A_0|=|A_1|=15-b$, $b:=|B|$ odd.

**Proposition 3.** With the notation above:
(i) $G$ is triangle-free iff $(A_i+A_i)\cap A_i=\emptyset$ for $i=0,1$ and $A_0\cap(B-B)
=A_1\cap(B-B)=\emptyset$.
(ii) The within-layer codegree at difference $t$ is $\mu_{A_i}(t)+\mu_B(t)$, where
$\mu_S(t)=|S\cap(S+t)|$; the cross codegree at $t=y-x\notin B$ is
$|A_0\cap(A_1+t)|+\mu_B(t)$. All codegrees must be $\le 7$.
(iii) Consequently $|B-B|\le 29-a$, while $\sum_{t\ne 0}\mu_B(t)=b(b-1)$ is supported on
$(B-B)\setminus\{0\}$, so
$$\max_{t}\ \mu_B(t)\ \ge\ \frac{b(b-1)}{13+b}.$$
For $b=13$ ($a=2$) the right side is $6$: the cross set has to be almost a difference set.
But a large difference set *fills up* $B-B$: for instance $QR(29)$ is a $(29,14,6)$ difference
set, so $B-B=Z_{29}$ as soon as $B$ contains all but two points of $QR(29)\cup\{0\}$, and then no
admissible $A$ exists at all ($|A|\ge 2$ needs two points outside $B-B$). Random $B$ instead has
$\max\mu_B\approx 9$–$10$, which already breaks the cap. This is the quantitative form of the
observed failure of the family (see §4): the cap needs $\mu_B$ flat (difference-set-like), while
triangle-freeness needs $B-B$ small (progression-like), and the two demands are incompatible at
$b=11,13$.

Script: `z29b.py` (random search over the family, all invariants checked from the built graph).

## 4. Documented failures (do not repeat these)

**Status of this section: no inference is drawn from any of it.** Items 2-4 are *negative
computational runs only* (no UNSAT proof, no exhaustive coverage, no certified bound). They are
recorded so that the same time is not spent twice; they carry **no** mathematical weight beyond
"these methods did not succeed within these budgets", and in particular none of them is used
anywhere in this report as evidence for or against the existence of a cap-7 red graph.
Items 1 and 5 are exhaustive/sampled *censuses with recomputed invariants*, and only item 1 is
used as an input (Theorem 1 is exhaustive and does not depend on any solver run).

1. **Dual / extremal check.** Every graph in the following families violates the cap; all were
   checked from the built adjacency matrix, not from the formulas:
   - $Z_{58}$ circulants: 5042 graphs, $\max q\in\{8,\dots,14\}$ (Theorem 1).
   - $D_{29}$-Cayley graphs (vertex-transitive, $|A|=a$, $|F|=15-2a$): 30 random feasible
     instances, $\max q\in\{9,\dots,12\}$, all with $\lambda_{\min}\le -9.9$, so Lemma 2's
     window $[-13.7,6.7]$ is far from being met by symmetry-rich graphs.
   - bi-Cayley $Z_{29}$-invariant graphs: ~450 built, $\max q\in\{10,\dots,14\}$.
2. **ILP (HiGHS, scipy).** Formulation: $x_{uv}\in\{0,1\}$, degree exactly 15, all
   $\binom{58}{3}$ triangle inequalities, and for each pair $z_{uvw}=\min(x_{uw},x_{vw})$ with
   $\sum_w z_{uvw}\le 7$ ($68{,}208$ continuous $z$, $237k$ rows). With $R(0)=\{1,\dots,15\}$
   fixed by symmetry: **no feasible point found in 240 s** (0 B&B nodes explored; the LP bound is
   useless). Script `milp.py`. Note: a first version without the linking row $z\ge x_{uw}+x_{vw}-1$
   produced a spurious "feasible" answer in 0.4 s — a trap worth recording.
3. **SAT (pure cap-7 existence, no $\alpha$ condition).** CNF: 1653 edge variables, degree
   equations, all triangles, and per-pair sequential-counter cardinality $\le 7$ over the 56
   linking variables: 733,020 vars / 1,655,641 clauses (`satbuild.py`, `cap7.cnf`). Kissat 4.0.4,
   CaDiCaL 1.9.5, Glucose 4 and MergeSat 3 each ran 800 s without deciding (`runsat.py`).
   So the *existence* of a cap-7 red graph is not settled by current CDCL on this encoding, in
   either direction.
4. **Local search from the project's own $\alpha=16$ graph** (`graph.json` of
   `K58_14b_global_red_certificate.zip`: 15-regular, triangle-free, $\alpha=16$, verified here).
   Its non-edge codegree histogram is
   $$q=0..12:\quad 13,\ 92,\ 178,\ 168,\ 130,\ 143,\ 132,\ 108,\ 82,\ 76,\ 55,\ 27,\ 14,$$
   so 254 pairs violate $q\le 7$ and the excess is $\sum(q-7)^+=577$. There are only **156**
   triangle-free-preserving 2-switches in the whole graph (a 2-switch $ab,cd\mapsto ac,bd$ needs
   $N(a)\cap N(c)\subseteq\{b,d\}$ and $N(b)\cap N(d)\subseteq\{a,c\}$, which is rare), and greedy
   descent on $\sum(q-7)^{2}$ from 1663 stalls at 1449 with 245 violations (scripts `ls2.py`,
   `anneal.py`). Conclusion: the $\alpha=16$ region and the cap-7 region are separated by far more
   than local rewiring; a countermodel, if it exists, is not reachable from the known $\alpha=16$
   graph.

## 5. What would settle the question, and the recommended next step

- **Falsification** needs one explicit graph: 58 vertices, 15-regular, triangle-free,
  $\max q\le 7$, $\alpha\le 16$. Any such graph refutes the red-only route outright (handoff §6.1,
  direction 1, direction 5). Cheap certificates once found: degree/regularity, triangle count 0,
  codegree maximum, and an exact $\alpha$ (include/delete recurrence or ILP, as in
  `graphlib.py::alpha_ilp`).
- My searches produced no countermodel, but **that is not evidence of non-existence**: the
  non-exhaustive families and the solver runs of §4 are recorded as method failures, not as
  results, and no inference is drawn from them. The one structural statement that does explain
  *why* every algebraic family tried so far dies is Lemma 2 together with Proposition 3: the cap
  forces near-difference-set regularity in every layer of every algebraic model, and
  near-difference-set regularity is what makes such a model vertex-transitive-ish — where
  Theorem 1 and the samples then kill it. That is a heuristic, stated as such.
- **A concrete target for the proof side** (direction 1): use Lemma 2's window
  $[-13.71,6.71]$ together with the trace identities
  $\sum_{i\ge2}\lambda_i=-15$, $\sum_{i\ge2}\lambda_i^2=645$ and the cap-7 "deficit matrix"
  $C'=7(J-I-A)-C\ge0$ (row sums 84) as a *flag-algebra/spectral* cut: any argument that needs
  $\lambda_2\ge 7$ to build a large independent set is now excluded, and conversely a bound of the
  form $\alpha\ge 17$ from $\lambda_2\le 6.71$ would finish cap 7 outright.

## Files
- `enum_circ.py`, `sumfree_circ.json` — Theorem 1 (exhaustive circulant census).
- `spectral_check.py` — Lemma 2 verification on all 5042 circulants and on the $\alpha=16$ graph.
- `z29b.py`, `z29.py` — bi-Cayley / $Z_{29}$-invariant search, Proposition 3, $\alpha$ via ILP.
- `d29.py` — $D_{29}$-Cayley sampler (max $q$, $\lambda_{\min}$, Hall-type data).
- `milp.py` — HiGHS formulation (§4.2).
- `satbuild.py`, `cap7.cnf`, `runsat.py` — SAT formulation (§4.3).
- `ls2.py`, `anneal.py`, `graphlib.py` — local search, triangle-free 2-switch enumeration, exact
  $\alpha$; `cert/graph.json` is the project's certified $\alpha=16$ graph (copied from the
  attachment for reference; the attachment itself is unchanged).

## 6. Audit note for direction 5 (registered by m6)

The registered claim of direction 5, "$A^2\le 7J-7A+8I$ entrywise, hence every nontrivial
eigenvalue lies in $[-8,1]$", contains an invalid step: an entrywise non-negative symmetric
matrix with constant row sums is *not* PSD, so the entrywise inequality cannot be turned into a
quadratic-form (eigenvalue) inequality. The step really needs the Perron–Frobenius row-sum bound,
which gives Lemma 2 above and $\lambda_2\le 6.7093$, not $1$. That the weaker bound is not merely
an artefact of the proof is shown by a real counterexample to the *method*: the Gewirtz graph
$srg(56,10,0,2)$ is triangle-free, 10-regular, has **all** codegrees equal to 2, and has
$\lambda_2=2>1$; the Clebsch graph $srg(16,5,0,2)$ (all codegrees 2) has $\lambda_2=1$ exactly.
Lemma 2 is sharp on both ($R=0$, and the window equals $\{r,s\}$ exactly), so it is the correct
sharp form of the "cap forces spectral gap" statement. Nothing in the cap-7 case should be built
on $\lambda_2\le1$.
