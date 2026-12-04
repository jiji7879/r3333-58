# Four-colour pair-matrix calculus for the uniform K58 branch

**Scope.** Let the edges of $K_{58}$ be coloured with colours $0,1,2$ (nonred) and $3$ (red), with no
monochromatic triangle, and with

$$d_3(x)=15,\qquad d_0(x)=d_1(x)=d_2(x)=14\quad\text{for every vertex }x, \tag{UB}$$

which is the "uniform / perfect-balance" branch of the project. Write $R(x)=N_3(x)$ and
$q(x,y)=|R(x)\cap R(y)|$. The **cap-7 hypothesis** is

$$q(x,y)\le 7\quad\text{for all }x\ne y. \tag{C7}$$

Inputs taken from the project and not reproved here: $R(3,3)=6$, and (where stated) **F2**, that the
induced $3$-colouring of $K_{15}$ on $R(x)$ is $U15$ or $T15$. Everything below is about the
$4\times4$ pair matrices $M(x,y)[i][j]=\bigl|N_i(x)\cap N_j(y)\bigr|$ (row $=$ colour at $x$,
column $=$ colour at $y$) and exact double counting.

Main results: Lemmas 2–4 and Theorems 5–6. **None of them refutes cap-7.** §6 states exactly what
they do and do not give; §7 records why the first-order four-colour calculus cannot refute the
branch, which is a useful negative for planning, and isolates the second-order question that has to
be settled instead.

---

## 1. The cell lemma

**Lemma 1 (cell).** Let $x\ne y$ and let $i\ne j$ be colours. Then
$\bigl|N_i(x)\cap N_j(y)\bigr|\le 5$.

*Proof.* For $z,w\in S=N_i(x)\cap N_j(y)$ the edge $zw$ is not colour $i$ (else $xzw$ is a
monochromatic $i$-triangle) and not colour $j$ (else $yzw$ is one). As $i\ne j$, all edges inside
$S$ carry only the two remaining colours and $S$ contains no monochromatic triangle, so
$|S|\le R(3,3)-1=5$. $\square$

This is F5 of the handoff, recorded for reference. Its consequence for row and column sums is the
engine of everything below: for a pair $xy$ of colour $k$, row $k$ of $M(x,y)$ sums to $d_k-1$
(because $y\in N_k(x)$) and the off-diagonal cells in that row are all $\le 5$. Hence
$$14=\sum_{t\neq 3}M(x,y)[3][t]\le 15 \quad(xy\text{ red}),\qquad
13=\sum_{t\neq k}M(x,y)[k][t]\le 15\quad(xy\text{ of nonred colour }k),$$
with the diagonal cell of that row equal to $0$ in both cases (a common $k$-neighbour would close a
$k$-triangle). The two slacks, $1$ and $2$, are what make the branch consistent; see §7.

## 2. Red pairs: the $(5,5,4)$ trichotomy

**Lemma 2.** Let $xy$ be a **red** pair and put $a_j=\bigl|R(x)\cap N_j(y)\bigr|$ for
$j\in\{0,1,2\}$. Then
$$a_0+a_1+a_2=14,\qquad 4\le a_j\le 5,\qquad \{a_0,a_1,a_2\}=\{4,5,5\}.$$

*Proof.* Since $xy$ is red, $y\in R(x)$ and no vertex of $R(x)\setminus\{y\}$ is red-adjacent to
$y$ (that would be a red triangle). So the $14$ vertices of $R(x)\setminus\{y\}$ fall into the three
classes $R(x)\cap N_j(y)$, $j=0,1,2$, which therefore sum to $14$. Each is $\le 5$ by Lemma 1.
Three integers $\le 5$ summing to $14$ are a permutation of $(4,5,5)$: two $4$'s give at most $12$,
three $5$'s give $15$. $\square$

**Lemma 3 (template refinement).** Assume F2 at the vertex $x$, and fix a nonred colour $j$. Then
$$\#\{y\in R(x):a_j(x,y)=4\}=5,\qquad \#\{y\in R(x):a_j(x,y)=5\}=10 .$$

*Proof.* $a_j(x,y)$ is precisely the colour-$j$ degree of $y$ inside the $3$-coloured $K_{15}$ on
$R(x)$. Both templates come from the $K_{16}$ colouring given by
$\mathrm{RULE}=(0,0,1,1,2,2,2,1,0,2,0,1,0,1,2,0)$ on $i\oplus j$, in which every vertex is
$5$-regular in every colour ($40$ edges per colour); deleting a vertex $v$ lowers the colour-$j$
degree of $y$ by $[c(yv)=j]$. So the colour-$j$ class of the $K_{15}$ has degrees $(4^5,5^{10})$,
the five $4$'s being the colour-$j$ neighbours of $v$. $\square$

Both templates are checked in `verify_cells.py` §1: $35$ edges per colour, every vertex with
profile $(4,5,5)$, exactly five vertices of degree $4$ in each colour. So: every red edge is
$(4,5,5)$-typed at each end, and each vertex has exactly five red neighbours of each defect colour
(the defect colour of $y$ at $x$ is the unique $j$ with $a_j(x,y)=4$).

## 3. Nonred pairs: the internal profile $(5,5,3)/(5,4,4)$

**Lemma 4.** Let $j$ be nonred, $x$ a vertex, $z\in N_j(x)$. Then the degrees of $z$ into the
$14$-set $N_j(x)$, in the three colours other than $j$, are each $\le 5$ and sum to $13$; hence they
are a permutation of $(5,5,3)$ or of $(5,4,4)$. Equivalently: for a pair $xy$ of colour $j$, the
three cells $\bigl|N_j(x)\cap N_i(y)\bigr|$, $i\ne j$, are a permutation of $(5,5,3)$ or $(5,4,4)$,
and in particular each lies in $\{3,4,5\}$.

*Proof.* $N_j(x)$ is $j$-independent (two $j$-neighbours of $x$ joined in colour $j$ close a
$j$-triangle), so each of the $13$ vertices of $N_j(x)\setminus\{z\}$ is joined to $z$ in one of the
other three colours; the three degrees sum to $13$ and each is a cell, hence $\le 5$ by Lemma 1.
As $\sum_c(5-d_c)=15-13=2$ with each $5-d_c\in\{0,1,2\}$, the profile is $(5,5,3)$ or $(5,4,4)$.
$\square$

Note the asymmetry this creates with Lemma 2: a nonred pair has all three "other-colour" cells of its
colour row in $[3,5]$, whereas a seven-pair's red row sums to only $15-7=8$ over three cells $\le 5$,
so one of those cells may be $0$.

## 4. Exact global identities

Let $\tau(a,a;b)$ be the number of triangles of $K_{58}$ with edge colours $a,a,b$ ($a\ne b$; the
apex carries the two $a$-edges), and put
$$V:=\tau(j,j;3),\qquad A:=\tau(j,j;j')\ (j\ne j'\text{ nonred}),\qquad
\rho:=\#\{\text{rainbow triangles}\}.$$
Colour symmetry in the three nonred colours makes $V$ independent of $j$ and $A$ independent of the
ordered pair $(j,j')$ (a transposition $j\leftrightarrow j'$ preserves (UB) and exchanges the two
types).

**Theorem 5.** Assume (UB) and F2. Then
$$\tau(3,3;j)=2030\ \ (j\text{ nonred}),\qquad V+2A=5278,\qquad \rho=8932 .$$

*Proof.* $\tau(3,3;j)=\sum_y\#\{j\text{-edges inside }R(y)\}=58\cdot 35=2030$, since every colour
class of $U15$ and of $T15$ has exactly $35$ edges. Next, $N_j(y)$ is $j$-independent, so each of
its $\binom{14}{2}=91$ internal pairs has colour $3$ (contributing to $V$ with apex $y$), or colour
$j'$, or colour $j''$ (contributing to $A$); hence $V+2A=\sum_y 91=5278$. Finally every triangle of
$K_{58}$ is non-monochromatic, so
$$\tbinom{58}{3}=30856=3\cdot 2030+3V+6A+\rho,$$
and substituting $6A=3(5278-V)$ gives $30856=6090+15834+\rho$, i.e. $\rho=8932$. $\square$

**Theorem 6 (bounds on the red codegree mass over red pairs).** For each nonred colour $j$,
$$1218\ \le\ V=\sum_{\{u,z\}\ \text{red}}\bigl|N_j(u)\cap N_j(z)\bigr|\ \le\ 2030 .$$

*Proof.* Lower bound. For an ordered pair $(u,x)$ with $c(ux)=j$, Lemma 4 (applied at $x$) gives
$\bigl|N_j(x)\cap R(u)\bigr|\in\{3,4,5\}$. Re-indexing,
$$\sum_{(u,x)\text{ ordered }j\text{-pairs}}\bigl|N_j(x)\cap R(u)\bigr|
=\#\{(u,x,z):c(ux)=c(xz)=j,\ c(uz)=3\}=2V,$$
because for a red pair $\{u,z\}$ the vertices $x$ that are $j$-adjacent to both are counted twice.
There are $2\cdot 406=812$ ordered $j$-pairs, so $2436\le 2V\le 4060$.

Upper bound. $V=\sum_y e_3\bigl(N_j(y)\bigr)$, where $e_3$ counts the red edges inside the $14$-set
$N_j(y)$: indeed each pair $(y,\{x,z\})$ with $x,z\in N_j(y)$ red-adjacent corresponds to the red
pair $\{x,z\}$ and the common $j$-neighbour $y$. Every vertex of $N_j(y)$ has red degree $\le 5$
inside $N_j(y)$ by Lemma 1, so $e_3\bigl(N_j(y)\bigr)\le 14\cdot 5/2=35$ and $V\le 58\cdot 35=2030$.
$\square$

Numerically $1218\le V\le 2030$, hence $1624\le A=(5278-V)/2\le 2030$ and
$\sum_{\{u,z\}\text{red}}(q_0+q_1+q_2)=3V\le 6090$, i.e. **the red codegree mass carried by red
pairs is at most one third of the $6090$ carried by nonred pairs** (F1). Both bounds are attained by
the extreme profiles of Lemma 4: all defects in the red colour gives $V=1218$, no defect gives
$V=2030$.

## 5. Verified data

`verify_cells.py` (standard library only, about $6$ s) checks:

1. $U15$ and $T15$ are good; each colour class has $35$ edges and vertex profile $(4,5,5)$, with
   exactly five vertices of degree $4$ per colour;
2. the $K_{16}$ RULE colouring is good, $40$ edges per colour, every vertex $5$-regular;
3. the cell lemma on **all** $78\,354$ good $4$-colourings of $K_5$ and on randomly generated good
   $4$-colourings of $K_{16}$ and $K_{22}$;
4. the arithmetic of Theorems 5–6: $2030$, $5278$, $8932$, $2436\le 2V\le 4060$.

## 6. What is and is not claimed

* Lemmas 1, 2, 4 and the bounds of Theorem 6 use only (UB) and $R(3,3)=6$ (no template, no cap-7).
* Lemma 3 and Theorem 5 use F2 as well. Theorem 6's lower bound uses no cap; the upper bound does
  not use cap-7 either. Cap-7 is *not* needed for anything in this note; with cap $c$ the same
  proofs give $V=\sum_y e_3(N_j(y))\le 58\cdot 14c/2$ and $2V\ge 812\cdot(13-2(c-1))$.
* No contradiction is derived, and no claim in the handoff (C7b, C7c, C7d, C8, C9) is used or
  audited here.

## 7. Why first-order four-colour counting cannot refute the branch

**Proposition 7 (consistency of the aggregates).** The exact global cell sums of (UB) are
$$\sum_{x\ne y}M(x,y)[i][j]=58\,d_id_j\ (i\ne j),\qquad
\sum_{x\ne y}M(x,y)[i][i]=58\,d_i(d_i-1),$$
namely $11368$ (two nonred colours), $12180$ (red with a nonred colour), $10556$ (a nonred
diagonal) and $12180$ (the red diagonal). These are consistent with every local bound used above:
cross cells are $\le 5$ and $3306\cdot 5=16530$ exceeds both cross sums; a nonred diagonal cell is
$0$ on pairs of its own colour and at most $R(3,3,3)-1=16$ otherwise, and $2494\cdot 16$ exceeds
$10556$. Every single pair matrix is realisable on its own, so no linear combination of cell bounds
with these sums can contradict (UB).

The point of Proposition 7 is negative and useful: the two slacks of §1 ($15-14=1$ for a red row,
$15-13=2$ for a nonred row) absorb all first-order information, which is consistent with the
project's finding that its cap-7 count LPs (C3–C6) are feasible. A four-colour refutation of cap-7
therefore has to use **second-order or template rigidity**, of which this note isolates three
candidates:

* Lemma 3: the defect colour of a red edge is a *5-regular* structure at each vertex, i.e. six
  five-element sets of red edges at every vertex, not an average;
* Lemma 4: the defect $2$ of the internal profile is a per-vertex identity, not an average;
* the two genuinely non-linear inputs of the project: no red $K_{4,4}$, and at most $4$ common red
  neighbours for a red-independent triple (C1/C2).

**Conjecture 8 (defect symmetry — labelled conjectural).** For every red edge $xy$ the defect
colours at the two ends agree: the unique $j$ with $\bigl|R(x)\cap N_j(y)\bigr|=4$ equals the unique
$j$ with $\bigl|R(y)\cap N_j(x)\bigr|=4$. Nothing in (UB) or cap-7 proves or disproves this: the two
cells are genuinely different quantities (row $3$, column $j$ versus row $j$, column $3$), and the
only coupling available is the global one $\Sigma_j\bigl(M[3][j]+M[j][3]\bigr)=28$ per red pair,
which holds for any assignment of defect types. Conjecture 8 is *not* a consequence of the cell
calculus, and it is not weakened by any count in this note; it is recorded as the sharpest
four-colour-only structural statement this calculus isolates. (A proof would make the defect colour a
function on red edges that is constant along the seven-pair edges at $u$, which the $(5,5,4)$ splits
at $u$ and at $v$ then constrain jointly; without it the calculus is saturated, by Proposition 7.)
