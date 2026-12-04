# Cap-seven: common-site elimination and four-colour cell counts

## Scope

This package contains two independently checked results. **Neither is a complete
cap-7 refutation or a Ramsey upper-bound proof.** The remaining large chart and
root-profile families stay open.

### 1. No common exterior site (new direct general proof)

Let the red graph be triangle-free, 15-regular on 58 vertices, and have all
nonedge codegrees at most seven. Let $u,v$ have common red neighbourhood $H$.
For four distinct marks $m_i\in H$, put $A_i=R(m_i)\setminus\{u,v\}$. Then
$$\bigcap_{i=1}^4 A_i=\varnothing.$$

Suppose $x$ is a common exterior site. Then $u,v,x\in\bigcap_i R(m_i)$. If $y$
is any fourth common red neighbour of the four marks, all sixteen pairs between
$\{m_1,m_2,m_3,m_4\}$ and $\{u,v,x,y\}$ are red, yielding a red $K_{4,4}$. Under
cap-7 its two neighbourhood unions are disjoint and each has at least 30
vertices, which is impossible on 58 points:
$$4+4(15-4)-6(7-4)=30.$$
Each pair-of-chart intersection has at most three residual vertices after
removing its four opposite vertices from the $K_{4,4}$.
Thus no such $y$ exists; applying the same argument to another exterior vertex
itself rules out a common site altogether.

The full elementary proof, including exact neighbourhood-disjointness, is in
`COMMON_SITE_LEMMA.md`. It needs no chart/template input. It replaces the C7d
finite 42-vertex common-site computation, including the reported 147 layouts at
size 28. Those are excluded by one general lemma, not by additional layout
enumeration. C7/C7b are not needed for this branch.

### 2. Exact four-colour cell and triangle identities (independently replayed)

For the four-colour uniform branch, nonred colours $0,1,2$ and red colour 3:

* Every red edge has a $(4,5,5)$ split into the three nonred neighbourhoods at
  either end. At every vertex exactly five red edges of each defect colour occur.
* The three other-colour cells inside a nonred colour-neighbourhood sum to 13,
  so they have profile $(5,5,3)$ or $(5,4,4)$.
* Using both K15 templates, $\tau(3,3;j)=2030$, $V+2A=5278$, and there are
  exactly 8932 rainbow triangles. Here $V$ counts two-nonred-edge/one-red-edge
  triangles and $A$ counts triangles with exactly three nonred colours.
* $1218\le V\le2030$. The identity in degrees is a direct ordered-double-count;
  these are not new refutations of cap-7.

`work/four_colour_cells.md` holds the proof. `work/verify_cells.py` was replayed:
its templates and exhaustive K5 checks passed. The report isolates defect-colour
symmetry as an **open conjecture**, not a proved lemma. Its aggregate consistency
remarks cover the explicit local/global bounds examined there; they must not be
read as showing that every conceivable LP/SDP approach is ineffective.

## Reproduction

```sh
python3 results/k58-cap7-progress-2026-12-04/work/no_common_site.py
python3 results/k58-cap7-progress-2026-12-04/work/verify_cells.py
```

Only Python's standard library is required. The numerical scripts are control
checks for the verified combinatorial arguments, not a substitute for them; no
large solver or layout search was needed. Cap-7 as a whole remains open.
