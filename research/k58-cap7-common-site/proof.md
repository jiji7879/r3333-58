# RETRACTED: the alleged common-exterior-site elimination

**Status: retracted (user correction).** The earlier version of this file claimed
that C7d follows immediately from C2. That claim is false. The valid conclusion
is only **at most one** exterior common site. The C2 neighbourhood proof below
is retained; the concluding inference in the old file is explicitly rejected.
The computational C7d evidence and the 147 special-layout proofs remain
necessary.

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

## What follows, and the failed inference

Let $u,v$ have common red neighbourhood $H$, and let $m_1,\ldots,m_4$ be distinct
vertices of $H$. Put $A_i=R(m_i)\setminus\{u,v\}$. If $x\in\bigcap_i A_i$, then
$u,v,x\in\bigcap_i R(m_i)$. A fourth common neighbour $y$ outside this set
would make a red $K_{4,4}$ with parts
$$\{m_1,m_2,m_3,m_4\}\quad\text{and}\quad\{u,v,x,y\},$$
which C2 rules out. Thus if $x$ exists, the four marks' common red neighbourhood
is exactly $\{u,v,x\}$. Two distinct exterior common sites would supply two such
neighbours, after $u,v$, and would give the same forbidden $K_{4,4}$. Therefore
the valid bound is
$$\boxed{\left|\bigcap_{i=1}^4 A_i\right|\le1.}$$

The earlier file then incorrectly inferred $\bigcap_i A_i=\varnothing$. That
inference is invalid: the singleton case $\{x\}$ gives three common neighbours
$u,v,x$, forming a red $K_{4,3}$. This is not excluded by C2, and the kit already
constructs many such triples. **C7d has not been proved. The original general
elimination claim is retracted.** The 147 size-28 proofs and further chart or
counting work cannot be replaced by this observation.

Different work is required: the independent site lemma derived from the exact
triplet identities, the $h=4$ trade-off, and the full chart constraints. The
result above is merely a concise bound on common-site multiplicity, not a
counterexample or general placement exclusion.
