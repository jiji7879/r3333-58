# The site lemma: an exact codegree trade-off for the cap-7 world

**Author:** m1, swarm `smx9keh5x` (direction d6: analytic diamond / K4−e re-rooting).
**Status:** every statement below is proved by hand in this file; the integer
arithmetic is replayed exactly by `verify_site_lemma.py`; the counting
identities (I1)–(I3) are machine-checked on explicit triangle-free 15-regular
graphs (21,924 and 25,230 triples respectively).
**Red-only:** no template (U15/T15) input, no colour-class input, and no use of
C7b or C7d. C1/C2 are re-derived here (they are not assumed).

---

## 0. Setting and notation

*Cap-7 world* (the uniform branch of the K58 project): a 4-edge-colouring of
$K_{58}$ with no monochromatic triangle, **red degree 15** at every vertex,
degree 14 in each of the three nonred colours, and every red codegree
$$q(x,y) := |R(x)\cap R(y)| \le 7 \qquad (x\ne y).$$
$G$ is the red graph; it is triangle-free and 15-regular. (For a red pair
$q=0$: a common red neighbour would close a red triangle.)

Fix a **seven-pair**: a pair $u,v$ with $q(u,v)=7$. Put
$$H = R(u)\cap R(v)\ (|H|=7,\ \text{the \emph{marks}}),\quad
U = R(u)\setminus H,\ W = R(v)\setminus H\ (|U|=|W|=8,\ \text{the \emph{arms}}),$$
$$P = V\setminus(\{u,v\}\cup R(u)\cup R(v))\quad (|P| = 58-2-23 = 33,\ \text{the \emph{sites}}).$$
For a mark $m\in H$: $m$ is red to $u$ and to $v$; no red neighbour of $m$
other than $u,v$ lies in $R(u)\cup R(v)$ (that would close a red triangle with
$u$ or $v$), so
$$R(m)=\{u,v\}\cup (R(m)\cap P),\qquad |R(m)\cap P|=13 .$$
For a site $x\in P$ put $r(x)=|R(x)\cap H|$. Summing the last display over the
seven marks,

$$\sum_{x\in P} r(x) \;=\; 7\cdot 13 \;=\; 91. \tag{0.1}$$

Two elementary facts used repeatedly.

* (T) **triangle-freeness**: if $s$ is red to $z$ then no red neighbour of $s$
  is red to $z$ (else a red triangle).
* (K) **no red $K_{4,4}$** (this is C2; proof in §6.1). Consequence: four pairwise
  non-adjacent vertices have at most three common red neighbours.

---

## 1. The site lemma (main theorem)

> **Theorem (site identities).** Let $u,v$ be a seven-pair, let
> $x\in P$, put $S=R(x)\cap H$ and $h=|S|$, and let
> $$N=\{\,y\notin\{u,v,x\}\;:\; y \text{ is red to none of } u,v,x\,\},\qquad
> a_y=|R(y)\cap S|\ (y\in N).$$
> Then
>
> **(I1)** $\displaystyle \sum_{y\in N} a_y = 12h$;
>
> **(I2)** $\displaystyle \sum_{y\in N}\binom{a_y}{2}
> \;=\;\sum_{\{s,s'\}\subseteq S}\bigl(q(s,s')-3\bigr)$;
>
> **(I3)** $\displaystyle |N| = 17 + q(u,x)+q(v,x)-h$;
>
> **(I4)** $\displaystyle f\bigl(|N|,\,12h\bigr)\ \le\
> \sum_{\{s,s'\}\subseteq S}\bigl(q(s,s')-3\bigr)$, where
> $$f(n,m)=\min\Bigl\{\textstyle\sum_{i=1}^{n}\binom{a_i}{2}\;:\;a_i\in\mathbb Z_{\ge0},\ \sum_i a_i=m\Bigr\}.$$

**Proof.**
(I1) Let $s\in S$. Then $s$ is red to $u$, to $v$ and to $x$. By (T) no red
neighbour of $s$ other than $u,v,x$ is red to $u$, to $v$, or to $x$; hence
$R(s)\setminus\{u,v,x\}\subseteq N$, and conversely $N\cap R(s)$ is contained
there. As $s$ has red degree 15, $|R(s)\cap N| = 15-3 = 12$. Summing over the
$h$ elements of $S$ counts each $y\in N$ exactly $a_y$ times.

(I2) The left side counts the pairs $(\{s,s'\},y)$ with $s\ne s'\in S$,
$y\in N$ and $y$ red to both $s$ and $s'$. For such a pair, every common red
neighbour $y$ of $s,s'$ with $y\notin\{u,v,x\}$ is not red to $u$ (else
$s,u,y$ is a red triangle, since $s$ is red to $u$ and to $y$), and likewise
for $v$ and $x$; so $y\in N$ and
$$R(s)\cap R(s')=\{u,v,x\}\ \dot\cup\ \bigl(N\cap R(s)\cap R(s')\bigr).$$
Hence $|N\cap R(s)\cap R(s')|=q(s,s')-3$; summing over the
$\binom h2$ pairs proves (I2).

(I3) None of $u,v,x$ lies in $R(u)\cup R(v)\cup R(x)$ ( $u\notin R(u)$, and
$u$ is not red to $v$ or to $x\in P$; likewise $v$; and $x\notin R(u)\cup R(v)$
as $x\in P$). So
$$|N| = 58-3-\bigl|R(u)\cup R(v)\cup R(x)\bigr|,$$
and by inclusion–exclusion
$$\bigl|R(u)\cup R(v)\cup R(x)\bigr| = 45-\bigl(7+q(u,x)+q(v,x)\bigr)+h .$$
Subtracting gives (I3). $\blacksquare$

(I4) is the elementary convexity fact that $\sum\binom{a_i}{2}$ is minimised,
for fixed $n=\#\{a_i\}$ and $m=\sum a_i$, by distributing the $a_i$ as evenly
as possible; the formula is
$f(n,m)=(n-\rho)\binom{\lfloor m/n\rfloor}{2}+\rho\binom{\lfloor m/n\rfloor+1}{2}$,
$\rho=m\bmod n$. $\blacksquare$

*Reading of (I2):* the left side is carried by the $n=17+q(u,x)+q(v,x)-h$
vertices outside the three centres, the right side by the $\binom h2$ pairwise
codegrees of the marks. That is the trade-off the cap now bites.

---

## 2. Corollary A — the triple bound, re-derived

With $q\le 7$ we have $q(u,x)\le 7$, $q(v,x)\le 7$, so $|N|\le 31-h$, and
$q(s,s')\le 7$ gives $\sum_{\{s,s'\}}(q-3)\le 4\binom h2$. So (I4) forces
$$f(31-h,\,12h)\ \le\ 4\binom h2 .$$
The exact values are $f(26,60)=42>40$, $f(25,72)=69>60$, $f(24,84)=108>84$; and
$h=8$ is impossible outright because $h\le q(u,x)\le7$. Hence

$$h=|R(x)\cap H|\le 4 \quad\text{for every seven-pair }(u,v)\text{ and every site } x. \tag{2.1}$$

This is C1 (red-independent triple $\{u,v,x\}$ has at most 4 common red
neighbours), obtained here as the $h\ge5$ failure of the same inequality that
gives the sharp results below.

**Corollary A'.** At least $13$ of the $33$ sites are red to three or four
marks. Indeed with $r(x)\le4$ and $\sum_{x\in P}r(x)=91$ (equation (0.1)),
counting at most $2$ for every site and the remaining $2$ for the sites with
$r\ge3$ gives $91\le 2\cdot 33+2n_{\ge3}$, i.e. $n_{\ge3}\ge 12.5$. Every one
of those sites carries the constraints of §3 ($h=4$) or §4 ($h=3$).

---

## 3. Corollary B — the $h=4$ trade-off (main new content)

Let $h=4$, i.e. $x$ is red to four marks $S=\{s_1,s_2,s_3,s_4\}\subseteq H$.
Put
$$\alpha = q(u,x)-4,\qquad \beta = q(v,x)-4,\qquad
D=\sum_{\{s,s'\}\subseteq S}\bigl(7-q(s,s')\bigr)\ \ge 0 .$$
(a mark pair shares $u$ and $v$, so $q\ge 2$; and $D\ge 0$ records how far the
four marks are from being pairwise seven-paired).

By (I3), $|N| = 21+\alpha+\beta$; by (I1), $\sum_N a_y = 48$; by (I2),
$\sum_N\binom{a_y}{2} = \sum_{\{s,s'\}}(q(s,s')-3) = \sum_{\{s,s'\}} q(s,s') - 18$,
and $\sum_{\{s,s'\}}q(s,s') = 42-D$ because there are six mark pairs and
$D=\sum(7-q)$. Hence $\sum_N\binom{a_y}{2} = 24-D$. Moreover
$h=4\le q(u,x)\le 7$ gives $\alpha,\beta\in\{0,1,2,3\}$, so $0\le\alpha+\beta\le6$.

(I4) then reads, with $n=21+\alpha+\beta$:

| $\alpha+\beta$ | 3 | 4 | 5 | 6 |
|---|---|---|---|---|
| $n$ | 24 | 25 | 26 | 27 |
| $f(n,48)$ | 24 | 23 | 22 | 21 |
| bound on $D$ | $D\le0$ | $D\le1$ | $D\le2$ | $D\le3$ |

and $\alpha+\beta\le 2$ gives $f\ge 27>24\ge 24-D$, which is impossible. Hence

$$\boxed{\;D+3\;\le\;\alpha+\beta\;\le\;6\;}\qquad\text{equivalently}\qquad
\sum_{\{s,s'\}\subseteq S}\bigl(7-q(s,s')\bigr)\;+\;11\;\le\;q(u,x)+q(v,x)\;\le\; 14. \tag{3.1}$$

**Consequences.**

1. $q(u,x)+q(v,x)\ge 11$ for every site red to four marks. (In particular at
   least one of $q(u,x),q(v,x)$ is $\ge 6$.)
2. $D\le 3$: **four marks with a common exterior site are nearly
   seven-paired** — the six pair codegrees have total deficit at most 3 from
   42.
3. *(diamond of C4)* If five of the six pairs in $S$ have $q=7$, then
   $D=7-q(c,d)$ for the sixth pair, so (3.1) gives
   $$7-q(c,d)\;\le\;\alpha+\beta-3\quad\Longleftrightarrow\quad
   q(c,d)\;\ge\;10-\alpha-\beta\;=\;18-q(u,x)-q(v,x),$$
   i.e. $\;q(c,d)+q(u,x)+q(v,x)\ge 18$. In particular:
   **if a diamond's free diagonal has $q(c,d)\le 3$, the four marks have no
   common exterior site at all**; and if $\alpha+\beta=3$ then $q(c,d)=7$
   exactly (the four marks are pairwise seven-paired).

   Solving §3 for the diamond gives this coupling between the free diagonal
   and the two centre codegrees (use $\alpha+\beta\ge D+3$ and
   $\alpha,\beta\le3$):

   | $q(c,d)$ | 4 | 5 | 6 | 7 |
   |---|---|---|---|---|
   | $D=7-q(c,d)$ | 3 | 2 | 1 | 0 |
   | forced $\alpha+\beta\ \ge$ | 6 | 5 | 4 | 3 |
   | forced $q(u,x)+q(v,x)\ \ge$ | 14 | 13 | 12 | 11 |

   So a diamond whose free diagonal has $q(c,d)=4$ forces **both** centre pairs
   of any common exterior site to be seven-pairs. Each row is met with equality
   in (I4) (checked in `verify_site_lemma.py` A8), so at the boundary the $a_y$
   are as uniform as possible and the structure is the rigid one of §5.
4. The only way to have $D=0$ (four marks pairwise seven-paired) with the
   smallest possible centre codegrees is $\alpha+\beta=3$, which is the rigid
   case of §5.
5. *(operational form)* Since $R(u)=H\ \dot\cup\ U$ and $x\notin R(u)$, we have
   $q(u,x)=h+|R(x)\cap U|$, so
   $$\alpha=|R(x)\cap U|,\qquad \beta=|R(x)\cap W| .$$
   Thus (3.1) reads: a site red to four marks sends at least three red edges
   into the two arms, and
   $\sum_{\{s,s'\}}(7-q(s,s'))\le |R(x)\cap U|+|R(x)\cap W|-3$.
6. *(one site per mark 4-set)* For each 4-subset $S\subseteq H$ there is **at
   most one** site $x$ with $R(x)\cap H\supseteq S$. Indeed two such sites
   $x,x'$ together with $u,v$ would be four common red neighbours of the
   pairwise non-adjacent 4-set $S$, i.e. a red $K_{4,4}$, excluded by (K).
   (So a seven-pair carries at most $\binom74=35$ sites with $h=4$, and each
   such site is pinned by its mark 4-set.)
7. *(general codegree)* The proof of §1 never uses $q(u,v)=7$ except in (I3).
   For a pair with $q(u,v)=a$ one gets
   $|N| = 10+a+q(u,x)+q(v,x)-h$; at $h=4$, (I4) then requires
   $a+q(u,x)+q(v,x)\ \ge\ 18$, which for $a=7$ is Consequence 1. In particular
   a pair with $q(u,v)\le3$ has **no** site red to four of its common
   neighbours.

---

## 4. Corollary C — a site red to three marks (**corrected**)

> **Correction.** An earlier version of this file (and of the board post) inferred
> "$q(u,x)=q(v,x)=7$" here. That was an arithmetic misidentification:
> $|N|=20+\alpha+\beta$ and $\alpha+\beta\ge4$ give
> $q(u,x)+q(v,x)=6+(\alpha+\beta)\ge 10$, not $14$. The corrected statement is
> below; nothing else in this file used the wrong form, and the $h=4$
> conclusions of §3 and §5 are unaffected.

Let $h=3$, $S=\{s_1,s_2,s_3\}$. Then $\alpha=q(u,x)-3,\ \beta=q(v,x)-3 \in\{0,\dots,4\}$
(because $h\le q\le7$), $|N|=20+\alpha+\beta$, $\sum_N a_y=36$, and by (I2)
$$\sum_N\binom{a_y}{2}=\sum_{\{s,s'\}\subseteq S}\bigl(q(s,s')-3\bigr)
=\sum_{\{s,s'\}\subseteq S} q(s,s')-9 .$$
By (I4) with $s=\alpha+\beta$ and $n=20+s$,
$$f(20+s,36)\ \le\ \sum_{\{s,s'\}\subseteq S}q(s,s')-9 . \tag{4.1}$$
Since $\sum_{\{s,s'\}\subseteq S}q\le 3\cdot7=21$, the right side is at most
$12$, while $f(20,36)=16$, $f(21,36)=15$, $f(22,36)=14$, $f(23,36)=13$ all
exceed $12$. Hence

$$s=\alpha+\beta\ \ge\ 4,\qquad\text{i.e.}\qquad q(u,x)+q(v,x)\ \ge\ 10, \tag{4.2}$$

so **at least one of $q(u,x),q(v,x)$ is $\ge 5$** (as $\max(\alpha,\beta)\ge 2$
when $\alpha+\beta\ge4$). This is *not* a statement that both are seven-pairs.

Solving (4.1) exactly gives the coupling between the two centre codegrees and
the three mark codegrees ($s=\alpha+\beta$):

| $s$ | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|
| $|N|$ | 24 | 25 | 26 | 27 | 28 |
| $f(n,36)$ | 12 | 11 | 10 | 9 | 8 |
| forced $\sum_{\{s,s'\}\subseteq S}q\ \ge$ | **21** | 20 | 19 | 18 | 17 |

So in every case the three marks are nearly pairwise seven-paired
($\sum q\ge 17$ out of 21), and if both centre codegrees take the minimum
compatible value $\alpha+\beta=4$ — e.g. $q(u,x)=q(v,x)=5$ — then **all three
mark pairs must be seven-paired** ($\sum q=21$).

(For $h=2$ the inequality (I4) is vacuous — $f(19,24)=5\le 8$ is the worst
case — and for $h\le 1$ it is vacuous too, so only $h=3$ and $h=4$ carry
information.)

---

## 5. Corollary D — the rigid case $\alpha+\beta=3$ ($h=4$, $D=0$)

Suppose $h=4$, the four marks are pairwise seven-paired ($D=0$) and
$\alpha+\beta=3$. Then $|N|=24$, $\sum_N a_y=48$ and
$\sum_N\binom{a_y}{2}=24$. Since
$\sum_y(a_y-1)(a_y-2)=\sum_y a_y^2-3\sum_y a_y+2\cdot24=96-144+48=0$, every
$a_y\in\{1,2\}$; with $\sum_y a_y=48$ over 24 vertices, **every $y\in N$ is red
to exactly two of the four marks.** Consequently

* $N$ splits into six classes $T_{\{s,s'\}}=\{y\in N: R(y)\cap S=\{s,s'\}\}$,
  four vertices each, one per mark pair (and
  $|N\cap R(s)\cap R(s')|=q(s,s')-3=4$ matches);
* $P=\{x\}\ \dot\cup\ N\ \dot\cup\ (R(x)\cap P)$ with
  $|R(x)\cap P| = 15-4-3 = 8$, and every vertex of $R(x)\cap P$ is red to $x$
  and to **no** mark of $S$ (if $m\in S$ were red to such a $y$, then $x,m,y$
  would be a red triangle);
* hence $\bigl|\bigcup_{s\in S}A_s\bigr|=|\{x\}\cup N|=25$, where
  $A_s=R(s)\setminus\{u,v\}=\{x\}\cup(R(s)\cap N)$;
* the four marks have exactly the common red neighbours $u,v,x$: $u$ and $v$
  are common neighbours by definition and $x$ because $h=4$; a fourth common
  neighbour would give a red $K_{4,4}$ with the four marks, excluded by (K)
  (§6.1). So the exterior common site is unique.

---

## 6. Exact union formula, C7 and C7b (independent re-derivation)

### 6.1 Fact (K), self-contained

Suppose $X=\{x_1,\dots,x_4\}$, $Y=\{y_1,\dots,y_4\}$ span a red $K_{4,4}$. Then
$X$ and $Y$ are red-independent. For $x\in X$ put $O_x=R(x)\setminus Y$; then
$|O_x|=11$ and $O_x\cap(X\cup Y)=\emptyset$. Two distinct $x,x'\in X$ share all
of $Y$, so $|O_x\cap O_{x'}|\le q(x,x')-4\le 3$, and therefore
$$\Bigl|\bigcup_{x\in X}R(x)\Bigr|\ \ge\ |Y|+\Bigl|\bigcup_x O_x\Bigr|
\ \ge\ 4+(44-18)\ =\ 30,$$
and likewise for $Y$. A vertex $z$ in both unions would be red to some $x\in X$
and some $y\in Y$, and $xy$ is red, so $x,y,z$ would be a red triangle — hence
the two unions are disjoint and $58\ge 60$, a contradiction. $\blacksquare$

### 6.2 The union formula

Let $h=4$, $S$ the four marks, and $A_s=R(s)\setminus\{u,v\}$ as in C7. By §1,
$A_s=\{x\}\cup(R(s)\cap N)$ and $|R(s)\cap N|=12$, so

$$\Bigl|\bigcup_{s\in S}A_s\Bigr| \;=\; 1+|N|-z \;=\; 22+\alpha+\beta-z,
\qquad z=\#\{\,y\in N: a_y=0\,\}, \tag{6.1}$$
$$|R(x)\cap P| \;=\; 15-h-\alpha-\beta \;=\; 11-\alpha-\beta. \tag{6.2}$$

(6.2) is exactly the quantity C7 computes as $1+h+(7-q(u,x))+(7-q(v,x))$; the
two expressions agree identically (checked in `verify_site_lemma.py`, A7), so
C7's arithmetic is confirmed independently. C7's inequality
$|\bigcup A_s|\le 28$ reads here $22+\alpha+\beta-z\le 22+\alpha+\beta\le 28$,
i.e. it is implied by $\alpha+\beta\le 6$.

**What (6.1) says about C7b.** C7b's structural claim for $|\bigcup A_s|=28$
("all three centre pairs have $q=7$") is now a one-line consequence of (6.1):
$$22+\alpha+\beta-z=28\ \Longrightarrow\ \alpha+\beta=6,\ z=0\ \Longrightarrow\ q(u,x)=q(v,x)=7 .$$
Equality in C7's inequality forces both centre codegrees to be maximal.
Conversely $\alpha+\beta=6$ and $z=0$ give union 28, so the "$28$" case is
exactly the case "both centre pairs are seven-pairs and every $N$-vertex sees a
mark".

**What (6.1) says about the C7d census.** The counts admit smaller unions:
with $z=0$ the union is $22+\alpha+\beta$, i.e. $25,26,27,28$ for
$\alpha+\beta=3,4,5,6$, and the rigid case of §5 realises $25$ with all
compatibility conditions satisfied. So the statement in the kit's C7d entry
that *"every layout with a common site has union 28–31"* is **not** a
consequence of the red-only counts: a general proof of C7d has to exclude the
common-site cases with union $25$–$27$ as well, or show at the level of charts
that they cannot occur. (Unions $29$–$31$ are genuinely impossible: C7 and
(6.2) give $|\bigcup A_s|\le 22+\alpha+\beta\le 28$.)

---

## 7. Scope, and what is *not* proved

* The lemma is **red-only** and uses only: 15-regularity, triangle-freeness,
  $q\le7$, and the two-line fact that a red pair has $q=0$.
* It does **not** refute cap-7. It constrains the *common-exterior-site* case
  of the C7/C7b/C7d line: a common site of four marks forces those four marks
  to be nearly pairwise seven-paired ($D\le3$) and forces
  $q(u,x)+q(v,x)\ge11$; conversely, $D\ge4$ kills the common-site case
  outright.
* The rigid case $D=0,\ \alpha+\beta=3$ is internally consistent under every
  count in this note (and under the re-rooted seven-pair $(u,x)$ when
  $\alpha=3$): the counts alone do not exclude it. Excluding it needs template
  or chart information.
* **C7d ("no common exterior site") is not proved here.** What is proved is
  the reduction above plus the fact that the small-union cases $25$–$27$ are
  not excluded by counting, so they must be covered by any general C7d proof.

---

## 8. How to check this

```
python3 verify_site_lemma.py
```
* A1: the closed form for $f$ against brute force.
* A2: $f(31-h,12h)$ vs $4\binom h2$ for $h=1..7$ — fails exactly for $h\ge5$.
* A3: the $h=4$ table of §3 (the boxed inequality).
* A4: the $h=3$ table of §4.
* A5: the $h=2$ table.
* A6: uniqueness of the extremal distribution in the rigid case of §5.
* A7: the identity (6.2) vs C7's expression.
* B: (I1),(I2),(I3) and (I4) are checked on **every** triple $(u,v,x)$ with
  $h\ge1$ of explicit triangle-free graphs on 58 vertices — the kit's
  $\mathbb Z_{29}$ control graph (21,924 triples), a random triangle-free
  15-regular Cayley graph on $\mathbb Z_{58}$ (25,230 triples) and a random
  triangle-free 5-regular Cayley graph (106 triples, sampled). (I3) is checked
  in the exact form $|N| = 58-3-|R(u)\cup R(v)\cup R(x)|$, valid for *every*
  non-adjacent pair $(u,v)$, not only seven-pairs, so the general-codegree
  form of §3.7 is covered too. These graphs violate $q\le7$ (that is the
  point: the identities are graph-theoretic, not cap-dependent), so this is a
  real check of the double counting.
* C: global arithmetic of the seven-pair ($\sum_P r=91$, $\sum_{21}q\le147$,
  convexity bound $f(33,91)=83$ matching the handoff's "$\ge83$").

---

## 9. Corrections log

* **v2.** §4 previously concluded "$q(u,x)=q(v,x)=7$" from $\alpha+\beta\ge4$;
  that was an arithmetic slip ($6+4=10$, not $14$). The corrected statement is
  (4.2) plus the coupling table. The error was *weaker-direction* only: it
  never fed any other claim in this file, and none of the $h=4$ results (§3,
  §5, §6) use it. The board post was corrected accordingly.
* No other derivation in this file changed between v1 and v2.
