# Theorem C for K58: a self-contained proof

## Conclusion

**Theorem C is valid.** In fact, the argument below uses only
$n=58$, $m_i\in\{15,16\}$, the stated intersections with $Z_0$, and the
absence of monochromatic triangles.

Throughout, $V$ is the vertex set of $K_{58}$, colours form a four-element
set, and $\operatorname{col}(u,v)$ is the colour of the edge $uv$. Write

$$N_e(v)=\{w\in V\setminus\{v\}:\operatorname{col}(v,w)=e\},
\qquad d_e(v)=|N_e(v)|.$$

All neighbourhoods and intersections below are ordinary finite sets.

## 1. The two Ramsey bounds needed

We first prove the upper bounds used later, rather than leaving them as
unexamined citations.

**Two colours.** If at least six vertices have all their internal edges in
two fixed colours, then there is a monochromatic triangle. Indeed, choose a
vertex $v$ in a fixed six-vertex subset. At least three of its five incident
edges have one colour, say red; let $A$ be three such neighbours. A red edge
inside $A$ makes a red triangle with $v$. Otherwise the three edges of $A$
are all blue and make a blue triangle. Thus a set with no monochromatic
triangle and with internal edges in only two colours has size at most five.
This is the upper bound $R(3,3)\le 6$.

**Three colours.** Consequently, if at least 17 vertices have all their
internal edges in three fixed colours, there is a monochromatic triangle.
For choose $v$ in a 17-vertex subset. One colour occurs on at least
$\lceil16/3\rceil=6$ of its 16 incident edges. The neighbours joined to $v$
by that colour cannot have an internal edge of that colour. Six of them
would therefore have all internal edges in the other two colours,
contradicting the preceding paragraph. Hence a set with internal edges in
only three colours and no monochromatic triangle has size at most 16. This
is the upper bound $R(3,3,3)\le17$.

For every vertex $v$ and colour $e$, $N_e(v)$ has no internal edge of colour
$e$, since such an edge would make an $e$-coloured triangle with $v$. Its
internal edges therefore use the other three colours, so

$$d_e(v)\le16. \tag{1}$$

In particular $d_c(v)\le16$.

## 2. The supplied class bound, including all endpoints

Let $q,p$ be distinct vertices with $\operatorname{col}(q,p)\ne c$, and put
$d=\operatorname{col}(q,p)$. Thus $d\ne c$. Let $e,f$ be the two colours
other than $c,d$. We prove

$$d_d(q)\le11+|Z_p\setminus Z_q|,
\qquad Z_v:=N_c(v). \tag{2}$$

The vertex $p$ belongs to $N_d(q)$; handle it separately as the initial
$1$ in the bound. Partition $N_d(q)\setminus\{p\}$ according to
$\operatorname{col}(p,r)$. This colour cannot be $d$, since otherwise
$p,q,r$ would be a $d$-coloured triangle. It is therefore one of $c,e,f$.

* If $\operatorname{col}(p,r)=c$, then $r\in Z_p$. Also $r\ne q$ and
  $\operatorname{col}(q,r)=d\ne c$, so $r\notin Z_q$. Hence this part is a
  subset of $Z_p\setminus Z_q$.
* Fix $g\in\{e,f\}$ and consider
  $S_g=\{r\in N_d(q)\setminus\{p\}:\operatorname{col}(p,r)=g\}$.
  For distinct $r,s\in S_g$, the edge $rs$ cannot have colour $g$: that
  would make $p,r,s$ a $g$-coloured triangle. It also cannot have colour
  $d$: that would make $q,r,s$ a $d$-coloured triangle. Consequently every
  internal edge of $S_g$ lies in the two remaining colours, and the
  two-colour bound in Section 1 gives $|S_g|\le5$.

These three parts are disjoint and cover $N_d(q)\setminus\{p\}$. Adding
the excluded endpoint $p$ exactly once proves (2). No assumption that any
of these parts is nonempty, or that $p$ lies in any $Z_v$, is needed.

## 3. Overlap estimates for all required ordered pairs

For $i=1,2,3$, the hypotheses $m_i,m_0\le16$ and
$|Z_i\cap Z_0|\ge15$ give both one-sided estimates

$$|Z_i\setminus Z_0|
 =m_i-|Z_i\cap Z_0|\le16-15=1,$$

and

$$|Z_0\setminus Z_i|
 =m_0-|Z_i\cap Z_0|\le16-15=1. \tag{3}$$

Thus, if exactly one of $p,q$ is $x_0$ and the other is one of
$x_1,x_2,x_3$, then

$$|Z_p\setminus Z_q|\le1. \tag{4}$$

If $p,q$ are distinct among $x_1,x_2,x_3$, every element of
$Z_p\setminus Z_q$ lies either outside $Z_0$, hence in
$Z_p\setminus Z_0$, or inside $Z_0$, hence in $Z_0\setminus Z_q$.
Therefore

$$|Z_p\setminus Z_q|
 \le |Z_p\setminus Z_0|+|Z_0\setminus Z_q|\le2. \tag{5}$$

Equivalently, for distinct $i,j\in\{1,2,3\}$,
$|Z_i\cap Z_j|\ge|Z_i\cap Z_0|+|Z_j\cap Z_0|-m_0\ge14$,
which also yields $|Z_i\setminus Z_j|\le m_i-14\le2$. The ordered-pair
arguments in (4)--(5) avoid any ambiguity about which difference occurs in
(2).

For a vertex $v$ with $d_c(v)=m_v$, its three non-$c$ neighbourhood classes
partition the $57-m_v$ vertices outside $\{v\}\cup Z_v$. In the present
theorem this number is $57-m_v\ge41$.

## 4. Step 1: the three edges at $x_0$ have one colour

For $i=1,2,3$, put $d_i=\operatorname{col}(x_0,x_i)$. Since this edge is
not $c$, (2), with $q=x_0$ and $p=x_i$, together with (4) gives

$$d_{d_i}(x_0)\le11+1=12. \tag{6}$$

Suppose two of $d_1,d_2,d_3$ differ, say $d_i\ne d_j$. Let $g$ be the third
non-$c$ colour besides $d_i,d_j$. By (6), (1), and the partition into the
three non-$c$ colours,

$$41\le57-m_0
 =d_{d_i}(x_0)+d_{d_j}(x_0)+d_g(x_0)
 \le12+12+16=40,$$

a contradiction. Hence there is one colour $d\ne c$ such that

$$\operatorname{col}(x_0,x_i)=d\qquad(i=1,2,3). \tag{7}$$

Let $e,f$ be the two colours other than $c,d$. For distinct
$i,j\in\{1,2,3\}$, the edge $x_ix_j$ is not $c$ by hypothesis and is not
$d$, since otherwise (7) would make $x_0,x_i,x_j$ a $d$-coloured triangle.
Thus

$$\operatorname{col}(x_i,x_j)\in\{e,f\}. \tag{8}$$

## 5. Steps 2 and 3: equality of colours forces the final triangle

At $x_1$, (2), (4), and (7), applied to the ordered pair $q=x_1,p=x_0$,
give

$$d_d(x_1)\le12. \tag{9}$$

For $j=2,3$, write $a_j=\operatorname{col}(x_1,x_j)$. Applying (2) to
$q=x_1,p=x_j$ and using (5) gives

$$d_{a_j}(x_1)\le11+2=13\qquad(j=2,3). \tag{10}$$

By (8), both $a_j$ belong to $\{e,f\}$. If $a_2\ne a_3$, then $d,a_2,a_3$
are precisely the three non-$c$ colours. Hence (9)--(10) imply

$$41\le57-m_1=d_d(x_1)+d_{a_2}(x_1)+d_{a_3}(x_1)
 \le12+13+13=38,$$

a contradiction. Therefore $a_2=a_3$. Call their common colour $a$, so

$$\operatorname{col}(x_1,x_2)=\operatorname{col}(x_1,x_3)=a. \tag{11}$$

Now repeat the argument at $x_2$. The class of $x_0$ has colour $d$ and
size at most $12$ by (2) and (4). The classes of $x_1$ and $x_3$ have sizes
at most $13$ by (2) and (5). Their colours are
$a=\operatorname{col}(x_2,x_1)$ and
$b=\operatorname{col}(x_2,x_3)$, both in $\{e,f\}$ by (8) and (11). If
$b\ne a$, then $d,a,b$ are all three non-$c$ colours, so their degrees at
$x_2$ sum to $57-m_2\ge41$ but are at most $12+13+13=38$. Thus $b=a$.

Finally, (11) and $b=a$ say that all three edges
$x_1x_2$, $x_1x_3$, and $x_2x_3$ have colour $a$. This is a monochromatic
triangle, contrary to the colouring being good. The configuration is
therefore impossible. $\square$

## Audit notes

* The endpoint $p$ in (2) is counted once, and is not included in any
  passive class.
* A passive $p$-$r$ colour equal to $d$ is impossible; the $c$ class is
  exactly injectively included in $Z_p\setminus Z_q$; each of the other
  two classes avoids two colours and has at most five vertices.
* Steps 2 and 3 use the ordered differences in the correct direction:
  $|Z_0\setminus Z_1|\le1$ for the $d$-class at $x_1$, and similarly at
  $x_2$; the other differences are at most $2$ by (5).
* Degenerate or empty neighbourhood classes need no separate treatment:
  all degree bounds are upper bounds, and the partitions still hold.
* No stronger contradictory bound such as $12+13+16<41$ is used. The
  decisive second/third-step bound has all three non-$c$ classes bounded,
  giving $12+13+13=38<41$; the first-step bound is $12+12+16=40<41$.
