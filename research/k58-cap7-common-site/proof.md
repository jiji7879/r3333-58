# The common-exterior-site case is impossible under cap seven

## Setting

Let $G$ be triangle-free and 15-regular on 58 vertices, and suppose every nonedge
has red codegree at most seven. Write $R(z)$ for the red neighbourhood of $z$.
The conclusion below uses no template or colour information beyond these facts.

## Red $K_{4,4}$ is already impossible (C2 rechecked)

Suppose $S=\{s_1,\ldots,s_4\}$ and $T=\{t_1,\ldots,t_4\}$ induce a complete
bipartite red graph. There are no red edges within either side, since any such
edge together with a vertex of the other side would be a red triangle.

For each $s_i$, the set $R(s_i)\setminus T$ therefore has $15-4=11$ vertices.
The four $t_j$ belong to all four $R(s_i)$. Two distinct $s_i,s_j$ share all four
$t$-vertices, and cap seven allows at most three further common neighbours.
Thus, with duplication counted at least once per relevant pair,
$$
\left|T\cup\bigcup_{i=1}^4 R(s_i)\right|
 \ge 4+4(11)-6(3)=30.
$$
Here removing $T$ from every $R(s_i)$ before taking the union is essential:
all four elements of $T$ are counted once, while each residual pair intersection
has size $q(s_i,s_j)-4\le3$.

The same argument gives at least 30 vertices for the analogous union on $T$.
The two unions are disjoint. If $z$ belonged to both, choose $s_i$ and $t_j$ with
$z\in R(s_i)\cap R(t_j)$; then $s_it_j$ is red from $K_{4,4}$, so $z s_i t_j$
would be a red triangle. Hence the two unions would contain at least 60
vertices, contradicting $|V(G)|=58$. This is a self-contained proof of C2.

## New lemma: four charts cannot share an exterior site

Let $u,v$ have common red neighbourhood $H$, and let $m_1,\ldots,m_4$ be distinct
vertices of $H$. Put
$$A_i=R(m_i)\setminus\{u,v\}.$$
If $x\in P=\bigcap_i A_i$, then $u$, $v$ and $x$ all belong to
$\bigcap_i R(m_i)$. The first two are red neighbours by definition of $H$, and
$x$ is a red neighbour by the choice of $A_i$.

Now let $y\in\bigcap_i R(m_i)\setminus\{u,v,x\}$. The two disjoint four-sets
$$\{m_1,m_2,m_3,m_4\}\quad\text{and}\quad\{u,v,x,y\}$$
have all sixteen cross edges red, i.e. they form a red $K_{4,4}$. This is
impossible by the preceding elementary lemma. Consequently,
$$\boxed{\ \bigcap_{i=1}^4 R(m_i)=\{u,v,x\}\ }$$
whenever there is an exterior vertex $x$ in all four $A_i$.

But the same reasoning applies to every common exterior vertex: another such
vertex would itself provide the forbidden fourth common neighbour. Hence
$$\boxed{\ \bigcap_{i=1}^4 A_i=\varnothing.\ }$$

## Scope and consequence

This proves the common-site assertion C7d **in general**, not only for the
160 screened anchor pairs or 147 layouts at size 28. In fact, C7 and C7b are
now unnecessary for the common-site branch: the premise of one common site is
already contradictory under cap 7. All common-site layouts, at any exterior
union size, disappear in one argument. No 42-vertex SAT proof, template type,
fourth inner edge, colour-preserving chart map, or special equality case is
needed.

This does **not** refute cap 7 globally. The four marks may still have pairwise
codegree seven with no common site, and the remaining large chart families
must still be addressed. It removes the common-exterior-site subfamily and can
be inserted immediately after the upper bound C2, replacing the computational
C7d stage and its associated 147 place proofs.
